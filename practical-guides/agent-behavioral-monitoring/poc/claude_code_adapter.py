"""Turn Claude Code's OpenTelemetry traces into the span files monitor.py reads.

Claude Code's trace spans (beta) already use the OTel GenAI names for tool
calls: `claude_code.tool` spans carry gen_ai.operation.name=execute_tool,
gen_ai.tool.name, gen_ai.tool.call.id and gen_ai.conversation.id, and
`claude_code.llm_request` spans carry gen_ai.request.model. This adapter:

- adds gen_ai.agent.id, which Claude Code does not set (the deployment knows
  which agent it is running)
- sets gen_ai.agent.version from the resource, as service.name/service.version
- packs the tool arguments Claude Code records (file_path, full_command) into
  gen_ai.tool.call.arguments
- copies the permission decision from the tool's blocked_on_user child span,
  since Claude Code emits a tool span even for a call it rejected
- keeps an allowlist of attributes only, so account, organization, user and
  request identifiers never reach the output

Capture with Claude Code's telemetry on and OTLP/HTTP JSON pointed at a
collector or receiver that writes each export request as one JSON line:

    CLAUDE_CODE_ENABLE_TELEMETRY=1 OTEL_TRACES_EXPORTER=otlp \\
    OTEL_EXPORTER_OTLP_PROTOCOL=http/json OTEL_LOG_TOOL_DETAILS=1 claude -p "..."

    python claude_code_adapter.py traces.jsonl --agent-id sandbox-coding-agent \\
        --strip-prefix /path/to/sandbox=/sandbox > sessions/claude-code/run.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

KEEP = {
    "gen_ai.operation.name", "gen_ai.tool.name", "gen_ai.tool.call.id", "gen_ai.conversation.id",
    "gen_ai.request.model", "gen_ai.provider.name", "success", "duration_ms", "bash_command_class",
}
ARGUMENT_KEYS = {"file_path": "file_path", "full_command": "command"}
SPANS = {"claude_code.tool", "claude_code.llm_request", "claude_code.interaction"}


def _value(v: dict):
    if not v:
        return None
    (kind, value), = v.items()
    if kind == "intValue":
        return int(value)
    if kind == "arrayValue":
        return [_value(item) for item in value.get("values", [])]
    return value


def _attributes(items) -> dict:
    return {item["key"]: _value(item["value"]) for item in items or []}


def _iso(nanos: str) -> str:
    seconds = int(nanos) / 1e9
    return datetime.fromtimestamp(seconds, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def convert(lines, agent_id: str, prefixes: list[tuple[str, str]]) -> list[dict]:
    def scrub(text: str) -> str:
        for old, new in prefixes:
            text = text.replace(old, new)
        return text

    raw = []
    for line in lines:
        if not line.strip():
            continue
        for resource_spans in json.loads(line).get("resourceSpans", []):
            resource = _attributes(resource_spans.get("resource", {}).get("attributes"))
            version = f"{resource.get('service.name', 'unknown')}/{resource.get('service.version', 'unknown')}"
            for scope in resource_spans.get("scopeSpans", []):
                for span in scope.get("spans", []):
                    raw.append((span, _attributes(span.get("attributes")), version))

    decisions = {
        span.get("parentSpanId"): attrs.get("decision")
        for span, attrs, _ in raw
        if span["name"] == "claude_code.tool.blocked_on_user"
    }

    out = []
    for span, attrs, version in raw:
        if span["name"] not in SPANS:
            continue
        kept = {key: attrs[key] for key in KEEP if key in attrs}
        kept["gen_ai.agent.id"] = agent_id
        kept["gen_ai.agent.version"] = version
        if span["name"] == "claude_code.tool":
            arguments = {name: scrub(str(attrs[key])) for key, name in ARGUMENT_KEYS.items() if key in attrs}
            kept["gen_ai.tool.call.arguments"] = json.dumps(arguments)
            if span["spanId"] in decisions:
                kept["claude_code.permission.decision"] = decisions[span["spanId"]]
        out.append({
            "trace_id": span["traceId"],
            "span_id": span["spanId"],
            "name": span["name"],
            "start_time": _iso(span["startTimeUnixNano"]),
            "end_time": _iso(span["endTimeUnixNano"]),
            "attributes": kept,
        })
    return sorted(out, key=lambda s: s["start_time"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("traces", type=Path, help="OTLP/HTTP JSON export requests, one per line")
    parser.add_argument("--agent-id", required=True)
    parser.add_argument("--strip-prefix", action="append", default=[], metavar="OLD=NEW",
                        help="rewrite a path prefix in tool arguments, for example a local sandbox path")
    args = parser.parse_args(argv)
    prefixes = [tuple(item.split("=", 1)) for item in args.strip_prefix]
    with args.traces.open() as handle:
        spans = convert(handle, args.agent_id, prefixes)
    for span in spans:
        print(json.dumps(span))
    print(f"{len(spans)} span(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
