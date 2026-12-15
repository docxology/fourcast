"""Verify the eight outside-cue trials and the decisions behind them."""

import json
from pathlib import Path
import unittest

from scripts.probe_intervention import decide, experiment


class InterventionTests(unittest.TestCase):
    def test_policies_use_the_last_read_and_retain_the_original_target(self):
        original = dict(action="take", style="cut", guard="old", ticket="spent")
        fresh = dict(action="take", style="cut", guard="new", ticket="fresh")
        for program, preview, program_only, both in (
            ("Opening", "Holding", fresh, fresh),
            ("Opening", "Slides", fresh, None),
            ("Holding", "Opening", None, None),
            ("Holding", "Slides", None, None),
            ("Holding", "Holding", None, None),
        ):
            state = dict(program=program, preview=preview, guard="new", ticket="fresh")
            with self.subTest(program=program, preview=preview):
                self.assertEqual(decide("program_only", original, state, "Holding"), program_only)
                self.assertEqual(decide("both", original, state, "Holding"), both)

    def test_outside_cue_outcomes_and_published_bytes(self):
        rows = experiment()
        # Read pair, action statuses, completed cuts, final pair and target outcome.
        wrong = (("Opening", "Slides"), [503, 200], 1, ("Slides", "Opening"), "wrong_scene")
        hold = (("Opening", "Slides"), [503], 0, ("Opening", "Slides"), "unresolved")
        stale = (("Opening", "Holding"), [503, 409], 0, ("Opening", "Slides"), "unresolved")
        visible = (("Holding", "Slides"), [503], 1, ("Holding", "Slides"), "reached")
        late = (("Holding", "Opening"), [503], 1, ("Holding", "Slides"), "reached")
        expected = {
            ("dispatch_failure", "before_read", "program_only"): wrong,
            ("dispatch_failure", "before_read", "both"): hold,
            ("dispatch_failure", "after_read", "program_only"): stale,
            ("dispatch_failure", "after_read", "both"): stale,
            ("refresh_failure", "before_read", "program_only"): visible,
            ("refresh_failure", "before_read", "both"): visible,
            ("refresh_failure", "after_read", "program_only"): late,
            ("refresh_failure", "after_read", "both"): late,
        }
        keys = [(r["case"], r["timing"], r["policy"]) for r in rows]
        self.assertCountEqual(keys, expected.keys())
        for key, row in zip(keys, rows):
            with self.subTest(scenario=key):
                actual = (
                    (row["observed_program"], row["observed_preview"]),
                    row["http"],
                    row["triggers"],
                    (row["program"], row["preview"]),
                    row["outcome"],
                )
                self.assertEqual(actual, expected[key])
                self.assertEqual(row["retry_reply_program"], "Slides" if actual == wrong else None)
        data = Path(__file__).resolve().parents[1] / "docs/manuscript/intervention.json"
        chapter = data.with_name("03_switching.md").read_text()
        def cell(result):
            action = result["http"][1] if len(result["http"]) == 2 else "hold"
            return f'{result["program"]} ({action})'
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            fault = left["case"].split("_")[0].title()
            timing = left["timing"].split("_")[0].title()
            self.assertIn(f"| {fault} | {timing} | {cell(left)} | {cell(right)} |", chapter)
        self.assertEqual(data.read_bytes(), (json.dumps(rows, indent=2) + "\n").encode())
