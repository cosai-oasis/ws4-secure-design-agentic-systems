"""Run AITF detection rules on the same spans, configured from the profile.

AITF is the AI Telemetry Framework that CoSAI WS2 maintains in
cosai-oasis/ws2-defenders (telemetry/aitf). This PoC does not copy its rules:
it loads them from a checkout, enables and tunes the ones the profile lists
under `aitf_rules`, and turns each triggered rule into an OCSF Detection
Finding like the profile checks.

Setup, from a ws2-defenders checkout:

    pip install ./telemetry/aitf/sdk/python

Tested against ws2-defenders commit b0782bd (2026-11-23).
"""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

import ocsf

RULES_DIR = Path("telemetry/aitf/examples/detection-rules")


def _compat_shim() -> list[str]:
    """Point renamed constants at their OTel GenAI attributes.

    At b0782bd the AITF SDK moved session and tool attributes to the OTel
    GenAI names (gen_ai.conversation.id, gen_ai.tool.name, ...), but the
    example detection rules still read the old constants, so the agent and
    tool rules raise AttributeError on their first event. This adds each
    missing constant only if it is still missing, so it does nothing once
    the rules are fixed upstream.
    """
    from aitf.semantic_conventions.attributes import AgentAttributes, GenAIAttributes, MCPAttributes

    patches = [
        (AgentAttributes, "SESSION_ID", GenAIAttributes.CONVERSATION_ID),
        (MCPAttributes, "TOOL_NAME", GenAIAttributes.TOOL_NAME),
        (MCPAttributes, "TOOL_INPUT", GenAIAttributes.TOOL_CALL_ARGUMENTS),
        (MCPAttributes, "TOOL_OUTPUT", "gen_ai.tool.call.result"),
    ]
    applied = []
    for cls, name, value in patches:
        if not hasattr(cls, name):
            setattr(cls, name, value)
            applied.append(f"{cls.__name__}.{name}")
    return applied


def load_rules(ws2_defenders: Path, profile: dict):
    rules_dir = (ws2_defenders / RULES_DIR).resolve()
    if not rules_dir.is_dir():
        raise SystemExit(f"no AITF detection rules at {rules_dir}")
    sys.path.append(str(rules_dir))
    try:
        shimmed = _compat_shim()
        import aitf_detection_rules as module
    except ImportError as error:
        raise SystemExit(f"AITF SDK not installed ({error}); run: pip install "
                         f"{ws2_defenders / 'telemetry/aitf/sdk/python'}") from error

    by_id = {
        cls.rule_id: cls
        for _, cls in inspect.getmembers(module, inspect.isclass)
        if issubclass(cls, module.DetectionRule) and cls is not module.DetectionRule and cls.rule_id
    }
    rules = []
    for rule_id, settings in profile.get("aitf_rules", {}).items():
        if not settings.get("enabled"):
            continue
        if rule_id not in by_id:
            raise SystemExit(f"profile enables {rule_id}, which this AITF version does not have")
        rules.append((by_id[rule_id](**settings.get("config", {})), settings))
    return rules, shimmed


def _confidence(score: float) -> str:
    return "high" if score >= 0.8 else "medium" if score >= 0.5 else "low"


def run(profile: dict, profile_sha256: str, spans: list[dict], ws2_defenders: Path) -> list[dict]:
    rules, shimmed = load_rules(ws2_defenders, profile)
    first: dict[str, tuple] = {}
    counts: dict[str, int] = {}
    model = None

    for span in spans:
        event = dict(span["attributes"])
        if event.get("gen_ai.agent.id") != profile["agent_id"]:
            continue
        if event.get("gen_ai.request.model"):
            model = {"name": event["gen_ai.request.model"],
                     "ai_provider": event.get("gen_ai.provider.name", "unknown")}
        for rule, settings in rules:
            result = rule.evaluate(event)
            if not result.triggered:
                continue
            counts[rule.rule_id] = counts.get(rule.rule_id, 0) + 1
            first.setdefault(rule.rule_id, (result, settings, span, model))

    findings = []
    for rule_id, (result, settings, span, model) in first.items():
        build = span["attributes"].get("gen_ai.agent.version")
        session = span["attributes"].get("gen_ai.conversation.id")
        attacks = None
        if result.mitre_atlas:
            attacks = [{
                "technique": {"uid": result.mitre_atlas.technique_id,
                              "name": result.mitre_atlas.technique_name,
                              "src_url": result.mitre_atlas.url},
                "tactic": {"name": result.mitre_atlas.tactic},
                "version": "MITRE ATLAS",
            }]
        findings.append(
            ocsf.detection_finding(
                agent=ocsf.ai_agent(profile, profile_sha256, build, session, model),
                analytic_uid=rule_id,
                analytic_name=result.rule_name,
                analytic_type="rule",
                title=result.rule_name,
                reason=result.details,
                severity=result.severity.value,
                confidence=_confidence(result.confidence),
                first_seen=span["start_time"],
                last_seen=span["start_time"],
                evidence_spans=[span],
                attacks=attacks,
                unmapped={
                    "aitf": {
                        "owasp_category": result.owasp_category,
                        "times_triggered": counts[rule_id],
                        "evidence": result.evidence,
                        "profile_reason": settings.get("reason"),
                        "compat_shim": shimmed,
                    }
                },
            )
        )
    return findings
