"""Exercise both bundle readers on identical in-memory UTF-8 byte sequences."""

from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import unittest

from fourcast.launch import MAX_BYTES, _label, load_plan


SEED = 0xF04C
BOM = b"\xef\xbb\xbf"
ROW = {"role": "Host", "label": "Opening", "minutes": 1}


class File(bytes):
    def open(self, mode):
        assert mode == "rb"
        return BytesIO(self)


def agenda(**fields):
    plan = {"version": 1, "title": "Show", "segments": [ROW], **fields}
    return json.dumps(plan).encode()


def corpus():
    # Include independent byte, row, code-unit and numeric boundary cases.
    valid = agenda()
    yield valid.ljust(MAX_BYTES)
    yield valid.ljust(MAX_BYTES + 1)
    yield BOM + valid
    yield valid.replace(b"Show", b"\xff")
    yield valid.replace(b"Show", b"\xc3\xa9")
    yield valid.replace(b"Show", b"\xed\xa0\x80")
    yield valid.replace(b"1", b"1e0")
    yield valid.replace(b"1", b"NaN")
    yield valid.replace(b"1", b"1e500")
    yield valid[:-1]
    for n in (0, 1, 255, 256, 257):
        yield agenda(segments=[ROW] * n)

    rng = Random(SEED)
    strings = [
        "",
        " ",
        " padded ",
        "\ufeff",
        "\u2000界\u200a",
        "a\0b",
        "n\nm",
        "a\u0085b",
        "a\u2028b",
        "a\u2029b",
        "\u202e",
        "🎥" * 20,
        "🎥" * 21,
        "🎥" * 40,
        "🎥" * 41,
        "e\u0301",
        "\ud800",
        "\udfff",
        "👩‍💻",
        "A" * 79,
        "A" * 80,
        "A" * 81,
    ]
    numbers = [True, False, None, -1, 0, 1, 1.0, 2.5, 3.0, 1440, 1441, "1", [], {}]
    for _ in range(1024):
        key = rng.choice(("title", "version", "role", "label", "minutes", "segments"))
        if key == "segments":
            data = agenda(segments=rng.choice((None, [{}], [ROW, ROW], [None], "x")))
        elif key == "version":
            data = agenda(version=rng.choice(numbers))
        elif key == "title":
            data = agenda(title=rng.choice(strings))
        else:
            value = rng.choice(numbers if key == "minutes" else strings)
            data = agenda(segments=[{**ROW, key: value}])
        yield (BOM if rng.randrange(8) == 0 else b"") + data


def launch(raw):
    try:
        return load_plan(File(raw))["bundle"]
    except ValueError:
        return None


