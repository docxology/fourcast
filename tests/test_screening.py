"""Check the source edition without downloading the film or contacting OBS."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

from fourcast.launch import load_plan
from fourcast.lesson import LIMITS, load_lesson


class Screening(unittest.TestCase):
    def test_within_the_wind(self):
        root = Path(__file__).resolve().parents[1] / "examples" / "within-the-wind"
        plan = load_plan(root / "within-the-wind.json")
        folder = root / "lessons" / "within-the-wind"
        manifest = json.loads((folder / "lesson.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["bundle"], folder.name)
        self.assertEqual(manifest["agenda_sha256"], plan["sha256"])
        self.assertEqual(set(manifest["sha256"]), set(LIMITS))
        self.assertEqual(manifest["segment"], 2)
        rows = plan["bundle"]["segments"]
        self.assertEqual([r["minutes"] for r in rows], [1, 10, 3, 1])
        self.assertEqual(rows[2]["role"], "Discussion")
        self.assertEqual(manifest["duration_ms"], rows[1]["minutes"] * 60_000)
        self.assertEqual([c["start_ms"] for c in manifest["chapters"]], list(range(0, 600_000, 30_000)))
        for name, digest in manifest["sha256"].items():
            if name != "lesson.mp4":
                self.assertEqual(sha256((folder / name).read_bytes()).hexdigest(), digest)
        # A checkout can optionally include the reviewed release asset.
        if (folder / "lesson.mp4").exists():
            self.assertEqual(load_lesson(folder, plan).manifest, manifest)
        transcript = (folder / "transcript.txt").read_text(encoding="utf-8")
        for chapter in manifest["chapters"]:
            self.assertIn(chapter["title"], transcript)
        vtt = (folder / "captions.vtt").read_text(encoding="utf-8")
        srt = (folder / "captions.srt").read_text(encoding="utf-8")
        self.assertEqual(vtt.count(" --> "), 100)
        def normalize(block):
            number, timing, words = block.split("\n", 2)
            self.assertTrue(number.isdecimal())
            return timing.replace(",", ".") + "\n" + words

        cues = [normalize(block) for block in srt.strip().split("\n\n")]
        self.assertEqual(vtt.strip().split("\n\n"), ["WEBVTT", *cues])
