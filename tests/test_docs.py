"""Keep the operator guide in sync without loading the publishing toolchain."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
import unittest
import tomllib

from scripts.plot_abstracts import boundaries, interfaces, paper_blocks, recovery, workflow
from scripts.render_docs import ROOT, standalone, worked_examples


class GuideTests(unittest.TestCase):
    def test_api_title_is_independent_of_checkout_name(self):
        with TemporaryDirectory() as temp:
            root = Path(temp) / "topic-checkout"
            root.mkdir()
            shutil.copy2(ROOT / "pyproject.toml", root)
            shutil.copytree(ROOT / "src", root / "src")
            script = ROOT / "scripts" / "build_api_docs.py"
            for options in ([], ["--version", "2026.12.30.1"]):
                cmd = [sys.executable, str(script), "--root", str(root), *options]
                subprocess.run([*cmd, "--write"], check=True, capture_output=True)
                index = (root / "docs/api/index.md").read_text()
                self.assertEqual(index.splitlines()[0], "# API Reference — `fourcast`")
                if options:
                    self.assertIn(options[-1], index)
                subprocess.run([*cmd, "--check"], check=True, capture_output=True)

    @unittest.skipUnless(shutil.which("bash") and shutil.which("dirname"), "requires Bash and dirname")
    def test_standard_checks_need_only_python3_on_path(self):
        commands = [
            ("scripts/check_versioning.py", "--root", "."),
            ("scripts/check_manuscript.py", "--root", ".", "--render"),
            ("scripts/check_manuscript.py", "--root", ".", "--check-render"),
            ("scripts/build_api_docs.py", "--root", ".", "--check"),
        ]
        with TemporaryDirectory() as directory:
            bin_dir = Path(directory)
            for tool in ("bash", "dirname"):
                (bin_dir / tool).symlink_to(shutil.which(tool))
            # Preserve argument boundaries and the working directory without rendering anything.
            python3 = bin_dir / "python3"
            python3.write_text(
                '#!/bin/sh\n'
                'printf "%s\\n" "$PWD" "$#" "$@"\n'
                'if [ "$*" = "$FAIL_AT" ]; then exit "$FAIL_CODE"; fi\n'
            )
            python3.chmod(0o700)
            for step in range(len(commands) + 1):
                with self.subTest(fail_at=step or None):
                    failure = " ".join(commands[step - 1]) if step else ""
                    status = 40 + step if step else 0
                    result = subprocess.run(
                        [ROOT / "run.sh"], cwd=bin_dir, capture_output=True, text=True,
                        env={"PATH": directory, "FAIL_AT": failure, "FAIL_CODE": str(status)},
                        timeout=10,
                    )
                    self.assertEqual(result.returncode, status, result.stderr)
                    expected = []
                    for command in commands[:step or None]:
                        expected.extend([str(ROOT), str(len(command)), *command])
                    self.assertEqual(result.stdout.splitlines(), expected)

    def test_review_schedule_and_crop_resolve_to_the_documented_examples(self):
        facts = worked_examples()
        self.assertEqual([x["end"] for x in facts["agenda"]], [5, 35, 40, 70, 78, 80])
        series = facts["review_series"]
        self.assertEqual((series["papers"], series["consecutive"], series["minutes"]),
                         (126, 108, 720))
        self.assertEqual(series["episodes"]["daf-01"]["paper_numbers"][:2], [233, 196])
        self.assertEqual(facts["admission"]["lock_wait_ms"], 550)
        self.assertEqual(facts["solar_replay"], dict(
            samples=61, last=416.7, peak=444.7, peak_hour=18, peak_minute=52,
            median=428.1, change=3.8, span=31.8,
        ))
        crop = facts["crop"]
        self.assertEqual((crop["kept_width"], crop["kept_height"]), (1600, 900))
        self.assertEqual(
            crop["kept_width"] * crop["height"], crop["kept_height"] * crop["width"]
        )

    def test_plots_and_title_boundaries_match_the_actual_schedules(self):
        figures = ROOT / "docs/manuscript/figures"
        registry = json.loads((figures / "figure_registry.json").read_text())
        for draw in (workflow, interfaces, recovery, boundaries):
            entry = registry["fig:" + draw.__name__]
            self.assertEqual(draw(entry), (figures / entry["filename"]).read_text())
        blocks = [block for show in paper_blocks().values() for block in show]
        self.assertEqual(sum(map(len, blocks)), 126)
        self.assertEqual(sum(len(block) - 1 for block in blocks), 108)

    def test_software_and_paper_citations_are_distinct_and_consistent(self):
        manual = ROOT / "docs/manuscript"
        metadata = json.loads((manual / "zenodo.json").read_text())
        package = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        software = json.loads((ROOT / ".zenodo.json").read_text())
        config = (manual / "config.yaml").read_text()
        cff = (ROOT / "CITATION.cff").read_text()
        doi = package["urls"]["Paper"].removeprefix("https://doi.org/")
        self.assertEqual(software["related_identifiers"][0]["identifier"], doi)
        self.assertEqual(software["related_identifiers"][0]["relation"], "isDescribedBy")
        self.assertEqual(metadata["related_identifiers"][0]["identifier"], package["urls"]["Repository"])
        self.assertEqual((software["license"], metadata["license"]), ("mit", "cc-by-4.0"))
        # Software patches can ship independently of an immutable paper record.
        software_cff, paper_cff = cff.split("preferred-citation:")
        self.assertEqual(software["version"], package["version"])
        self.assertIn(f'\nversion: "{software["version"]}"\n', software_cff)
        self.assertIn(f'\n  version: "{metadata["version"]}"\n', paper_cff)
        self.assertIn(metadata["title"], cff)
        archived_config = (manual / "editions/0.7.0.yaml").read_text()
        self.assertIn(f'version: "{metadata["version"]}"', archived_config)
        self.assertIn(f'version: "{package["version"]}"', config)
        self.assertIn('release_status: "unreleased"', config)
        self.assertIn(f'last_published_doi: "{doi}"', config)
        self.assertNotIn("version_doi:", config)
        self.assertNotRegex(config, r"(?m)^\s*doi:")
        self.assertIn(f'draft_label: "Development draft {package["version"]}"', config)
        self.assertNotIn("version_record:", config)
        self.assertIn(f'doi: "{doi}"', cff.split("preferred-citation:")[1])
        self.assertIn(f'version_doi: "{doi}"', archived_config)
        self.assertIn(doi, (ROOT / "README.md").read_text())
        record = json.loads((manual / "publication.json").read_text())
        self.assertEqual(record["doi"], doi)
        self.assertEqual(record["title"], metadata["title"])
        self.assertEqual(record["date"], metadata["publication_date"])
        self.assertEqual(record["version"], metadata["version"])
        self.assertEqual(record["url"], record["record"] + "/files/FourCast.pdf")
        self.assertIn(record["url"], (ROOT / "README.md").read_text())
        self.assertIn(record["concept_doi"], archived_config)
        self.assertRegex(record["sha256"], r"^[0-9a-f]{64}$")
        source = record["software"]
        self.assertIn(source["revision"], cff)
        self.assertEqual(source["source"], source["repository"] + "/tree/" + source["revision"])
        self.assertEqual(source["source"], metadata["related_identifiers"][1]["identifier"])
        preamble = (manual / "preamble.md").read_text()
        self.assertFalse(any("Friedman" in line for line in preamble.splitlines()
                             if "fancyfoot" in line))

    def test_architecture_version_references_match_the_package(self):
        package = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        architecture = (ROOT / "docs/architecture.md").read_text()
        for version in re.findall(r"\bVersion\s+(\d+\.\d+(?:\.\d+)?)\b", architecture):
            self.assertEqual(version, package["version"])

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
            publication = dict(doi="10.5281/zenodo.25259003", doi_status="Zenodo · CC BY 4.0")
            standalone(source, target, author, publication)
            html = target.read_text()
            self.assertIn('href="https://doi.org/10.5281/zenodo.25259003"', html)
            self.assertIn("Zenodo · CC BY 4.0", html)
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
