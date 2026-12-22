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
        self.assertEqual(len(set(EXAMPLES)), 20)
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

    def test_institute_review_snapshot_and_fork(self):
        from collections import Counter
        from datetime import date
        import re

        name = "aii-2026"
        root = f"FourCast/{name}/"
        plan = show_plan(name)
        self.assertEqual((plan["count"], plan["minutes"]), (13, 120))
        self.assertEqual(plan["segments"][6]["role"], "Holding")
        self.assertEqual(plan["segments"][8]["startMinute"], 73)
        with ZipFile(BytesIO(library_zip(name))) as archive:
            book = json.loads(archive.read(root + "recordings.json"))
            entries = book["recordings"]
            self.assertEqual(len(entries), 166)
            self.assertEqual(len({row["id"] for row in entries}), len(entries))
            self.assertEqual(len({row["series"] for row in entries}), 11)
            self.assertEqual(Counter(row["cue"] for row in entries),
                             {2:26, 3:9, 4:12, 5:33, 6:32, 8:6, 9:23, 10:21, 11:4})
            self.assertTrue(all(date.fromisoformat(row["date"]).year == 2026 for row in entries))
            self.assertTrue(all(set(row) == {"id","title","date","cue","series","episode","channel"}
                                and re.fullmatch(r"[A-Za-z0-9_-]{11}", row["id"]) for row in entries))
            for number, cue in enumerate(book["cues"], 1):
                self.assertLessEqual(set(cue["highlights"]), {row["id"] for row in entries if row["cue"] == number})
            watch = archive.read(root + "watch-list.html").decode()
            self.assertEqual(re.findall(r"https://www.youtube.com/watch\?v=([A-Za-z0-9_-]{11})", watch),
                             [row["id"] for n in range(1, 14) for row in entries if row["cue"] == n])
            for companion in ("watch-list.html", "cue-slates.html", "host-guide.html"):
                html = archive.read(root + companion).decode()
                self.assertNotIn("<script", html)
                self.assertNotIn("superhuman.com", html)
            self.assertEqual(len(archive.read(root + "chapters.txt").splitlines()), 13)

    def test_narrated_institute_edition_matches_the_portable_agenda(self):
        from hashlib import sha256
        from fourcast.institute_lecture import modules

        agenda = example_path("aii-screening").read_bytes()
        plan = show_plan("aii-screening")
        self.assertEqual((plan["count"], plan["minutes"]), (9, 45))
        content = modules()
        self.assertEqual(sum(len(m["cards"]) for m in content), 54)
        with (ZipFile(BytesIO(library_zip("aii-2026"))) as live,
              ZipFile(BytesIO(library_zip("aii-screening"))) as screening):
            old, new = "FourCast/aii-2026/", "FourCast/aii-screening/"
            for name in ("lecture-guide.html", "lecture.json", "modules.json", "lecture-timing.json",
                         "aii-screening.json", "watch-list.html"):
                data = screening.read(new + name)
                self.assertEqual(live.read(old + name), data)
                self.assertNotIn(b"/Volumes", data)
                self.assertNotIn(b"/Users", data)
                self.assertNotIn(b"superhuman.com", data)
            self.assertEqual(screening.read(new + "aii-screening.json"), agenda)
            timing = json.loads(screening.read(new + "lecture-timing.json"))
            self.assertEqual(timing["agenda_sha256"], sha256(agenda).hexdigest())
            self.assertTrue(30 * 60000 <= timing["duration_ms"] <= 60 * 60000)
            self.assertEqual([m["id"] for m in timing["modules"]], [m["id"] for m in content])
            recordings = json.loads(screening.read(new + "recordings.json"))
            available = {r["id"] for r in recordings["recordings"]}
            for module, measured, cue in zip(content, timing["modules"], plan["segments"], strict=True):
                self.assertEqual(module["title"], cue["label"])
                self.assertLessEqual(measured["duration_ms"], cue["minutes"] * 60000)
                self.assertTrue(all(set(card["sources"]) <= available for card in module["cards"]))
            project = json.loads(screening.read(new + "lecture.json"))
            self.assertEqual(project["schema_version"], "1.0")
            self.assertEqual(len(project["sections"]), 9)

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
