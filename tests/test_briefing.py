"""Portable handoff sheets must work even on a machine without OBS."""

from contextlib import redirect_stderr
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from unittest import TestCase
from zipfile import ZipFile

from fourcast import __main__ as cli
from fourcast.briefing import brief_page, handoffs
from fourcast.kits import EXAMPLES, library_zip, show_plan, timeline


class BriefTests(TestCase):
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
