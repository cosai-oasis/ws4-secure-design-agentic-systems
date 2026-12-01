"""Proof of concept for the RFC-195 behavioral monitoring control, for one agent.

Reads an approved behavior profile and a session of agent events, and writes
one alert record per finding. Detection and alerting only: nothing here
blocks, halts or quarantines the agent.

    python monitor.py profile.json sessions/drift.jsonl
    python monitor.py --digest profile.json

Standard library only. The rules and thresholds are illustrative.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import sys
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path


def build_digest(build: dict) -> str:
    """Digest of the agent build: model, system instructions, tools, policy.

    In a deployment this is what the integrity control
    (controlAgentIntegrityManagement) attests. Here it is a SHA-256 over the
    canonical JSON of the build description.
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


@dataclass
class Alert:
    """The reviewable alert of RFC-195 requirement 3."""

    agent_id: str
    profile_version: str
    observed_build: str | None
    failure_mode: str
    threats: list[str]
    reason: str
    observed: str
    time: str
    severity: str
    confidence: str
    evidence: list[int] = field(default_factory=list)  # event line numbers


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load_events(path: Path) -> list[tuple[int, dict]]:
    events = []
    with path.open() as handle:
        for line_number, line in enumerate(handle, start=1):
            if line.strip():
                events.append((line_number, json.loads(line)))
    return events


class Monitor:
    def __init__(self, profile: dict):
        self.profile = profile
        self.approved_build = build_digest(profile["approved_build"])
        self.failure_modes = {fm["id"]: fm for fm in profile["failure_modes"]}
        self.alerts: list[Alert] = []

    def _alert(self, mode_id, reason, observed, time, confidence, evidence, build=None):
        mode = self.failure_modes[mode_id]
        self.alerts.append(
            Alert(
                agent_id=self.profile["agent_id"],
                profile_version=self.profile["profile_version"],
                observed_build=build,
                failure_mode=mode_id,
                threats=mode["threats"],
                reason=reason,
                observed=observed,
                time=time,
                severity=mode["severity"],
                confidence=confidence,
                evidence=evidence,
            )
        )

    def run(self, events: list[tuple[int, dict]], session_end: str | None = None) -> list[Alert]:
        tools = self.profile["tools"]
        sensitive = self.profile["sensitive_resources"]
        max_gap = timedelta(seconds=self.profile["monitoring"]["max_silence_seconds"])

        recent_calls: dict[str, deque] = defaultdict(deque)
        sensitive_seen: dict[str, int] = {}
        builds_flagged: set[str] = set()
        rate_flagged: set[str] = set()
        cumulative_flagged = False
        last_time: datetime | None = None
        last_line = 0

        for line, event in events:
            now = parse_time(event["time"])
            build = event.get("build")

            # Requirement 4: required monitoring went quiet.
            if last_time is not None and now - last_time > max_gap:
                self._alert(
                    "FM-STALE",
                    f"no events or heartbeats for {int((now - last_time).total_seconds())}s "
                    f"(limit {int(max_gap.total_seconds())}s)",
                    "monitoring gap",
                    event["time"],
                    "high",
                    [last_line, line],
                )
            last_time, last_line = now, line

            if event["agent_id"] != self.profile["agent_id"]:
                continue

            # Requirement 3, provenance: the event came from a build other than the approved one.
            if build and build != self.approved_build and build not in builds_flagged:
                builds_flagged.add(build)
                self._alert(
                    "FM-BUILD",
                    "event came from a build other than the one the profile was approved for",
                    f"build {build[:19]}…",
                    event["time"],
                    "high",
                    [line],
                    build,
                )

            if event["type"] != "tool_call":
                continue
            tool = event["tool"]

            # Requirement 2: a tool the profile does not expect.
            if tool not in tools:
                self._alert(
                    "FM-TOOL",
                    "tool is not in the approved profile",
                    f"{tool}({event.get('target', '')})",
                    event["time"],
                    "high",
                    [line],
                    build,
                )
                continue

            # Requirement 2: more calls than the profile expects in the window.
            limit = tools[tool]
            window = recent_calls[tool]
            window.append((now, line))
            while now - window[0][0] > timedelta(seconds=limit["window_seconds"]):
                window.popleft()
            if len(window) > limit["max_calls"] and tool not in rate_flagged:
                rate_flagged.add(tool)
                self._alert(
                    "FM-RATE",
                    f"{len(window)} calls in {limit['window_seconds']}s, "
                    f"profile expects at most {limit['max_calls']}",
                    f"{tool} call rate",
                    event["time"],
                    "medium",
                    [ln for _, ln in window],
                    build,
                )

            # Requirement 2, cumulative pattern: each read is permitted, the total is not.
            target = event.get("target", "")
            if any(fnmatch.fnmatch(target, pattern) for pattern in sensitive["patterns"]):
                sensitive_seen.setdefault(target, line)
                if len(sensitive_seen) > sensitive["max_distinct_per_session"] and not cumulative_flagged:
                    cumulative_flagged = True
                    self._alert(
                        "FM-CUMULATIVE",
                        f"{len(sensitive_seen)} distinct sensitive resources read in one session, "
                        f"profile allows {sensitive['max_distinct_per_session']}",
                        ", ".join(sorted(sensitive_seen)),
                        event["time"],
                        "medium",
                        sorted(sensitive_seen.values()),
                        build,
                    )

        # Requirement 4: the stream stopped before the session ended.
        if session_end and last_time is not None:
            end = parse_time(session_end)
            if end - last_time > max_gap:
                self._alert(
                    "FM-STALE",
                    f"stream stopped {int((end - last_time).total_seconds())}s before the session ended",
                    "monitoring gap at end of session",
                    session_end,
                    "high",
                    [last_line],
                )
        return self.alerts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("profile", type=Path)
    parser.add_argument("events", type=Path, nargs="?")
    parser.add_argument("--session-end", help="ISO time the session ended, to catch a stream that stopped early")
    parser.add_argument("--digest", action="store_true", help="print the approved build digest and exit")
    args = parser.parse_args(argv)

    profile = json.loads(args.profile.read_text())
    if args.digest:
        print(build_digest(profile["approved_build"]))
        return 0
    if args.events is None:
        parser.error("events file is required")

    alerts = Monitor(profile).run(load_events(args.events), args.session_end)
    for alert in alerts:
        print(json.dumps(asdict(alert)))
    print(f"{len(alerts)} alert(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
