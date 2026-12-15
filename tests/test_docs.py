"""Keep the operator guide in sync without loading the publishing toolchain."""

import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
import unittest

from scripts.render_docs import ROOT, standalone, worked_examples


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

    def test_registered_illustrations_and_abstract_order(self):
        manual = ROOT / "docs" / "manuscript"
        figures = manual / "figures"
        registry = json.loads((figures / "figure_registry.json").read_text())
        pages = re.findall(
            r'^\s*- "(00_.+\.md)"$', (manual / "config.yaml").read_text(), re.M
        )
        self.assertEqual(
            pages, ["00_b_workflow.md", "00_c_interfaces.md", "00_d_recovery.md"]
        )
        labels = []
        for chapter in sorted(manual.glob("[0-9][0-9]_*.md")):
            refs = re.findall(
                r"!\[.+?\]\(([^)]+)\)\{#(fig:[\w-]+)\}", chapter.read_text()
            )
            if chapter.name in pages:
                self.assertEqual(len(refs), 1)
            for image, label in refs:
                labels.append(label)
                entry = registry[label]
                self.assertEqual(Path(image).name, entry["filename"])
                self.assertTrue(entry["alt_text"] and entry["long_description"])
                if image.endswith(".svg"):
                    root = ET.parse(manual / image).getroot()
                    self.assertEqual(root.findtext("{*}title"), entry["alt_text"])
                    self.assertEqual(
                        root.findtext("{*}desc"), entry["long_description"]
                    )
        self.assertCountEqual(labels, registry.keys())

    def test_offline_reader_embeds_siblings_and_rejects_other_paths(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            web = root / "web"
            (web / "assets").mkdir(parents=True)
            (root / "figures").mkdir()
            (root / "figures" / "diagram.svg").write_text("<svg/>")
            (web / "assets" / "cover.png").write_bytes(b"cover")
            source = web / "index.html"
            target = root / "book.html"
            body = (
                '<body><header></header><main id="main"><img src="assets/cover.png">'
                '<a class="figure-full-size-link" href="../figures/diagram.svg"><img src="../figures/diagram.svg" alt="Diagram"/>'
                '<span class="figure-full-size-label">Open full-size figure</span></a>'
                '<nav id="TOC"></nav></main></body>'
            )
            author = dict(affiliation="A & B", email="a@example.org", orcid="example")
            source.write_text(body)
            standalone(source, target, author)
            html = target.read_text()
            self.assertNotIn("../figures", html)
            self.assertIn('alt="Diagram"', html)
            self.assertIn("A &amp; B", html)
            self.assertIn("data:image/png;base64,", html)
            self.assertIn("data:image/svg+xml;base64,", html)
            self.assertLess(html.index("<nav "), html.index("<main "))
            (root / "private.svg").write_text("<svg/>")
            source.write_text(body.replace("../figures/diagram.svg", "../private.svg"))
            with self.assertRaises(ValueError):
                standalone(source, target, author)
