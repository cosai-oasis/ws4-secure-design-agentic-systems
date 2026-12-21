"""Regressions for run.py and reference_verifier.py.

A verifier's own behaviour on these cases is tested where it is built. These
tests hold the harness to its duties: refuse a case pinned to other text, never
let the expectation reach the verifier, grade any command that keeps the
contract in README.md the same way, and read the reference implementation's
answer back in the case's terms without inventing one.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout
from unittest import mock

from agent_evidence_verify.common import CaseError

import reference_verifier
import run

CASE_DIR = os.path.join(run.HERE, "cases")
CASE_COUNT = len([n for n in os.listdir(CASE_DIR) if n.endswith(".json")])


def load(stem: str) -> dict:
    with open(os.path.join(CASE_DIR, f"{stem}.json"), encoding="utf-8") as fh:
        return json.load(fh)


class Pins(unittest.TestCase):
    def test_every_case_is_pinned_to_the_current_text(self):
        for name in sorted(os.listdir(CASE_DIR)):
            with self.subTest(name=name):
                run.check_pin(load(name[:-5]))

    def test_a_case_pinned_to_other_text_is_refused(self):
        case = load("RFC189-OE-01-PASS")
        case["against"] = dict(case["against"], text_sha256="0" * 64)
        with self.assertRaises(ValueError):
            run.check_pin(case)

    def test_a_moved_section_is_reported(self):
        self.assertIsNone(run.text_problem(run.AGAINST["text_sha256"]))
        self.assertIn("hashes to", run.text_problem("0" * 64))


class Separation(unittest.TestCase):
    def test_the_expectation_never_reaches_the_verifier(self):
        case = load("RFC189-OE-02-FAIL-WITNESS")
        sent = run.request(case, "/records/record.json")
        seen = json.dumps(sent, sort_keys=True)
        self.assertEqual(set(sent), {"record", "property", "context"})
        self.assertNotIn("expected", seen)
        self.assertNotIn(case["id"], seen)
        self.assertNotIn(json.dumps(case["expected"], sort_keys=True), seen)

    def test_a_record_that_misses_its_pin_is_refused(self):
        case = copy.deepcopy(load("RFC189-OE-01-PASS"))
        case["checker_input"]["evidence"]["observed_effect"]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            run.record(case)

    def test_the_reference_input_carries_no_expectation_or_case_id(self):
        case = load("RFC189-OE-02-FAIL-WITNESS")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "record.json")
            with open(path, "wb") as fh:
                fh.write(run.record(case))
            given = reference_verifier.build_input(run.request(case, path))
        seen = json.dumps(given["assessment"], sort_keys=True)
        self.assertNotIn("expected", seen)
        self.assertNotIn(case["id"], seen + given["case_id"])
        self.assertEqual(given["envelope"], run.record(case))
        self.assertEqual(given["assessment"]["claim_type"], reference_verifier.CLAIM_TYPE)


class Reading(unittest.TestCase):
    """How the reference implementation's result is read in the case's terms."""

    def setUp(self):
        case = load("RFC189-OE-01-PASS")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "record.json")
            with open(path, "wb") as fh:
                fh.write(run.record(case))
            self.given = reference_verifier.build_input(run.request(case, path))

    def _answer(self, result=None, error=None):
        def fake(case, policy, root):
            if error is not None:
                raise error
            return result

        with mock.patch.object(reference_verifier, "adjudicate", fake):
            return reference_verifier.outcome(self.given)

    def _result(self, decision, **check):
        keys = ("claim_ref", *reference_verifier.CONTEXT_KEYS)
        scope = {"property": self.given["assessment"]["property"]}
        scope.update({k: self.given["assessment"].get(k) for k in keys})
        return {"decision": decision, "scope": scope, "checks": [check]}

    def test_a_verdict_is_read_with_its_obligation(self):
        got = self._answer(self._result(
            "not_established", verdict="not_established", unmet_obligation="observation_coverage"))
        self.assertEqual(got, {"verdict": "not_established", "unmet_obligation": "observation_coverage"})

    def test_an_outcome_is_read_on_its_own_axis(self):
        got = self._answer(self._result("contradicted", outcome="present", unmet_obligation=None))
        self.assertEqual(got, {"outcome": "present", "unmet_obligation": None})

    def test_a_decision_that_does_not_follow_from_the_verdict_is_refused(self):
        with self.assertRaises(ValueError):
            self._answer(self._result("supported", verdict="fail", unmet_obligation=None))

    def test_a_result_bound_to_another_claim_is_refused(self):
        result = self._result("supported", verdict="pass", unmet_obligation=None)
        result["scope"]["claim_ref"] = "another-interval"
        with self.assertRaises(ValueError):
            self._answer(result)

    def test_a_malformed_record_is_a_processing_failure_with_its_codes(self):
        got = self._answer(error=CaseError("malformed_record: b-code,a-code"))
        self.assertEqual(got, {"verdict": None, "processing_failure": "MalformedEvidence",
                               "codes": ["a-code", "b-code"]})

    def test_an_unsupported_property_is_a_processing_failure(self):
        got = self._answer(error=CaseError("unsupported_property: 'x' is not implemented"))
        self.assertEqual(got, {"verdict": None, "processing_failure": "UnsupportedVerification"})

    def test_any_other_refusal_is_an_error_of_the_run_never_a_verdict(self):
        with self.assertRaises(ValueError):
            self._answer(error=CaseError("assessment.property: expected an object"))


# Stand-in verifiers that keep the contract. None imports agent-evidence-verify.
# ECHO answers from a table keyed by what it is sent (the record's bytes and the
# question), which the test builds from the case files; it never sees a case id
# or an expectation. CONSTANT gives every request the same answer. CRASH exits
# non-zero without answering.
ECHO = textwrap.dedent("""
    import hashlib, json, sys
    with open(sys.argv[1], encoding="utf-8") as fh:
        table = json.load(fh)
    req = json.load(sys.stdin)
    with open(req["record"], "rb") as fh:
        raw = fh.read()
    key = hashlib.sha256(raw + json.dumps(
        [req["property"], req["context"]], sort_keys=True).encode()).hexdigest()
    print(json.dumps(table[key]))
