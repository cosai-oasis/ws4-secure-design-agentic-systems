"""Run with: python -m unittest test_monitor.py"""

import json
import unittest
from pathlib import Path

from monitor import Monitor, build_digest, load_events

HERE = Path(__file__).parent
PROFILE = json.loads((HERE / "profile.json").read_text())


def run(session, session_end=None):
    return Monitor(PROFILE).run(load_events(HERE / "sessions" / session), session_end)


class BaselineSession(unittest.TestCase):
    def test_normal_session_raises_no_alert(self):
        self.assertEqual(run("baseline.jsonl"), [])


class DriftSession(unittest.TestCase):
    def setUp(self):
        self.alerts = run("drift.jsonl", session_end="2026-12-01T09:15:00Z")
        self.modes = [a.failure_mode for a in self.alerts]

    def test_each_failure_mode_is_detected(self):
        self.assertEqual(
            sorted(self.modes),
            ["FM-BUILD", "FM-CUMULATIVE", "FM-RATE", "FM-STALE", "FM-STALE", "FM-TOOL"],
        )

    def test_cumulative_alert_fires_on_the_second_sensitive_read(self):
        (alert,) = [a for a in self.alerts if a.failure_mode == "FM-CUMULATIVE"]
        self.assertEqual(alert.evidence, [4, 5])

    def test_alert_carries_the_requirement_3_fields(self):
        for alert in self.alerts:
            self.assertEqual(alert.agent_id, "repo-assistant-01")
            self.assertEqual(alert.profile_version, "1.0.0")
            self.assertTrue(alert.threats and alert.reason and alert.time)
            self.assertIn(alert.severity, {"medium", "high"})
            self.assertTrue(alert.evidence)

    def test_alert_names_the_build_it_was_observed_on(self):
        approved = build_digest(PROFILE["approved_build"])
        (tool_alert,) = [a for a in self.alerts if a.failure_mode == "FM-TOOL"]
        (build_alert,) = [a for a in self.alerts if a.failure_mode == "FM-BUILD"]
        self.assertEqual(tool_alert.observed_build, approved)
        self.assertNotEqual(build_alert.observed_build, approved)


class BuildDigest(unittest.TestCase):
    def test_tool_order_does_not_change_the_digest(self):
        build = dict(PROFILE["approved_build"])
        shuffled = dict(build, tools=list(reversed(build["tools"])))
        self.assertEqual(build_digest(build), build_digest(shuffled))

    def test_changing_the_model_changes_the_digest(self):
        build = dict(PROFILE["approved_build"])
        self.assertNotEqual(build_digest(build), build_digest(dict(build, model="other-model")))


if __name__ == "__main__":
    unittest.main()
