"""Keep the operator guide in sync without loading the publishing toolchain."""

import re
import unittest

from scripts.render_docs import ROOT, worked_examples


class GuideTests(unittest.TestCase):
    def test_review_schedule_and_crop_resolve_to_the_documented_examples(self):
        facts = worked_examples()
        self.assertEqual([x["end"] for x in facts["agenda"]], [5, 35, 40, 70, 78, 80])
        crop = facts["crop"]
        self.assertEqual((crop["kept_width"], crop["kept_height"]), (1600, 900))
        self.assertEqual(
            crop["kept_width"] * crop["height"], crop["kept_height"] * crop["width"]
        )

    def test_source_links_and_citations(self):
        docs = ROOT / "docs"
        for doc in [*ROOT.glob("*.md"), *docs.rglob("*.md")]:
            for target in re.findall(r"\]\(([^)#]+)", doc.read_text()):
                if target.startswith("https://"):
                    continue
                path = (doc.parent / target).resolve()
                self.assertTrue(
                    path.is_relative_to(ROOT) and path.exists(), (doc.name, target)
                )
        chapters = docs / "manuscript"
        files = sorted(chapters.glob("[0-9][0-9]_*.md"))
        self.assertEqual(files[0].name, "00_abstract.md")
        self.assertEqual(files[-1].name, "99_references.md")
        cited = set(
            re.findall(r"\[@([\w-]+)\]", "\n".join(p.read_text() for p in files))
        )
        keys = set(
            re.findall(r"@\w+\{([\w-]+),", (chapters / "references.bib").read_text())
        )
        self.assertEqual(cited, keys)
        self.assertTrue(cited)