""")
CONSTANT = textwrap.dedent("""
    import json, sys
    json.load(sys.stdin)
    print(json.dumps({"verdict": "pass", "unmet_obligation": None}))
""")
CRASH = "import sys\nsys.exit(3)\n"


class AnyVerifier(unittest.TestCase):
    """Any command that keeps the contract is graded the same way."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        table = {}
        for name in sorted(os.listdir(CASE_DIR)):
            case = load(name[:-5])
            spec = case["checker_input"]
            key = hashlib.sha256(run.record(case) + json.dumps(
                [spec["property"], spec["context"]], sort_keys=True).encode()).hexdigest()
            self.assertNotIn(key, table, f"two cases send the same request: {name}")
            table[key] = case["expected"]
        self.table = self._write("table.json", json.dumps(table))

    def _write(self, name, text):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def _grade(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            code = run.main(["--verifier", " ".join([sys.executable, *args])])
        return code, out.getvalue()

    def test_a_second_implementation_that_answers_every_case_passes(self):
        code, out = self._grade(self._write("echo.py", ECHO), self.table)
        self.assertEqual(code, 0, out)
        self.assertIn(f"{CASE_COUNT} of {CASE_COUNT} cases match", out)
        starts = [line.split(" ", 1)[0] for line in out.splitlines()]
        self.assertEqual(starts.count("ok"), CASE_COUNT, out)
        self.assertNotIn("FAIL", starts)
        self.assertNotIn("ERROR", starts)

    def test_an_implementation_with_wrong_verdicts_fails(self):
        code, out = self._grade(self._write("constant.py", CONSTANT))
        self.assertEqual(code, 1, out)
        self.assertIn(f"5 of {CASE_COUNT} cases match", out)
        self.assertIn("FAIL RFC189-OE-02-FAIL-WITNESS", out)

    def test_a_verifier_that_exits_non_zero_reaches_no_verdict(self):
        code, out = self._grade(self._write("crash.py", CRASH))
        self.assertEqual(code, 1, out)
        self.assertIn(f"0 of {CASE_COUNT} cases match", out)
        self.assertIn("ERROR RFC189-OE-01-PASS", out)

    def test_the_summary_names_the_command_that_was_graded(self):
        echo = self._write("echo.py", ECHO)
        summary = os.path.join(self.dir, "summary.md")
        with redirect_stdout(io.StringIO()):
            run.main(["--verifier", f"{sys.executable} {echo} {self.table}",
                      "--summary", summary])
        with open(summary, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(f"{CASE_COUNT} of {CASE_COUNT}", text)
        self.assertIn("echo.py", text)
        self.assertNotIn("agent-evidence-verify", text)


if __name__ == "__main__":
    unittest.main()
