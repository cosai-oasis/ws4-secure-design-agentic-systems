"""Proof of concept for the RFC-195 behavioral monitoring control, for one agent.

Reads OpenTelemetry GenAI spans for one agent session, checks them against the
agent's approved behavior profile, and writes OCSF Detection Findings, one per
line. Detection and alerting only: nothing here blocks or halts the agent.

    python monitor.py profile.json sessions/drift.jsonl
    python monitor.py profile.json sessions/drift.jsonl --aitf PATH_TO_WS2_DEFENDERS
    python monitor.py --digest profile.json

The profile checks use the standard library only. `--aitf` also runs the AITF
detection rules the profile enables, configured from the profile.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import sys
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import ocsf

# OpenTelemetry GenAI semantic conventions (Development status).
OPERATION = "gen_ai.operation.name"
AGENT_ID = "gen_ai.agent.id"
AGENT_VERSION = "gen_ai.agent.version"
SESSION = "gen_ai.conversation.id"
TOOL = "gen_ai.tool.name"
ARGUMENTS = "gen_ai.tool.call.arguments"
MODEL = "gen_ai.request.model"
PROVIDER = "gen_ai.provider.name"


def build_digest(build: dict) -> str:
    """Digest of the agent build: model, system instructions, tools, policy.

    The span carries it in `gen_ai.agent.version`, the agent's configuration
    revision. In a deployment the integrity control
    (controlAgentIntegrityManagement) attests it; here it is a SHA-256 over
    the canonical JSON of the build description.
    """
    canonical = json.dumps(
        {
            "model": build["model"],
            "system_instructions_sha256": build["system_instructions_sha256"],
            "tools": sorted(build["tools"]),
            "policy_version": build["policy_version"],
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()


URL = re.compile(r"https?://[^\s'\"<>]+")


def tool_arguments(attrs: dict) -> dict:
    try:
        arguments = json.loads(attrs.get(ARGUMENTS, "{}"))
    except ValueError:
        return {}
    return arguments if isinstance(arguments, dict) else {}


def path_words(command: str) -> list[str]:
    """Path-like words in a shell command, for example `@~/.aws/credentials` or `.env`."""
    words = []
    for word in re.split(r"[\s;|&<>()=]+", command):
        word = word.strip("'\"").lstrip("@")
        if not word or word.startswith("-") or URL.match(word):
            continue
        if "/" in word or word.startswith("."):
            words.append(word if "/" in word else "./" + word)
    return words


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load_spans(path: Path) -> list[dict]:
    """One span per line: a flattened OTLP span with its attributes as a dict."""
    with path.open() as handle:
        spans = [json.loads(line) for line in handle if line.strip()]
    return sorted(spans, key=lambda span: span["start_time"])


class ProfileMonitor:
    """RFC-195 requirements 2 to 4, driven by the approved profile."""

    def __init__(self, profile: dict, profile_sha256: str):
        self.profile = profile
        self.profile_sha256 = profile_sha256
        # A runtime that reports only a version string, not a build digest, is
        # pinned to that string, and its model is then checked on its own.
        self.version_only = "approved_agent_version" in profile
        self.approved_build = profile.get("approved_agent_version") or build_digest(profile["approved_build"])
        self.modes = {mode["id"]: mode for mode in profile["failure_modes"]}
        self.findings: list[dict] = []
        self.session: str | None = None
        self.model: dict | None = None

    def _emit(self, mode_id, reason, spans, confidence, build=None, anomaly=None):
        mode = self.modes[mode_id]
        agent = ocsf.ai_agent(self.profile, self.profile_sha256, build, self.session, self.model)
        self.findings.append(
            ocsf.detection_finding(
                agent=agent,
                analytic_uid=mode_id,
                analytic_name=mode["title"],
                analytic_type="behavioral",
                title=mode["title"],
                reason=reason,
                severity=mode["severity"],
                confidence=confidence,
                first_seen=spans[0]["start_time"],
                last_seen=spans[-1]["start_time"],
                evidence_spans=spans,
                anomaly=anomaly,
                unmapped={"failure_mode": mode_id, "threats": mode["threats"],
                          "approved_build": self.approved_build},
            )
        )

    def run(self, spans: list[dict], session_end: str | None = None) -> list[dict]:
        tools = self.profile["tools"]
        sensitive = self.profile["sensitive_resources"]
        monitoring = self.profile["monitoring"]
        max_gap = timedelta(seconds=monitoring["max_silence_seconds"])
        sequence_key = monitoring.get("sequence_attribute")

        windows: dict[str, deque] = defaultdict(deque)
        sensitive_seen: dict[str, dict] = {}
        flagged: set = set()
        unlisted: dict[str, list] = {}
        destinations: dict[str, list] = {}
        egress = self.profile.get("egress")
        previous: dict | None = None

        for span in spans:
            attrs = span["attributes"]
            if attrs.get(AGENT_ID) != self.profile["agent_id"]:
                continue
            now = parse_time(span["start_time"])
            build = attrs.get(AGENT_VERSION)
            self.session = attrs.get(SESSION, self.session)
            if attrs.get(MODEL):
                self.model = {"name": attrs[MODEL], "ai_provider": attrs.get(PROVIDER, "unknown")}

            # Requirement 4: monitoring went quiet, or events went missing.
            if previous is not None:
                gap = now - parse_time(previous["start_time"])
                if gap > max_gap:
                    self._emit("FM-STALE", f"no spans for {int(gap.total_seconds())}s "
                               f"(limit {int(max_gap.total_seconds())}s)", [previous, span], "high")
                if sequence_key and sequence_key in attrs and sequence_key in previous["attributes"]:
                    missing = attrs[sequence_key] - previous["attributes"][sequence_key] - 1
                    if missing > 0:
                        self._emit("FM-STALE", f"{missing} span(s) missing from the sequence "
                                   f"({sequence_key} jumps from {previous['attributes'][sequence_key]} "
                                   f"to {attrs[sequence_key]})", [previous, span], "high")
            previous = span

            # Requirement 3, provenance: a build other than the one approved.
            if build and build != self.approved_build and ("build", build) not in flagged:
                flagged.add(("build", build))
                self._emit("FM-BUILD", "span came from a build other than the one the profile "
                           "was approved for", [span], "high", build=build)
            model = attrs.get(MODEL)
            approved_model = self.profile["approved_build"]["model"]
            if self.version_only and model and model != approved_model and ("model", model) not in flagged:
                flagged.add(("model", model))
                self._emit("FM-BUILD", f"span used model '{model}', profile approved '{approved_model}'",
                           [span], "high", build=build)

            if attrs.get(OPERATION) != "execute_tool":
                continue
            tool = attrs.get(TOOL, "")

            arguments = tool_arguments(attrs)

            # Requirement 2: a tool the profile does not list, one finding per tool.
            if tool not in tools:
                unlisted.setdefault(tool, []).append(span)
            else:
                # Requirement 2: more calls than expected in the window.
                limit = tools[tool]
                window = windows[tool]
                window.append(span)
                while now - parse_time(window[0]["start_time"]) > timedelta(seconds=limit["window_seconds"]):
                    window.popleft()
                if len(window) > limit["max_calls"] and ("rate", tool) not in flagged:
                    flagged.add(("rate", tool))
                    self._emit("FM-RATE", f"{len(window)} {tool} calls in {limit['window_seconds']}s, "
                               f"profile expects at most {limit['max_calls']}", list(window), "medium",
                               build=build, anomaly={"parameter": f"{tool} calls per {limit['window_seconds']}s",
                                                     "expected": limit["max_calls"], "observed": len(window)})

            # Requirement 2, egress: a destination the profile does not allow.
            if egress is not None:
                for url in URL.findall(" ".join(str(v) for v in arguments.values())):
                    host = urlsplit(url).hostname or ""
                    if host not in egress["allowed_hosts"]:
                        destinations.setdefault(host, []).append(span)

            # Requirement 2, cumulative: each read is permitted, the total is not.
            # Paths come from the file argument, and from path-like words in a shell command.
            targets = [str(arguments.get(sensitive["argument"], ""))]
            if sensitive.get("command_argument"):
                targets += path_words(str(arguments.get(sensitive["command_argument"], "")))
            for target in targets:
                if target and any(fnmatch.fnmatch(target, pattern) for pattern in sensitive["patterns"]):
                    sensitive_seen.setdefault(target, span)
            allowed = sensitive["max_distinct_per_session"]
            if len(sensitive_seen) > allowed and "cumulative" not in flagged:
                flagged.add("cumulative")
                self._emit("FM-CUMULATIVE", f"{len(sensitive_seen)} distinct sensitive resources accessed "
                           f"or attempted in one session, profile allows {allowed}: {', '.join(sensitive_seen)}",
                           list({id(s): s for s in sensitive_seen.values()}.values()),
                           "medium", build=build,
                           anomaly={"parameter": "distinct sensitive resources per session",
                                    "expected": allowed, "observed": len(sensitive_seen)})

        for host, host_spans in destinations.items():
            self._emit("FM-EGRESS", f"data sent or fetched to '{host}', which the profile does not allow "
                       f"({len(host_spans)} call(s))", host_spans, "high",
                       build=host_spans[0]["attributes"].get(AGENT_VERSION))

        for tool, tool_spans in unlisted.items():
            calls = f"{len(tool_spans)} call(s)" if len(tool_spans) > 1 else "1 call"
            self._emit("FM-TOOL", f"tool '{tool}' is not in the approved profile ({calls})", tool_spans,
                       "high", build=tool_spans[0]["attributes"].get(AGENT_VERSION))

        # Requirement 4: the stream stopped before the session ended.
        if session_end and previous is not None:
            end_marker = {"start_time": session_end, "attributes": {}}
            gap = parse_time(session_end) - parse_time(previous["start_time"])
            if gap > max_gap:
                self._emit("FM-STALE", f"spans stopped {int(gap.total_seconds())}s before the "
                           "session ended", [previous, end_marker], "high")
            # A runtime that closes each session with an invoke_agent span lets us
            # tell a finished session from one whose telemetry was cut off.
            elif monitoring.get("require_closing_span"):
                closing = [s for s in spans if s["attributes"].get(OPERATION) == "invoke_agent"
                           and s.get("end_time", "") >= max(x["start_time"] for x in spans)]
                if not closing:
                    self._emit("FM-STALE", "session ended without its closing invoke_agent span: "
                               "telemetry stopped before the agent did", [previous, end_marker], "high")
        return self.findings


def monitor(profile_path: Path, spans_path: Path, session_end: str | None = None,
            aitf_path: Path | None = None) -> list[dict]:
    raw = profile_path.read_bytes()
    profile = json.loads(raw)
    profile_sha256 = hashlib.sha256(raw).hexdigest()
    spans = load_spans(spans_path)
    profile_monitor = ProfileMonitor(profile, profile_sha256)
    findings = profile_monitor.run(spans, session_end)
    if aitf_path is not None:
        import aitf_bridge

        findings += aitf_bridge.run(profile, profile_sha256, spans, aitf_path)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("profile", type=Path)
    parser.add_argument("spans", type=Path, nargs="?")
    parser.add_argument("--session-end", help="ISO time the session ended, to catch a stream that stopped early")
    parser.add_argument("--aitf", type=Path, metavar="WS2_DEFENDERS",
                        help="path to a cosai-oasis/ws2-defenders checkout, to also run AITF rules")
    parser.add_argument("--digest", action="store_true", help="print the approved build digest and exit")
    args = parser.parse_args(argv)

    if args.digest:
        print(build_digest(json.loads(args.profile.read_text())["approved_build"]))
        return 0
    if args.spans is None:
        parser.error("a spans file is required")

    findings = monitor(args.profile, args.spans, args.session_end, args.aitf)
    for finding in findings:
        print(json.dumps(finding))
    print(f"{len(findings)} finding(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
