"""Build OCSF 1.10 Detection Findings (class 2004) for the ai_operation profile.

Only attributes OCSF already defines are used. Where the profile carries
something OCSF has no slot for, such as the threats a failure mode covers,
it goes in `unmapped`, OCSF's own place for that.

- the approved behavior profile  -> ai_agent.charter (a file, with its hash)
- the agent build digest         -> ai_agent.version
- the agent session              -> ai_agent.instance_uid
- baseline versus observed value -> anomaly_analyses
"""

from __future__ import annotations

import hashlib
from datetime import datetime

OCSF_VERSION = "1.10.0"
PRODUCT = {"name": "ADLC behavioral monitoring PoC", "vendor_name": "CoSAI WS4 ADLC SIG"}

SEVERITY = {"informational": 1, "low": 2, "medium": 3, "high": 4, "critical": 5}
CONFIDENCE = {"low": 1, "medium": 2, "high": 3}
ANALYTIC_TYPE = {"rule": 1, "behavioral": 2, "statistical": 3}


def epoch_ms(value: str) -> int:
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp() * 1000)


def ai_agent(profile: dict, profile_sha256: str, observed_build: str | None,
             session: str | None, model: dict | None) -> dict:
    agent = {
        "uid": profile["agent_id"],
        "name": profile.get("agent_name", profile["agent_id"]),
        "charter": {
            "name": "profile.json",
            "type_id": 1,
            "type": "Regular File",
            "version": profile["profile_version"],
            "hashes": [{"algorithm_id": 3, "algorithm": "SHA-256", "value": profile_sha256}],
        },
    }
    if observed_build:
        agent["version"] = observed_build
    if session:
        agent["instance_uid"] = session
    if model:
        agent["ai_model"] = model
    return agent


def detection_finding(*, agent: dict, analytic_uid: str, analytic_name: str, analytic_type: str,
                      title: str, reason: str, severity: str, confidence: str,
                      first_seen: str, last_seen: str, evidence_spans: list[dict],
                      anomaly: dict | None = None, attacks: list[dict] | None = None,
                      unmapped: dict | None = None) -> dict:
    seed = f"{agent['uid']}|{agent.get('instance_uid')}|{analytic_uid}|{first_seen}"
    finding = {
        "class_uid": 2004,
        "class_name": "Detection Finding",
        "category_uid": 2,
        "category_name": "Findings",
        "activity_id": 1,
        "activity_name": "Create",
        "type_uid": 200401,
        "time": epoch_ms(last_seen),
        "severity_id": SEVERITY[severity],
        "severity": severity.capitalize(),
        "confidence_id": CONFIDENCE[confidence],
        "confidence": confidence.capitalize(),
        "status_id": 1,
        "status": "New",
        "is_alert": True,
        "message": reason,
        "metadata": {"version": OCSF_VERSION, "profiles": ["ai_operation"], "product": PRODUCT},
        "finding_info": {
            "uid": hashlib.sha256(seed.encode()).hexdigest()[:16],
            "title": title,
            "desc": reason,
            "types": ["Agent Behavioral Monitoring"],
            "analytic": {
                "uid": analytic_uid,
                "name": analytic_name,
                "type_id": ANALYTIC_TYPE[analytic_type],
                "type": analytic_type.capitalize(),
            },
            "first_seen_time": epoch_ms(first_seen),
            "last_seen_time": epoch_ms(last_seen),
        },
        "ai_agent": agent,
        "evidences": [
            {"ai_agent": {"uid": agent["uid"]}, "data": span_evidence(span)} for span in evidence_spans
        ],
    }
    if attacks:
        finding["finding_info"]["attacks"] = attacks
    if anomaly:
        finding["anomaly_analyses"] = [
            {
                "analysis_targets": [{"name": agent["uid"], "type": "AI Agent"}],
                "baselines": [{"observation_parameter": anomaly["parameter"],
                               "observations": [{"value": str(anomaly["expected"])}]}],
                "anomalies": [{"observation_parameter": anomaly["parameter"],
                               "observations": [{"value": str(anomaly["observed"])}]}],
            }
        ]
    if unmapped:
        finding["unmapped"] = unmapped
    return finding


def span_evidence(span: dict) -> dict:
    """The parts of an OTel span a reviewer needs, keyed by their OTel names."""
    keep = ("gen_ai.operation.name", "gen_ai.tool.name", "gen_ai.tool.call.id",
            "gen_ai.tool.call.arguments", "gen_ai.agent.version", "observability.sequence.number",
            "claude_code.permission.decision")
    attributes = span.get("attributes", {})
    return {
        "span_id": span.get("span_id"),
        "trace_id": span.get("trace_id"),
        "start_time": span.get("start_time"),
        **{key: attributes[key] for key in keep if key in attributes},
    }
