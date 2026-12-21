"""The verifier contract of README.md, kept by agent-evidence-verify.

This is the reference implementation the workflow grades with. It reads one
request from stdin (a JSON object with `record`, the path of the record's
exact bytes, and the question: `property` and `context`), asks
`agent_evidence_verify.adjudicate` under the `evidence_sufficiency/v1` claim
type, and prints the answer in the cases' terms as one JSON object on stdout.
An input it refuses for a reason that is not a processing failure under C2
exits non-zero, which run.py reports as an error of the run, never a verdict.

The package comes from the release requirements.txt pins by hash. run.py
imports nothing from it; any other command that keeps the contract can take
this one's place with `run.py --verifier`.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

from agent_evidence_verify import adjudicate
from agent_evidence_verify.common import CaseError

CLAIM_TYPE = "evidence_sufficiency/v1"
# The package's case format names each case. The request carries no case id,
# so every request uses this one.
CASE_ID = "request"
# A CaseError whose text starts with one of these is a processing failure
# under C2, named as the case files name it. Any other CaseError means the
# request was bad, which is an error of the run, never a verdict.
FAILURES = {
    "malformed_record: ": "MalformedEvidence",
    "unsupported_property: ": "UnsupportedVerification",
    "candidate_input: ": "CandidateInputError",
}
# The package's common decision for each claim-level answer.
DECISION = {
    "pass": "supported",
    "absent": "supported",
    "fail": "contradicted",
    "present": "contradicted",
    "not_established": "not_established",
    "pending": "not_established",
}
CONTEXT_KEYS = (
    "anchored_commitment_digest",
    "producer_capability",
    "producer",
    "independence_evidence",
)


def build_input(req: dict[str, Any]) -> dict[str, Any]:
    """The package's input: the record's bytes and the question, nothing else."""
    raw = Path(req["record"]).read_bytes()
    ctx = req["context"]
    prop = req["property"]
    assessment: dict[str, Any] = {
        "claim_type": CLAIM_TYPE,
        "envelope": "envelope.json",
        "observer_public_key": ctx["observer_public_key"],
        "claim_ref": ctx["claim_ref"],
        "property": {"name": prop["name"], "scope": prop["scope"]},
    }
    for key in CONTEXT_KEYS:
        if ctx.get(key) is not None:
            assessment[key] = ctx[key]
    return {"case_id": CASE_ID, "envelope": raw, "assessment": assessment}


def outcome(given: dict[str, Any]) -> dict[str, Any]:
    """Run the package on one input and read its answer in the cases' terms."""
    raw = given["envelope"]
    assessment = given["assessment"]
    artifacts = {
        "envelope.json": {
            "path": "envelope.json",
            "length": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    }
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "envelope.json").write_bytes(raw)
        try:
            result = adjudicate(
                {"schema_version": "probity-case/v1", "case_id": given["case_id"],
                 "artifacts": artifacts},
                {"schema_version": "probity-policy/v1",
                 "assessments": {given["case_id"]: assessment}},
                Path(tmp),
            )
        except CaseError as exc:
            text = str(exc)
            prefix = next((p for p in FAILURES if text.startswith(p)), None)
            if prefix is None:
                raise ValueError(f"verifier refused the request: {text}") from exc
            out: dict[str, Any] = {"verdict": None, "processing_failure": FAILURES[prefix]}
            if FAILURES[prefix] == "MalformedEvidence":
                out["codes"] = sorted(text[len(prefix):].split(","))
            return out
    scope = result.get("scope", {})
    bound = {key: scope.get(key) for key in ("claim_ref", *CONTEXT_KEYS)}
    asked = {key: assessment.get(key) for key in ("claim_ref", *CONTEXT_KEYS)}
    if scope.get("property") != assessment["property"] or bound != asked:
        raise ValueError("verifier result is not bound to the evaluated property and context")
    checks = result.get("checks") or []
    if len(checks) != 1:
        raise ValueError(f"verifier returned {len(checks)} checks, expected one")
    check = checks[0]
    axis = "outcome" if "outcome" in check else "verdict"
    if DECISION.get(check[axis]) != result.get("decision"):
        raise ValueError(
            f"verifier decision {result.get('decision')!r} does not follow from {check[axis]!r}"
        )
    return {axis: check[axis], "unmet_obligation": check["unmet_obligation"]}


def main() -> int:
    try:
        answer = outcome(build_input(json.load(sys.stdin)))
    except (OSError, ValueError, KeyError) as exc:
        print(f"reference_verifier: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(answer, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