class BundleProperties(unittest.TestCase):
    def test_normalization_and_boundaries(self):
        raw = BOM + agenda(
            version=1.0,
            title="\ufeff  Show  ",
            segments=[dict(role="  Host ", label=" Opening ", minutes=1.0)],
        )
        data = launch(raw)
        self.assertEqual(data, json.loads(agenda()))
        self.assertIs(type(data["segments"][0]["minutes"]), int)
        self.assertEqual(launch(agenda().ljust(MAX_BYTES)), data)
        self.assertIsNone(launch(agenda().ljust(MAX_BYTES + 1)))
        for bad in ("\ufeff", "x\u0085y", "x\u2028y", "x\u2029y", "\ud800", "\udfff"):
            self.assertIsNone(launch(agenda(title=bad)))

    def test_binding_includes_original_bytes_and_exact_names(self):
        raw = BOM + agenda(title=" Show ", segments=[ROW, ROW])
        local = dict(
            profile="  Profile ",
            collection="Fixtures",
            scenes=[" A ", " A "],
            sha256=sha256(raw).hexdigest(),
        )
        binding = File(json.dumps(local).encode())
        self.assertEqual(load_plan(File(raw), binding)["binding"], local)
        for wrong in (raw[len(BOM) :], raw.replace(b" Show ", b"Show"), raw + b" "):
            with self.assertRaises(ValueError):
                load_plan(File(wrong), binding)
        for bad in [
            dict(profile="\ufeff"),
            dict(collection="\ud800"),
            dict(scenes=["A"]),
            dict(scenes=["A", "\n"]),
            dict(scenes=["A", 1]),
        ]:
            with self.assertRaises(ValueError):
                load_plan(File(raw), File(json.dumps({**local, **bad}).encode()))

    def test_seeded_binding_changes(self):
        rng = Random(0xB1D)
        for _ in range(128):
            count = rng.randint(1, 256)
            raw = File(agenda(segments=[ROW] * count))
            scenes = [f"scene-{rng.randrange(8)}" for _ in range(count)]
            local = dict(
                profile="Test",
                collection="Review",
                scenes=scenes,
                sha256=sha256(raw).hexdigest(),
            )
            binding = File(json.dumps(local).encode())
            self.assertEqual(load_plan(raw, binding)["binding"], local)
            with self.assertRaises(ValueError):
                load_plan(File(raw + b" "), binding)
            scenes[rng.randrange(count)] = rng.choice(
                (None, 0, [], {}, " ", "\u2028", "\udfff")
            )
            with self.assertRaises(ValueError):
                load_plan(raw, File(json.dumps(local).encode()))


@unittest.skipUnless(shutil.which("node"), "Browser parser comparison requires Node")
class ParserParity(unittest.TestCase):
    def run_node(self, script, values):
        result = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=Path(__file__).resolve().parents[1],
            input=json.dumps(values).encode(),
            stdout=subprocess.PIPE,
            check=True,
            timeout=15,
        )
        return json.loads(result.stdout)

    def test_unicode_label_parity(self):
        # Compare every UTF-16 code unit and sampled astral characters in
        # isolation, in the middle of a label and at both ends.
        rng = Random(0x555446)
        points = list(range(65536)) + [
            rng.randrange(0x10000, 0x110000) for _ in range(8192)
        ]
        browser = self.run_node(
            """
          import {readFileSync} from "node:fs";
          import {validLabel} from "./src/fourcast/static/bundles.mjs";
          const points = JSON.parse(readFileSync(0, "utf8"));
          function label(s) {
            try { return validLabel(s); }
            catch (error) { if (error.constructor !== Error) throw error; return null; }
          }
          process.stdout.write(JSON.stringify(points.map(cp => {
            const c = String.fromCodePoint(cp);
            return [label(c), label("a"+c+"b"), label(c+"x"+c)];
          })));
        """,
            points,
        )
        self.assertEqual(len(browser), len(points))
        for cp, actual in zip(points, browser):
            c = chr(cp)
            expected = []
            for sample in (c, "a" + c + "b", c + "x" + c):
                try:
                    expected.append(_label(sample, 80))
                except ValueError:
                    expected.append(None)
            self.assertEqual(actual, expected, f"U+{cp:04X}")

    def test_seeded_launch_and_browser_parity(self):
        files = list(corpus())
        script = """
          import {readFileSync} from "node:fs";
          import {parseBundle} from "./src/fourcast/static/bundles.mjs";
          const cases = JSON.parse(readFileSync(0, "utf8"));
          const results = cases.map(raw => {
            try { return parseBundle(Buffer.from(raw,"base64")); }
            catch (error) {
              if (error.constructor !== Error && !(error instanceof SyntaxError)) throw error;
              return null;
            }
          });
          process.stdout.write(JSON.stringify(results));
        """
        browser = self.run_node(
            script, [b64encode(raw).decode("ascii") for raw in files]
        )
        self.assertEqual(len(browser), len(files))
        self.assertGreater(sum(v is not None for v in browser), 100)
        self.assertGreater(browser.count(None), 100)
        for i, (raw, parsed) in enumerate(zip(files, browser)):
            self.assertEqual(launch(raw), parsed, f"Seed {SEED}, case {i}")
