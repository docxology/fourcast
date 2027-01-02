"""Portable handoff sheets must work even on a machine without OBS."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from unittest import TestCase, skipUnless
from zipfile import ZipFile

from fourcast import __main__ as cli
from fourcast.briefing import brief_page, elapsed_time, handoffs, inspect_plan
from fourcast.kits import EXAMPLES, library_zip, show_plan, timeline


class BriefTests(TestCase):
    def test_every_offset_boundary_in_the_catalog(self):
        for key in EXAMPLES:
            plan = show_plan(key)
            for i, row in enumerate(plan["segments"]):
                for offset in (0, row["minutes"]*60-1):
                    when = row["startMinute"]*60 + offset
                    at = inspect_plan(plan, elapsed_seconds=when)["position"]
                    self.assertEqual(at["currentCue"]["number"], i+1)
                    self.assertEqual(at["remainingSeconds"], row["minutes"]*60 - offset)
                    self.assertEqual(at["nextCue"], i+2 if i+1 < len(plan["segments"]) else None)
            end = inspect_plan(plan, elapsed_seconds=plan["minutes"]*60)["position"]
            self.assertTrue(end["complete"])
            self.assertIsNone(end["currentCue"])
        for value in (True, -1, 0.1, "60", 36000000):
            with self.assertRaises(ValueError):
                inspect_plan(plan, elapsed_seconds=value)
        self.assertEqual(elapsed_time("6144:00:00"), 256*86400)
        for value in ("1:00:00", "00:60:00", "00:00:60", " 01:00:00", "-1:00:00", "00000:00:00"):
            with self.assertRaises(ValueError):
                elapsed_time(value)

    def test_offline_locator(self):
        cmd = ["fourcast", "--example", "daf-01", "--at", "00:08:00"]
        with patch.object(cli, "Link") as link, patch.object(cli, "Server") as server:
            with patch("sys.argv", cmd), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli.main()
            with patch("sys.argv", cmd + ["--check"]), redirect_stdout(StringIO()) as out:
                cli.main()
            data = json.loads(out.getvalue())
            self.assertEqual(data["handoffs"]["repeats"], 12)
            self.assertIn(3, data["handoffs"]["repeatCues"])
            self.assertEqual(data["position"]["currentCue"]["number"], 3)
            link.assert_not_called()
            server.assert_not_called()

    def test_each_kit_has_a_printable_role_sheet(self):
        with ZipFile(BytesIO(library_zip())) as z:
            for name in EXAMPLES:
                report = handoffs(show_plan(name))
                actual = z.read(f"FourCast/{name}/rehearsal.html").decode()
                self.assertEqual(actual, brief_page(report))
                self.assertEqual(actual.count('type="checkbox"'), len(report["cues"]))
                self.assertNotIn("<script", actual)
        episode = handoffs(show_plan("daf-01"))
        self.assertEqual(episode["repeats"], 12)
        self.assertEqual(episode["cues"][2]["startMinute"], 8)
        self.assertEqual(episode["cues"][-1]["endMinute"], 80)
        self.assertEqual(episode["cues"][2]["handoff"], "same_role")

    def test_mapping_beats_role_label_without_disclosing_local_names(self):
        rows = [dict(role=r, minutes=1440, label="<img src=x>") for r in ("A", "B", "B")]
        data = dict(version=1, title="</title><script>oops</script>", segments=rows)
        with TemporaryDirectory() as tmp, patch.object(cli, "Link") as link, patch.object(cli, "Server") as web:
            folder = Path(tmp)
            agenda, mapping, output = [folder / f for f in ("show.json", "local.json", "sheet.html")]
            agenda.write_text(json.dumps(data))
            binding = dict(profile="PrivateProfile", collection="LocalCollection",
                           sha256=sha256(agenda.read_bytes()).hexdigest(),
                           scenes=["Private-id1", "Private-id1", "Private-id2"])
            mapping.write_text(json.dumps(binding))
            args = ["fourcast", "--bundle", str(agenda), "--bindings", str(mapping),
                    "--export-brief", str(output)]
            with patch("sys.argv", args):
                cli.main()
            page = output.read_text()
            if os.name == "posix":
                self.assertEqual(output.stat().st_mode & 0o077, 0)
            with patch("sys.argv", args[:-2]+["--check", "--at", "24:00:00"]), redirect_stdout(StringIO()) as out:
                cli.main()
            info = json.loads(out.getvalue())
            self.assertEqual(info["handoffs"], dict(basis="scene", repeats=1, repeatCues=[2]))
            self.assertEqual(info["position"]["currentCue"]["handoff"], "same_scene")
            self.assertNotIn("Private", out.getvalue())
            self.assertEqual(page, brief_page(handoffs(timeline(data), binding)))
            self.assertIn("Same scene", page)
            self.assertIn("Scene changes", page)
            self.assertIn("72:00", page)
            self.assertIn("&lt;img", page)
            for unwanted in ("<img", "<script", *binding["scenes"], binding["profile"],
                             binding["collection"], binding["sha256"]):
                self.assertNotIn(unwanted, page)
            output.write_text("keep")
            for cmd in (args, args + ["--mode", "test"], args + ["--config", str(mapping)],
                        ["fourcast", "--export-brief", str(folder / "unused.html")],
                        ["fourcast", "--export-synthobs", str(folder / "out.zip"),
                         "--export-brief", str(folder / "never.html")]):
                with patch("sys.argv", cmd), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                    cli.main()
            self.assertEqual(output.read_text(), "keep")
            link.assert_not_called()
            web.assert_not_called()

    @skipUnless(os.name == "posix", "POSIX file-size limits required")
    def test_failed_brief_export_leaves_the_destination_available(self):
        child = """
import resource
import signal
import sys
from fourcast.__main__ import main

signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
resource.setrlimit(resource.RLIMIT_FSIZE, (64, 64))
sys.argv = ["fourcast", "--example", "demo", "--export-brief", sys.argv[1]]
main()
"""
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.html"
            result = subprocess.run(
                [sys.executable, "-c", child, str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("Choose a new, writable HTML file.", result.stderr)
            self.assertFalse(path.exists())
            with patch("sys.argv", ["fourcast", "--example", "demo", "--export-brief", str(path)]):
                cli.main()
            self.assertTrue(path.is_file())

    def test_invalid_scene_count_and_stale_digest(self):
        with self.assertRaises(ValueError):
            handoffs(show_plan("demo"), {"scenes": []})
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "binding.json"
            f.write_text(json.dumps(dict(profile="A", collection="B", scenes=[], sha256="bad")))
            out = Path(tmp) / "brief.html"
            cmd = ["fourcast", "--example", "demo", "--bindings", str(f), "--export-brief", str(out)]
            with patch("sys.argv", cmd), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli.main()
            self.assertFalse(out.exists())
