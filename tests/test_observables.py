"""Check the manuscript calculations independently of typesetting and OBS."""

import json
import math
from shutil import which
import unittest

from scripts.observables import (
    candidate_cues, design_cells, examples, flip_model, sequential,
)
from scripts.plot_abstracts import disagreement, evidence, FIGURES
from scripts.render_docs import native_math, add_author_details


class ObservationTests(unittest.TestCase):
    def test_four_conditions_not_eight_independent_observations(self):
        data = examples()["design"]
        self.assertEqual(len(data["cells"]), 4)
        eligible, = [row for row in data["cells"] if row["eligible"]]
        self.assertEqual((eligible["fault"], eligible["timing"]), ("dispatch_failure", "after_read"))
        for index, key in enumerate(("status", "program", "pair")):
            row = data["channels"][key]
            self.assertAlmostEqual(row["information_bits"], index)
            self.assertAlmostEqual(row["remaining_bits"], 2 - index)
            self.assertAlmostEqual(row["eligibility_remaining_bits"], [0.8112781244591328, 0.5, 0][index])
            self.assertAlmostEqual(row["mean_minimum_free_energy_nats"], math.log(2**index))

    def test_do_not_pool_mismatched_or_incomplete_policy_observations(self):
        rows = json.loads((FIGURES.parent / "intervention.json").read_text())
        self.assertEqual(design_cells(rows), design_cells(reversed(rows)))
        for incomplete in (rows[:-1], rows[2:], rows + [rows[0]]):
            with self.assertRaises(ValueError):
                design_cells(incomplete)
        rows[0]["observed_preview"] = "Other"
        with self.assertRaises(ValueError):
            design_cells(rows)

    def test_manuscript_tables_are_computed_from_the_examples(self):
        data = examples()
        inference = (FIGURES.parent / "04_inference.md").read_text()
        meaning = (FIGURES.parent / "04_meaning.md").read_text()
        labels = {"status": "First status", "program": "Program", "pair": "Scene pair"}
        for key, name in labels.items():
            row = data["design"]["channels"][key]
            info = row["information_bits"]
            residual = row["eligibility_remaining_bits"]
            energy = row["mean_minimum_free_energy_nats"]
            bits = f"{residual:.3f}" if residual else "0"
            nats = f"{energy:.3f}" if energy else "0"
            self.assertIn(f"| {name} | {info:g} | {bits} | {nats} |", inference)
        for order, table in data["synthetic_judgments"].items():
            for key, name in (("classical", "Classical"), ("projective", "Projection")):
                values = " | ".join(f"{x:.2f}" for x in table[key])
                self.assertIn(f"| {name} {order} | {values} |", meaning)

    def test_chart_matches_interventions(self):
        entry = json.loads((FIGURES / "figure_registry.json").read_text())["fig:evidence"]
        self.assertEqual(evidence(entry), (FIGURES / entry["filename"]).read_text())

    def test_title_uncertainty_and_chat_interval(self):
        data = examples()
        for level, count in (("role", 126), ("episode", 14), ("run", 7)):
            self.assertAlmostEqual(data["schedule"]["bits_given_" + level], math.log2(count))
        chat = data["hypothetical_chat"]
        self.assertEqual(chat["interval_seconds"], [477, 483])
        self.assertEqual([s.split()[0] for s in chat["scheduled_candidates"]], ["233", "196"])

    def test_closed_delay_range_meets_half_open_cues(self):
        plan = [dict(label=x, minutes=1) for x in "ab"]
        self.assertEqual(candidate_cues(plan, 61, 1, 1)["scheduled_candidates"], ["b"])
        self.assertEqual(candidate_cues(plan, 61, 1, 1, 1)["scheduled_candidates"], ["a", "b"])
        self.assertEqual(candidate_cues(plan, 121, 0, 1)["scheduled_candidates"], [])
        with self.assertRaises(ValueError):
            candidate_cues(plan, 61, 3, 2)

    def test_both_generators_predict_the_entire_joint_table(self):
        data = examples()["synthetic_judgments"]
        for order, expected in [("AB", [.60, .20, .05, .15]), ("BA", [.45, .15, .10, .30])]:
            for model in ("projective", "classical"):
                for p, q in zip(data[order][model], expected, strict=True):
                    self.assertAlmostEqual(p, q)
            self.assertAlmostEqual(data[order]["disagreement"], .25)
        self.assertAlmostEqual(data["AB"]["second_yes"], .65)
        self.assertAlmostEqual(data["BA"]["second_yes"], .55)

    def test_equality_alone_does_not_imply_variance_bound(self):
        ab, ba = flip_model(.9, .1), flip_model(.1, .1)
        disagreement = sum(ab[1:3])
        self.assertAlmostEqual(disagreement, sum(ba[1:3]))
        gap = (sum(ab[:2]) - sum(ba[:2])) ** 2
        self.assertAlmostEqual(gap, .64)
        self.assertGreater(gap, disagreement)

    def test_covariance_bound_discriminates_a_third_table(self):
        cases = examples()["disagreement_tests"]
        for row, (variance_ok, covariance_ok) in zip(
            cases, [(True, True), (False, False), (True, False)], strict=True
        ):
            a, b, d = row["a"], row["b"], row["disagreement"]
            for first in (a, b):
                self.assertAlmostEqual(sum(flip_model(first, d)[1:3]), d)
            self.assertEqual(row["variance_floor"] <= d, variance_ok)
            self.assertEqual(row["lower"] <= d <= row["upper"], covariance_ok)
            self.assertAlmostEqual(row["lower"] - row["variance_floor"],
                                   (math.sqrt(a*(1-a)) - math.sqrt(b*(1-b)))**2)
        self.assertAlmostEqual(cases[-1]["lower"], .400501256289338)
        self.assertAlmostEqual(cases[-1]["upper"], .599498743710662)
        entry = json.loads((FIGURES / "figure_registry.json").read_text())["fig:disagreement"]
        self.assertEqual(disagreement(entry), (FIGURES / entry["filename"]).read_text())

    def test_projective_checks_include_commuting_limit(self):
        def projector(t):
            x, y = math.cos(t), math.sin(t)
            return [[x*x, x*y], [x*y, y*y]]

        for i in range(9):
            for j in range(9):
                rho, p, q = projector(i / 4), projector(0), projector(j * math.pi / 8)
                ab, ba = sequential(rho, p, q), sequential(rho, q, p)
                self.assertAlmostEqual(sum(ab), 1)
                self.assertAlmostEqual(sum(ba), 1)
                self.assertAlmostEqual(sum(ab[1:3]), sum(ba[1:3]))
                self.assertLessEqual((sum(ab[:2])-sum(ba[:2]))**2, sum(ab[1:3])+1e-12)
                if j % 4 == 0:
                    self.assertAlmostEqual(ab[1], ba[2])
                    self.assertAlmostEqual(ab[0], ba[0])

    def test_draft_labels_the_archived_doi(self):
        body = add_author_details("<header></header>", dict(affiliation="", email="", orcid=""),
                                  dict(release_status="draft", version_doi="10.123/example"))
        self.assertIn("Earlier edition", body)
        self.assertIn("Expanded draft", body)
        self.assertIn("https://doi.org/10.123/example", body)

    @unittest.skipUnless(which("pandoc"), "Pandoc is part of the publication toolchain")
    def test_offline_math_is_native_and_preserves_order(self):
        spans = r'<span class="math inline">\(a &lt; b\)</span> and <span class="math display">\[x^2\]</span>'
        result = native_math(spans.replace("<span ", "<span\n"))
        self.assertEqual(result.count("<math "), 2)
        self.assertIn("<msup>", result)
        self.assertLess(result.index("<mi>a</mi>"), result.index("<mi>x</mi>"))
        self.assertNotIn("<script", result)
        self.assertNotIn('class="math ', result)

    def test_unrecognized_math_is_rejected(self):
        with self.assertRaises(ValueError):
            native_math('<span class="math display">x</span>')
