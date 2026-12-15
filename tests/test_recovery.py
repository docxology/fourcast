"""Check retry decisions and reproduce every published recovery trial."""

import json
from pathlib import Path
import unittest

from scripts.probe_recovery import experiment, recovery_command


class RecoveryExperimentTests(unittest.TestCase):
    def test_reproduce_recovery_trials(self):
        reference = Path(__file__).resolve().parents[1] / "docs/manuscript/recovery.json"
        rows = experiment()
        self.assertEqual(rows, json.loads(reference.read_text(encoding="utf-8")))
        expected = {
            ("dispatch_failure", "replay"): ([503, 409], 0),
            ("dispatch_failure", "fresh"): ([503, 200], 1),
            ("dispatch_failure", "conditional"): ([503, 200], 1),
            ("refresh_failure", "replay"): ([503, 409], 1),
            ("refresh_failure", "fresh"): ([503, 200], 2),
            ("refresh_failure", "conditional"): ([503], 1),
        }
        self.assertCountEqual([(r["case"], r["policy"]) for r in rows], expected.keys())
        before = ("Opening", "Holding")
        after = ("Holding", "Opening")
        for row in rows:
            key = (row["case"], row["policy"])
            with self.subTest(case=key):
                statuses, triggers = expected[key]
                self.assertEqual(row["http"], statuses)
                self.assertEqual(row["triggers"], triggers)
                self.assertEqual(row["retry_reply_program"],
                                 row["program"] if statuses[-1] == 200 else None)
                self.assertEqual(
                    (row["observed_program"], row["observed_preview"]),
                    before if row["case"] == "dispatch_failure" else after,
                )
                self.assertEqual(
                    (row["program"], row["preview"]), after if triggers == 1 else before
                )

    def test_conditional_policy_requires_target_still_in_preview_only(self):
        original = dict(action="take", style="cut", guard="old", ticket="used")
        observed = dict(program="Opening", preview="Slides", guard="new", ticket="fresh")
        self.assertIsNone(recovery_command("conditional", original, observed, "Holding"))
        self.assertEqual(
            recovery_command("conditional", original, observed, "Slides"),
            dict(action="take", style="cut", guard="new", ticket="fresh"),
        )
        observed["program"] = "Slides"
        self.assertIsNone(recovery_command("conditional", original, observed, "Slides"))
