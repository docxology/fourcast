"""Offline replay contracts exercised against synthetic, local-only projects."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from fourcast import replay


# The default build verifies signatures and hashes without decoding video.
MP4 = b"\x00\x00\x00\x10ftypisom\x00\x00\x00\x01"
VTT = (b"\xef\xbb\xbfWEBVTT\r\n\r\n00:00:00.100 --> 00:00:00.900\r\nOne\r\ntwo\r\n\r\n"
       b"00:00:00.900 --> 00:00:03.300\r\nThree\r\n")


def write_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


class ReplayTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "project"
        self.root.mkdir()
        self.project = self.root / "project.json"
        self.delivery = self.root / "delivery"
        self.delivery.mkdir()
        lesson = self.root / "lesson"
        lesson.mkdir()
        agenda = self.root / "agenda.json"
        write_json(agenda, dict(version=1, title="Practice", segments=[
            dict(role="Host", label="Welcome", minutes=1),
            dict(role="Slides", label="Lesson", minutes=1),
            dict(role="Host", label="Close", minutes=1),
        ]))
        identity = dict(bundle="practice", agenda_sha256=sha256(agenda.read_bytes()).hexdigest(),
                        segment=2, credits=["Studio"], rights="Test")
        assets = {"lesson.mp4": MP4, "poster.jpg": b"\xff\xd8\xff", "captions.vtt": b"WEBVTT\n",
                  "captions.srt": b"1", "transcript.txt": b"Lesson"}
        for name, data in assets.items():
            (lesson / name).write_bytes(data)
        write_json(lesson / "lesson.json", dict(
            identity, version=1, title="Pack", duration_ms=1200,
            chapters=[dict(start_ms=0, title="Learn")],
            sha256={name: sha256(data).hexdigest() for name, data in assets.items()},
        ))
        for name in ("desk.mp4", "program.mp4"):
            (self.root / name).write_bytes(MP4)
        self.recipe = dict(version=1, title="Edit", offsets_ms=dict(desk=120, program=250),
                           clips=[dict(source="desk", start_ms=0, end_ms=1000),
                                  dict(source="program", start_ms=1000, end_ms=1500),
                                  dict(source="lesson", start_ms=200, end_ms=1000),
                                  dict(source="desk", start_ms=0, end_ms=1000)])
        write_json(self.root / "recipe.json", self.recipe)
        self.report = dict(
            version=1, title="Edit", frames=99, duration_ms=3300, lesson=identity,
            cuts=[dict(source="desk", first_frame=0, frames=30, source_start_ms=120, source_end_ms=1120),
                  dict(source="program", first_frame=30, frames=15, source_start_ms=1250, source_end_ms=1750),
                  dict(source="lesson", first_frame=45, frames=24, source_start_ms=200, source_end_ms=1000),
                  dict(source="desk", first_frame=69, frames=30, source_start_ms=120, source_end_ms=1120)],
            chapters=[dict(start_ms=0, title="Open"), dict(start_ms=1500, title="Show")],
            captions=2, sha256={},
        )
        self.media("video.mp4", MP4)
        self.media("captions.vtt", VTT)
        self.film = dict(
            id="practice", title="Practice film", agenda="agenda.json", lesson="lesson",
            recipe="recipe.json", delivery="delivery", desk="desk.mp4", program="program.mp4",
            lesson_at_ms=2400, events=[
                dict(kind=kind, at_ms=at, row=row) for at, kind, row in (
                    (0, "program", 1), (200, "preview", 2), (1000, "program", 2),
                    (1500, "preview", 3), (2200, "program", 3), (2600, "preview", 1),
                    (3000, "program", 1), (3400, "preview", 3),
                )
            ],
        )
        self.save(self.film)

    def media(self, name, data):
        (self.delivery / name).write_bytes(data)
        self.report["sha256"][name] = sha256(data).hexdigest()
        write_json(self.delivery / "report.json", self.report)

    def save(self, *films):
        write_json(self.project, dict(version=1, films=films))

    def cli(self, *args, error=False):
        output, diagnostic = StringIO(), StringIO()
        with redirect_stdout(output), redirect_stderr(diagnostic):
            if error:
                with self.assertRaises(SystemExit) as raised:
                    replay.main([str(self.project), *args])
                self.assertEqual(raised.exception.code, 2)
                self.assertEqual(output.getvalue(), "")
                return diagnostic.getvalue()
            replay.main([str(self.project), *args])
        self.assertEqual(diagnostic.getvalue(), "")
        return json.loads(output.getvalue())

    def test_edit_rewinds_and_skips_on_a_shared_clock(self):
        film, = replay.build(self.project)
        self.assertEqual(film["cuts"], [[0, "desk"], [1000, "program"], [1500, "lesson"], [2300, "desk"]])
        # The first switch changes the camera but preserves the source clock.
        self.assertEqual(film["spans"], [[0, 1500, 0], [1500, 2300, 2600], [2300, 3300, 0]])
        # A join includes the state at its incoming time, excluding the outgoing
        # endpoint. Returning to the opening must also rewind Preview.
        self.assertEqual(film["changes"], [
            [0, "start", 0, 1], [200, "preview", 2, 1], [1000, "program", 1, 2],
            [1500, "join", 1, 3], [1900, "program", 3, 1],
            [2300, "join", 0, 1], [2500, "preview", 2, 1],
        ])
        self.assertEqual(film["roles"], [["Host", "Welcome"], ["Slides", "Lesson"], ["Host", "Close"]])
        self.assertEqual(film["cues"], [[100, 900, "One two"], [900, 3300, "Three"]])
        self.assertEqual(film["chapters"], [[0, "Open"], [1500, "Show"]])
        self.assertEqual(film["digest"], sha256(MP4).hexdigest())
        self.assertEqual(film["edit"], "delivery/video.mp4")
        self.assertEqual(film["lesson"], "lesson/lesson.mp4")
        self.assertEqual(film["peaks"], [])

    def test_composite_edit_keeps_replays_and_drops_the_clock_for_cards(self):
        project = dict(self.film, shot_map="shots.json")
        del project["recipe"]
        self.save(project)
        verification = {"lesson_sha256": sha256(MP4).hexdigest()}
        report = dict(self.report, verification=verification)
        del report["lesson"], report["cuts"]
        write_json(self.delivery / "report.json", report)
        shots = [
            dict(index=0, start=0, frames=17, source=1, kind="pair"),
            dict(index=1, start=17, frames=28, source=1 + 17 / 30, kind="native-audio"),
            dict(index=2, start=45, frames=24, source=.2, kind="lesson"),
            dict(index=3, start=69, frames=15, source=0, kind="replay"),
            dict(index=4, start=84, frames=15, source=0, kind="card"),
        ]
        edit = dict(fps=30, duration_ms=3300, anchors_ms=report["chapters"], shots=shots)
        write_json(self.root / "shots.json", edit)
        film, = replay.build(self.project)
        self.assertEqual(film["spans"], [
            [0, 1500, 1000], [1500, 2300, 2600], [2300, 2800, 0], [2800, 3300, None],
        ])
        self.assertEqual(film["changes"][-1], [2800, "card", 0, 0])
        for key, bad in (("frames", 0), ("index", 1), ("source", .0005),
                         ("kind", "unknown"), ("start", 2), ("source", True)):
            write_json(self.root / "shots.json", dict(edit, shots=[dict(shots[0], **{key: bad}), *shots[1:]]))
            self.cli("--check", error=True)
        write_json(self.root / "shots.json", edit)
        self.save(dict(self.film, shot_map="shots.json"))
        self.cli("--check", error=True)
        self.save(project)
        verification["lesson_sha256"] = "0" * 64
        write_json(self.delivery / "report.json", report)
        self.cli("--check", error=True)

    def test_last_lesson_frame_is_independent_of_output_rounding(self):
        report = dict(self.report, verification={"lesson_sha256": sha256(MP4).hexdigest()})
        lesson = dict(duration_ms=1200, sha256={"lesson.mp4": sha256(MP4).hexdigest()})
        for frame in (1, 2, 3):
            shots = [
                dict(index=0, start=0, frames=frame, source=0, kind="card"),
                dict(index=1, start=frame, frames=1, source=35 / 30, kind="lesson"),
                dict(index=2, start=frame + 1, frames=98 - frame, source=0, kind="card"),
            ]
            edit = dict(fps=30, duration_ms=3300, anchors_ms=report["chapters"], shots=shots)
            spans, _ = replay.shot_timeline(edit, report, lesson, 1000)
            self.assertEqual(spans[1][2], 2167)
            shots[1]["source"] = 1.2
            with self.assertRaises(replay.InvalidReplay):
                replay.shot_timeline(edit, report, lesson, 1000)

    def test_exact_editor_input_digests_when_present(self):
        inputs = {"recipe": sha256((self.root / "recipe.json").read_bytes()).hexdigest(),
                  "lesson.json": sha256((self.root / "lesson/lesson.json").read_bytes()).hexdigest(),
                  "lesson.mp4": sha256(MP4).hexdigest()}
        report = self.delivery / "report.json"
        write_json(report, dict(self.report, input_sha256=inputs))
        self.cli("--check")
        for key in inputs:
            write_json(report, dict(self.report, input_sha256={**inputs, key: "0" * 64}))
            self.assertIn("digest", self.cli("--check", error=True))

    def test_recorded_initial_preview_survives_a_rewind(self):
        self.save(dict(self.film, initial_preview=3))
        film, = replay.build(self.project)
        self.assertEqual(film["changes"][0], [0, "start", 3, 1])
        self.assertEqual(film["changes"][5], [2300, "join", 3, 1])
        for invalid in (-1, 4, True, 3.0):
            self.save(dict(self.film, initial_preview=invalid))
            self.cli("--check", error=True)

    def test_digest_changes_in_delivery_lesson_and_agenda_are_rejected(self):
        for name in ("delivery/video.mp4", "delivery/captions.vtt", "lesson/lesson.mp4", "agenda.json"):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaises(replay.InvalidReplay):
                    replay.build(self.project)
                path.write_bytes(original)

    def test_report_must_describe_the_exact_pack_and_recipe(self):
        for update in (dict(title="Wrong"), dict(frames=98), dict(duration_ms=3301),
                       dict(lesson=dict(self.report["lesson"], credits=["Other"])),
                       dict(lesson=dict(self.report["lesson"], segment=2.0)),
                       dict(cuts=self.report["cuts"][:-1]), dict(captions=True),
                       dict(chapters=[dict(start_ms=10, title="Late")])):
            with self.subTest(fields=update.keys()), self.assertRaises(replay.InvalidReplay):
                write_json(self.delivery / "report.json", dict(self.report, **update))
                replay.build(self.project)

    def test_source_offsets_and_frame_boundaries_are_checked_per_cut(self):
        for change in (dict(source="desk"), dict(first_frame=29), dict(frames=16),
                       dict(source_start_ms=1251), dict(source_end_ms=1751)):
            with self.subTest(change=change), self.assertRaises(replay.InvalidReplay):
                cuts = self.report["cuts"].copy()
                cuts[1] = dict(cuts[1], **change)
                write_json(self.delivery / "report.json", dict(self.report, cuts=cuts))
                replay.build(self.project)

    def test_recipe_cannot_overrun_even_a_correctly_bound_lesson(self):
        manifest = self.root / "lesson" / "lesson.json"
        lesson = json.loads(manifest.read_bytes())
        write_json(manifest, dict(lesson, duration_ms=999))
        with self.assertRaisesRegex(replay.InvalidReplay, "Lesson excerpt"):
            replay.build(self.project)

    def test_webvtt_character_references_are_decoded_once_as_text(self):
        self.media("captions.vtt", VTT.replace(b"Three", b"Collect &amp; compare &lt;3 &amp;lt;"))
        film, = replay.build(self.project)
        self.assertEqual(film["cues"][-1][-1], "Collect & compare <3 &lt;")
        self.assertNotIn("compare <3", replay.render([film]))

    def test_matching_hash_cannot_make_invalid_cues_valid(self):
        for invalid in (
            b"NOT VTT\n", b"WEBVTT\n\n00:00.000 --> 00:00.100\nShort",
            VTT.replace(b"03.300", b"03.301"),
            VTT.replace(b"00.900 -->", b"00.899 -->"),
            VTT.replace(b"03.300", b"00.900"),
            VTT.replace(b"Three", b"\xff"), VTT.replace(b"Three", b""),
        ):
            with self.subTest(cues=invalid), self.assertRaises(replay.InvalidReplay):
                self.media("captions.vtt", invalid)
                replay.build(self.project)

    def test_unsafe_paths_and_ambiguous_selections(self):
        # Both the traversal and absolute path resolve to valid fixtures.
        # A missing-file error would leave the containment rule untested.
        write_json(self.root.parent / "recipe.json", self.recipe)
        for change in (dict(recipe="../recipe.json"), dict(program="https://invalid.test/feed.mp4"),
                       dict(desk=str(self.root / "desk.mp4")), dict(lesson="./lesson"),
                       dict(example="demo"), dict(private="hidden"), dict(lesson_at_ms=False)):
            with self.subTest(change=change), self.assertRaises(replay.InvalidReplay):
                self.save(dict(self.film, **change))
                replay.build(self.project)
        self.save(self.film, self.film)
        with self.assertRaisesRegex(replay.InvalidReplay, "film 2"):
            replay.build(self.project)
        self.project.write_bytes(b'{"version":1,"version":1,"films":[]}')
        with self.assertRaisesRegex(replay.InvalidReplay, "Duplicate"):
            replay.build(self.project)

    def test_signatures_and_bounds_are_checked_before_rendering(self):
        self.media("video.mp4", b"not a movie")
        with self.assertRaisesRegex(replay.InvalidReplay, "MP4"):
            replay.build(self.project)
        self.media("video.mp4", MP4)
        for lane in ("desk", "program"):
            source = self.root / self.film[lane]
            source.write_bytes(b"invalid")
            with self.subTest(lane=lane), self.assertRaisesRegex(replay.InvalidReplay, "MP4"):
                replay.build(self.project)
            source.write_bytes(MP4)
        self.save(*(dict(self.film, id=f"show-{i}") for i in range(65)))
        with self.assertRaises(replay.InvalidReplay):
            replay.build(self.project)

    def test_symlinks_fail_even_when_their_targets_are_valid(self):
        try:
            (self.root / "alias").symlink_to(self.delivery, target_is_directory=True)
            (self.root / "linked.mp4").symlink_to(self.root / "program.mp4")
        except OSError as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        for change in (dict(delivery="alias"), dict(program="linked.mp4")):
            with self.subTest(change=change), self.assertRaises(replay.InvalidReplay):
                self.save(dict(self.film, **change))
                replay.build(self.project)

    def test_bad_scene_events_never_generate_an_output_or_echo_input(self):
        private = "LOCAL_SCENE_TEST_ONLY"
        events = self.film["events"]
        for change in (dict(kind="preview"), dict(kind=private), dict(at_ms=1),
                       dict(row=0), dict(row=True), dict(row=4), dict(extra=private)):
            with self.subTest(change=change):
                self.save(dict(self.film, events=[dict(events[0], **change), *events[1:]]))
                error = self.cli("--out", "invalid.html", error=True)
                self.assertIn("film 1", error)
                self.assertNotIn(private, error)
                self.assertNotIn(str(self.root), error)
                self.assertFalse((self.root / "invalid.html").exists())

    def test_second_film_with_out_of_order_events_aborts_the_whole_library(self):
        events = self.film["events"]
        for at in (199, 200):
            with self.subTest(at=at):
                bad = dict(self.film, id="second", events=[*events[:2], dict(events[2], at_ms=at)])
                self.save(self.film, bad)
                self.assertIn("film 2", self.cli("--out", "library.html", error=True))
                self.assertFalse((self.root / "library.html").exists())

    def test_cli_check_is_read_only_and_output_is_exclusive(self):
        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        summary = self.cli("--check")
        self.assertEqual(summary, dict(films=1, chapters=2, cues=2, changes=7))
        self.assertEqual(snapshot(), before)
        self.assertEqual(self.cli("--out", "viewer.html"), summary)
        output = self.root / "viewer.html"
        self.assertTrue(output.is_file())
        output.write_bytes(b"existing")
        self.assertIn("new output", self.cli("--out", "viewer.html", error=True))
        self.assertEqual(output.read_bytes(), b"existing")
        self.cli("--out", "../escape.html", error=True)
        self.assertFalse((self.root.parent / "escape.html").exists())
        self.cli("--out", "wrong.txt", error=True)
        self.cli("--check", "--out", "other.html", error=True)
        self.assertFalse((self.root / "other.html").exists())

    def test_script_closing_titles_are_text_in_the_offline_document(self):
        title = "</script><b>Text & quotes</b>"
        self.save(self.film, dict(self.film, id="second", title=title))
        self.assertEqual(self.cli("--out", "film.html"),
                         dict(films=2, chapters=4, cues=4, changes=14))
        html = (self.root / "film.html").read_text(encoding="utf-8")
        self.assertNotIn(title, html)
        contents = html.split('<script id="data" type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertNotIn("<", contents)
        self.assertNotIn("&", contents)
        self.assertEqual(json.loads(contents)[1]["title"], title)
        for placeholder in ("{{DATA}}", "{{player.css}}", "{{player.js}}", "{{../static/mark.svg}}"):
            self.assertNotIn(placeholder, html)
        self.assertNotIn(str(self.root), html)

    @unittest.skipUnless(shutil.which("ffmpeg"), "Optional FFmpeg unavailable")
    def test_optional_waveform_measures_synthetic_audio(self):
        movie = self.root / "tone.mp4"
        subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
            "sine=f=220:r=48000:d=3.3", "-c:a", "aac", "-threads", "1", str(movie),
        ], check=True, timeout=20)
        self.media("video.mp4", movie.read_bytes())
        film, = replay.build(self.project, measure=True)
        self.assertTrue(0 < len(film["peaks"]) <= 1600)
        self.assertTrue(all(0 <= value <= 100 for value in film["peaks"]))
        self.assertGreater(max(film["peaks"]), 0)
