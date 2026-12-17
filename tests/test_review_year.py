"""Edition identity, all show boundaries, coverage and independent exports."""
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from fourcast import __main__ as cli, year
from fourcast.kits import library_zip, review_sources, show_plan
from scripts.check_review_year import compare


class ReviewYear(unittest.TestCase):
    def setUp(self):
        self.book = year.edition()
        self.works = year.bibliography(self.book)["entries"]

    def test_one_card_per_second_and_one_appearance_per_work(self):
        book = self.book
        plan = show_plan(year.SHOW)
        self.assertEqual((plan["count"], plan["minutes"]), (31, 120))
        self.assertEqual(len(book["cards"]), 154)
        seconds = []
        for c in book["cards"]:
            cue = plan["segments"][c["cue"] - 1]
            self.assertEqual(cue["role"], c["role"])
            self.assertLessEqual(cue["startMinute"] * 60, c["start"])
            self.assertLessEqual(c["end"], (cue["startMinute"] + cue["minutes"]) * 60)
            self.assertTrue(c["hook"] and c["question"])
            if c["kind"] == "survey":
                self.assertIn(c["end"] - c["start"], range(33, 40))
            if c["kind"] == "spotlight":
                self.assertTrue(c["figure"] and c["demo"] and c["bridge"])
                self.assertEqual(c["end"] - c["start"], 120)
                self.assertIn("#"+str(c["number"])+" · "+c["short"], cue["label"])
            seconds.extend(range(c["start"], c["end"]))
        self.assertEqual(seconds, list(range(7200)))
        for t, kind in [(0,"opening"), (240,"survey"), (780,"spotlight"), (3780,"break"),
                        (4020,"chapter"), (6900,"discussion"), (7080,"closing"), (7199,"closing")]:
            self.assertEqual(year.locate(book, t)["kind"], kind)
        self.assertIsNone(year.locate(book, 7200))
        self.assertEqual([w["number"] for w in self.works if w["kind"] == "spotlight"],
                         [179, 113, 249, 247, 206, 180, 256, 241, 265])
        self.assertEqual(len(self.works), 141)
        self.assertEqual(sum(bool(w["doi"]) for w in self.works), 137)
        self.assertEqual(sum(w["type"] == "Paper" for w in self.works), 130)

    def test_compare_catalog(self):
        rows = [dict(w, num=w["number"], year=2026, docs_path=w["page"].split(".com/")[1])
                for w in self.works]
        data = dict(works=rows)
        self.assertFalse(any(compare(data, self.book).values()))
        rows[0] = dict(rows[0], title="A revised title")
        rows[-1] = dict(rows[1])
        rows.append(dict(rows[2], citation_key="new"))
        diff = compare(data, self.book)
        self.assertEqual(diff["added"], ["new"])
        self.assertEqual(diff["missing"], [self.works[-1]["citation_key"]])
        self.assertEqual(diff["duplicate_keys"], [rows[1]["citation_key"]])
        self.assertEqual(diff["changed"], {rows[0]["citation_key"]: ["title"]})

    def test_archive_and_separate_interactive_export(self):
        with ZipFile(BytesIO(library_zip(year.SHOW))) as z:
            root = "FourCast/review-2026/"
            host = z.read(root+"host.html").decode()
            self.assertIn(b"#265", z.read(root+"moderator.md"))
            self.assertEqual(host.count("<section "), 154)
            self.assertNotIn("<script", host)
            self.assertEqual(json.loads(z.read(root+"sources.json")), review_sources(year.SHOW))
            self.assertLess(len(z.read(root+"stream-description.txt").decode()), 5000)
            self.assertLessEqual(len(z.read(root+"stream-title.txt").decode().strip()), 100)
            self.assertIn(b"01:58:00", z.read(root+"stream-description.txt"))
            self.assertEqual(z.read(root+"reading-list.html").count(b'<article '), 141)
            self.assertNotIn(b"<script", z.read(root+"reading-list.html"))
        self.book["cards"][1]["hook"] = "</script><script>alert(1)</script>"
        self.assertNotIn("<script>alert", year.deck_html(self.book, offline=True))
        self.assertNotIn("<script>alert", year.reader(self.book))

    def test_cli_never_contacts_obs_or_reuses_a_forked_timeline(self):
        def check(*args):
            with patch.object(sys, "argv", ["fourcast", *args]), redirect_stdout(StringIO()) as out:
                cli.main()
                return out.getvalue()
        with TemporaryDirectory() as d, patch.object(cli, "Server") as web, patch.object(cli, "Link") as link:
            target = Path(d) / "standalone.html"
            args = ["--example", year.SHOW, "--export-review", str(target)]
            check(*args)
            self.assertEqual(target.read_text(encoding="utf-8"), year.deck_html(self.book, offline=True))
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                check(*args)
            self.assertNotIn('src="/year.js"', target.read_text(encoding="utf-8"))
            t = ["--check", "--at", "01:53:00"]
            self.assertEqual(json.loads(check("--example", year.SHOW, *t))["position"]["reviewCard"]["number"], 265)
            fork = Path(d)/"fork.json"
            fork.write_bytes(year.AGENDA.read_bytes() + b" ")
            self.assertNotIn("reviewCard", json.loads(check("--bundle", str(fork), *t))["position"])
            web.assert_not_called()
            link.assert_not_called()
