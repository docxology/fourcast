"""Portable planning, diagnostics and protocol regression tests."""
from contextlib import redirect_stdout, redirect_stderr
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile
import json
import unittest

from fourcast import __main__ as cli
from fourcast.console import Console, Refused
from fourcast.diagnostics import doctor, inspect_obs, Reader
from fourcast.identity import scene_pair
from fourcast.kits import EXAMPLES, SERIES, catalog, example_path, library_zip, review_sources, show_plan
from fourcast.launch import validate_bundle
from fourcast.obs import OBS
from fourcast.rehearsal import Rehearsal


class Library(unittest.TestCase):
    def test_catalog_coverage_and_clock(self):
        entries = catalog()
        self.assertEqual([r["id"] for r in entries], list(EXAMPLES))
        self.assertEqual(len(set(EXAMPLES)), 17)
        keys, numbers = set(), set()
        for name in SERIES:
            plan = show_plan(name)
            self.assertEqual((plan["count"], plan["minutes"]), (18, 80))
            self.assertEqual(plan["segments"][-1]["startMinute"], 78)
            rows = [r for r in plan["segments"] if r["role"] == "Slides"]
            works = review_sources(name)["entries"]
            self.assertEqual(len(works), 14)
            for cue, work in zip(rows, works, strict=True):
                self.assertTrue(cue["label"].removeprefix("Deep dive · ").startswith(f'{work["number"]} · '))
                self.assertEqual(cue["minutes"], work["minutes"])
                keys.add(work["citation_key"])
                numbers.add(work["number"])
        self.assertEqual(len(keys), 126)
        self.assertEqual(len(numbers), 126)

    def test_fork_archive_is_public_and_reproducible(self):
        data = library_zip()
        library_zip.cache_clear()
        self.assertEqual(data, library_zip())
        with ZipFile(BytesIO(data)) as archive:
            self.assertIsNone(archive.testzip())
            for name in EXAMPLES:
                raw = archive.read(f"FourCast/{name}/{name}.json")
                self.assertEqual(raw, example_path(name).read_bytes())
                self.assertEqual(set(validate_bundle(json.loads(raw))), {"version","title","segments"})
                self.assertIn(b"00:00", archive.read(f"FourCast/{name}/run-sheet.txt"))
            self.assertFalse(any("binding" in path or ".." in path for path in archive.namelist()))
            self.assertIn("FourCast/synthobs/LICENSE-SynthOBS.txt",archive.namelist())
            self.assertIn(b"--solar-reader", archive.read("FourCast/synthobs-current/CURRENT.md"))
        with self.assertRaises(ValueError):
            library_zip("../../show")

    def test_offline_cli_no_connections_or_overwrite(self):
        with TemporaryDirectory() as tmp, patch.object(cli, "Link") as link, patch.object(cli, "Server") as web:
            dest = Path(tmp)/"kit.zip"
            for args in (["--export-library",str(dest),"--example","demo"],
                         ["--check","--example","workshop"],["--list-examples"]):
                with patch("sys.argv",["fourcast",*args]), redirect_stdout(StringIO()) as out:
                    cli.main()
                    if args[0] != "--export-library":
                        self.assertTrue(json.loads(out.getvalue()))
            self.assertEqual(dest.read_bytes(), library_zip("demo"))
            with patch("sys.argv",["fourcast","--export-library",str(dest)]), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli.main()
            self.assertEqual(dest.read_bytes(), library_zip("demo"))
            link.assert_not_called()
            web.assert_not_called()


class Observations(unittest.TestCase):
    def test_empty_duplicate_and_unrelated_scenes(self):
        show = Rehearsal()
        row = show.call("GetSceneList")
        for state in [dict(row, currentProgramSceneUuid=k) for k in (None, "", [], "gone")] + [
            dict(row, scenes=row["scenes"]*2), dict(row, currentPreviewSceneName="other"),
            dict(row, currentPreviewSceneUuid="missing")]:
            with self.assertRaises(Refused):
                scene_pair(state, True)

    def test_stale_picture_never_returned(self):
        for gap in ("preview", "epoch"):
            show = Rehearsal()
            desk = Console(show, mode="test")
            state = desk.state()
            call = show.call
            def mutate(method, **kw):
                result = call(method, **kw)
                if method == "GetSourceScreenshot":
                    setattr(show, gap, "Slides" if gap == "preview" else "changed")
                return result
            with patch.object(show, "call", mutate), self.assertRaises(Refused):
                desk.snapshot({"which": "preview", "guard": state["guard"]})

    def test_diagnostics_use_getters_and_redact(self):
        show = Rehearsal()
        report = inspect_obs(show)
        self.assertEqual(report["status"], "observed")
        self.assertNotIn("Opening", json.dumps(report))
        show.starts["record"] = 1
        self.assertEqual(inspect_obs(show)["status"], "locked")
        with self.assertRaises(Refused):
            Reader(show).call("StartStream")
        with patch("fourcast.diagnostics.OBS", side_effect=RuntimeError("private")):
            result = doctor()
            self.assertEqual(result["status"], "unavailable")
            self.assertNotIn("private", json.dumps(result))

    def test_advertised_output_list_is_not_a_read(self):
        show = Rehearsal()
        original = show.call
        reads = []
        def observe(request, **kwargs):
            if request == "GetOutputList":
                reads.append(request)
                return {"outputs": []}
            result = original(request, **kwargs)
            if request == "GetVersion":
                result["availableRequests"].append("GetOutputList")
            return result
        with patch.object(show, "call", observe):
            self.assertTrue(inspect_obs(show)["outputListChecked"])
            self.assertEqual(len(reads), 2)
            show.starts["record"] = 1
            self.assertFalse(inspect_obs(show)["outputListChecked"])
            self.assertEqual(len(reads), 2)

    def test_untyped_output_flags_cannot_enter_diagnostics(self):
        show = Rehearsal()
        original = show.call
        def malformed(request, **kwargs):
            result = original(request, **kwargs)
            if request == "GetStreamStatus":
                result["outputReconnecting"] = {"unexpected": "private"}
            return result
        with patch.object(show, "call", malformed), self.assertRaises(Refused):
            inspect_obs(show)

    def test_malformed_ws_envelopes(self):
        with patch("fourcast.obs.Client.connect") as conn:
            for packet in ["[", "{}", "null", '{"op":0,"d":1}', '{"op":0,"d":{"authentication":"private"}}']:
                conn.return_value.receive.return_value = packet
                with self.assertRaises(RuntimeError) as caught, patch("fourcast.obs.load_config",return_value=(4455,"fixture")):
                    OBS()
                self.assertNotIn("private",str(caught.exception))
                conn.return_value.close.assert_called()


class Publication(unittest.TestCase):
    def test_plots_are_reproducible_from_the_distributed_data(self):
        from scripts.plot_shows import FIGURES, shows, wind
        for key, draw in [("shows",shows), ("wind",wind)]:
            self.assertEqual((FIGURES / (key + ".svg")).read_text(encoding="utf-8"), draw())
