"""Check the manuscript data against fresh isolated Take observations."""

import json
from pathlib import Path
import unittest

from scripts.probe_protocol import experiment


class ProtocolExperimentTests(unittest.TestCase):
    def test_reproduce_results_and_distinguish_equal_error_codes(self):
        reference = (
            Path(__file__).resolve().parents[1] / "docs/manuscript/experiment.json"
        )
        actual = experiment()
        self.assertEqual(actual, json.loads(reference.read_text(encoding="utf-8")))
        chapter = reference.with_name("03_experiment.md").read_text()
        rows = [
            [value.strip() for value in row.strip("|").split("|")][1:]
            for row in chapter.splitlines()
            if row.startswith("|")
        ][2:]
        self.assertEqual(
            rows,
            [
                [
                    " then ".join(map(str, row["http"])),
                    str(row["triggers"]),
                    row["program"],
                    row["preview"],
                ]
                for row in actual
            ],
        )
        self.assertEqual(
            [
                (
                    row["case"],
                    row["http"],
                    row["triggers"],
                    row["program"],
                    row["preview"],
                )
                for row in actual
            ],
            [
                ("baseline", [200], 1, "Holding", "Opening"),
                ("changed_preview", [409], 0, "Opening", "Slides"),
                ("replayed_ticket", [200, 409], 1, "Holding", "Opening"),
                ("expired_ticket", [409], 0, "Opening", "Holding"),
                ("busy", [429], 0, "Opening", "Holding"),
                ("active_recording", [409], 0, "Opening", "Holding"),
                ("dispatch_failure", [503], 0, "Opening", "Holding"),
                ("refresh_failure", [503], 1, "Holding", "Opening"),
            ],
        )
