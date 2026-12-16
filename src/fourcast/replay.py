"""Build an offline, read-only replay of a DemoCreate edit and its source clocks."""
import argparse
from array import array
from hashlib import file_digest, sha256
from html import unescape
import json
import math
from pathlib import Path
import re
import subprocess
import sys

from .identity import Refused
from .kits import example_path
from .launch import _label, load_plan
from .lesson import load_lesson

ASSETS = Path(__file__).with_name("replay_assets")
MAX_MS = 3_600_000
NAME = r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,99}"
FIELDS = {"id", "title", "delivery", "lesson", "lesson_at_ms",
          "desk", "program", "events"}
CLOCK = r"(\d{2}):([0-5]\d):([0-5]\d)\.(\d{3})"


class InvalidReplay(ValueError):
    """A fixed diagnostic safe to display without including input data."""


def require(ok, message="Invalid replay data."):
    if not ok:
        raise InvalidReplay(message)


def number(value, limit=MAX_MS):
    require(type(value) is int and 0 <= value <= limit, "Invalid count or timestamp.")
    return value


def rows(items, limit=1024):
    require(isinstance(items, list) and 1 <= len(items) <= limit)
    return items


def local(root, name, directory=False):
    require(isinstance(name, str) and len(name) <= 512)
    path = root
    for part in name.split("/"):
        require(re.fullmatch(NAME, part) and not part.endswith("."), "Expected a local relative path.")
        path /= part
        require(not path.is_symlink(), "Replay inputs cannot be symlinks.")
    require(path.is_dir() if directory else path.is_file(), "Missing replay input.")
    return path


def read(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 2 << 20)
    return path.read_bytes()


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), "Duplicate field.")
    return dict(pairs)


def document(path, *, versioned=True):
    data = json.loads(read(path).decode("utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(data, dict) and (not versioned or number(data["version"]) == 1))
    return data


def captions(blob, duration):
    def ms(h, m, s, frac):
        return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(frac)

    head, *blocks = blob.decode("utf-8-sig").replace("\r\n", "\n").strip().split("\n\n")
    require(head == "WEBVTT", "Expected WebVTT captions.")
    result = []
    for block in rows(blocks, 5000):
        stamp, *lines = block.splitlines()
        match = re.fullmatch(CLOCK + " --> " + CLOCK, stamp, re.ASCII)
        require(match, "Expected plain WebVTT cues.")
        parts = match.groups()
        a, b = ms(*parts[:4]), ms(*parts[4:])
        require((not result or result[-1][1] <= a) and a < b <= duration,
                "Caption outside the edit or overlapping.")
        # Decode WebVTT transport escapes exactly once. The browser renders
        # the resulting cue as text, including literal angle brackets.
        text = re.sub(r"&(amp|lt|gt|lrm|rlm|nbsp);", lambda m: unescape(m[0]), " ".join(lines))
        result.append([a, b, _label(text, 1000)])
    return result


def timeline(recipe, report, lesson, anchor):
    """Map film time to the common source clock, removing each recording's lead-in."""
    duration = number(report["duration_ms"])
    require(duration > 0 and recipe["title"] == report["title"])
    lead = recipe["offsets_ms"]
    require(set(lead) == {"desk", "program"})
    offsets = {key: number(lead[key]) for key in lead}
    offsets["lesson"] = 0
    spans, cuts = [], []
    cursor = 0
    for clip, cut in zip(rows(recipe["clips"]), rows(report["cuts"]), strict=True):
        source = clip["source"]
        start, end = number(clip["start_ms"]), number(clip["end_ms"])
        require(source in offsets and start < end)
        length = end - start
        require(cut["source"] == source and number(cut["first_frame"]) * 1000 == cursor * 30
                and number(cut["frames"]) * 1000 == length * 30
                and number(cut["source_start_ms"], MAX_MS * 2) == start + offsets[source]
                and number(cut["source_end_ms"], MAX_MS * 2) == end + offsets[source],
                "Recipe and rendered frame ranges disagree.")
        if source == "lesson":
            require(end <= lesson["duration_ms"], "Lesson excerpt exceeds the pack.")
            start += anchor
        require(start + length <= MAX_MS)
        if spans and spans[-1][2] + (cursor - spans[-1][0]) == start:
            spans[-1][1] += length
        else:
            spans.append([cursor, cursor + length, start])
        cuts.append([cursor, source])
        cursor += length
    require(cursor == duration and number(report["frames"]) * 1000 == duration * 30,
            "Edit duration differs from its cuts.")
    return spans, cuts


def shot_timeline(edit, report, lesson, anchor):
    """Map 30 fps composite shots. Cards have no source time or bus state."""
    require(number(edit["fps"]) == 30 and number(edit["duration_ms"]) == number(report["duration_ms"]))
    require(report["verification"]["lesson_sha256"] == lesson["sha256"]["lesson.mp4"],
            "The edit references a different lesson.")
    spans, cuts, cursor = [], [], 0
    anchors = {number(a["start_ms"]): a["title"] for a in rows(edit["anchors_ms"])}
    require(all(anchors.get(c["start_ms"]) == c["title"] for c in rows(report["chapters"])),
            "Edit anchors and chapters disagree.")
    for index, shot in enumerate(rows(edit["shots"])):
        require(number(shot["index"]) == index and number(shot["start"]) == cursor)
        frames = number(shot["frames"])
        require(frames > 0)
        first, end = round(cursor * 1000 / 30), round((cursor + frames) * 1000 / 30)
        kind = shot["kind"]
        require(kind in ("pair", "native-audio", "replay", "lesson", "card"))
        value = shot["source"]
        require(type(value) in (float, int) and 0 <= value <= MAX_MS / 1000
                and math.isclose(value * 30, round(value * 30), abs_tol=1e-6))
        start = round(value * 1000)
        source_end = round((round(value * 30) + frames) * 1000 / 30)
        if kind == "lesson":
            require(source_end <= lesson["duration_ms"])
            start += anchor
            source_end += anchor
        require(kind == "card" or source_end <= MAX_MS)
        cuts.append([first, kind])
        if kind == "card":
            spans.append([first, end, None])
        elif spans and spans[-1][2] is not None and abs(
                spans[-1][2] + first - spans[-1][0] - start) <= 1:
            # Two independent frame-to-ms conversions can round in opposite directions.
            spans[-1][1] = end
        else:
            spans.append([first, end, start])
        cursor += frames
    require(cursor == number(report["frames"]) and spans[-1][1] == report["duration_ms"]
            and any(s is not None for _, _, s in spans), "Incomplete shot map.")
    return spans, cuts


def states(events, count, spans, initial_preview=0):
    """Fold source events before each edit join. Keep agenda indexes even for reused roles."""
    changes = []
    program = preview = 0
    for event in rows(events):
        require(set(event) == {"kind", "at_ms", "row"})
        at, kind, row = number(event["at_ms"]), event["kind"], number(event["row"], count)
        require(row and kind in ("program", "preview"))
        require(at > changes[-1][0] if changes else at == 0 and kind == "program",
                "Start with Program at zero and use increasing event times.")
        if kind == "program":
            preview, program = (program or number(initial_preview, count)), row
        else:
            preview = row
        changes.append([at, kind, preview, program])
    result = []
    for first, end, source in spans:
        if source is None:
            result.append([first, "card", 0, 0])
            continue
        active = next(row for row in reversed(changes) if row[0] <= source)
        result.append([first, "join" if first or source else "start", *active[2:]])
        result.extend([first + at - source, kind, p, g] for at, kind, p, g in changes
                      if source < at < source + end - first)
        require(len(result) <= 4096, "Too many scene changes.")
    return result


def waveform(path, duration):
    """One PCM sample per millisecond, reduced to at most 1,600 peak bins."""
    job = subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
        "-f", "mov", "-i", str(path.resolve()), "-map", "0:a:0", "-t", f"{duration / 1000:.3f}",
        "-ac", "1", "-ar", "1000", "-f", "s16le", "-"
    ], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120, check=True)
    samples = array("h", job.stdout)
    if sys.byteorder != "little":
        samples.byteswap()
    require(abs(len(samples) - duration) <= 50 and samples, "Unexpected film audio length.")
    step = (duration + 1599) // 1600
    return [round(100 * (max(map(abs, samples[i:i + step])) / 32768) ** 0.6)
            for i in range(0, len(samples), step)]


def film_data(root, spec, measure):
    require(isinstance(spec, dict) and FIELDS <= set(spec) <= FIELDS | {"agenda", "example", "note", "initial_preview", "recipe", "shot_map"})
    require(("agenda" in spec) != ("example" in spec))
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", spec["id"]))
    plan = load_plan(example_path(spec["example"]) if "example" in spec else local(root, spec["agenda"]))
    pack = local(root, spec["lesson"], True)
    lesson = load_lesson(pack, plan).manifest
    delivery = local(root, spec["delivery"], True)
    report = document(delivery / "report.json")
    anchor = number(spec["lesson_at_ms"])
    require(("recipe" in spec) != ("shot_map" in spec))
    if "recipe" in spec:
        path = local(root, spec["recipe"])
        recipe = document(path)
        if "input_sha256" in report:
            hashes = report["input_sha256"]
            require(isinstance(hashes, dict) and hashes.get("recipe") == sha256(read(path)).hexdigest()
                    and hashes.get("lesson.json") == sha256(read(pack / "lesson.json")).hexdigest()
                    and hashes.get("lesson.mp4") == lesson["sha256"]["lesson.mp4"],
                    "Recipe or pack digest differs from the editor's input.")
        require(isinstance(report["lesson"], dict) and type(report["lesson"].get("segment")) is int)
        require(report["lesson"] == {key: lesson[key] for key in
                ("bundle", "agenda_sha256", "segment", "credits", "rights")},
                "Film and lesson refer to different agendas or credits.")
        spans, cuts = timeline(recipe, report, lesson, anchor)
    else:
        edit = document(local(root, spec["shot_map"]), versioned=False)
        spans, cuts = shot_timeline(edit, report, lesson, anchor)
    duration = report["duration_ms"]
    segments = plan["bundle"]["segments"]
    changes = states(spec["events"], len(segments), spans, spec.get("initial_preview", 0))
    chapters = []
    for row in rows(report["chapters"]):
        at = number(row["start_ms"])
        require(at < duration and (at > chapters[-1][0] if chapters else at == 0))
        chapters.append([at, _label(row["title"], 240)])
    video = local(delivery, "video.mp4")
    with video.open("rb") as f:
        require(f.read(8)[4:] == b"ftyp", "Missing MP4 header.")
        f.seek(0)
        digest = file_digest(f, "sha256").hexdigest()
    blob = read(delivery / "captions.vtt")
    require(digest == report["sha256"]["video.mp4"]
            and sha256(blob).hexdigest() == report["sha256"]["captions.vtt"],
            "Film or captions differ from the delivery report.")
    cues = captions(blob, duration)
    require(len(cues) == number(report["captions"]))
    for lane in ("desk", "program"):
        feed = local(root, spec[lane])
        with feed.open("rb") as f:
            require(feed.suffix == ".mp4" and f.read(8)[4:] == b"ftyp", "Expected MP4 source.")
    return dict(id=spec["id"], title=_label(spec["title"], 120), digest=digest,
                edit=video.relative_to(root).as_posix(), desk=spec["desk"], program=spec["program"],
                lesson=spec["lesson"] + "/lesson.mp4", lessonAt=anchor,
                lessonLength=lesson["duration_ms"], lessonTitle=lesson["title"],
                note=_label(spec["note"], 320) if "note" in spec else "",
                duration=duration, chapters=chapters, cues=cues, changes=changes, spans=spans,
                cuts=cuts, roles=[[row["role"], row["label"]] for row in segments],
                peaks=waveform(video, duration) if measure else [])


def build(path, measure=False):
    spec = document(path)
    require(set(spec) == {"version", "films"})
    films = []
    for i, item in enumerate(rows(spec["films"], 64), 1):
        try:
            film = film_data(path.parent, item, measure)
            require(all(other["id"] != film["id"] for other in films), "Duplicate film id.")
            films.append(film)
        except (KeyError, TypeError, AttributeError, IndexError, Refused, OSError, ValueError,
                subprocess.SubprocessError, RecursionError) as error:
            # Do not echo a filename, malformed JSON payload or a native scene name.
            reason = str(error) if isinstance(error, InvalidReplay) else "Invalid or missing media, agenda, recipe or report."
            raise InvalidReplay(f"Check film {i}. {reason}") from error
    return films


def render(films):
    data = json.dumps(films, ensure_ascii=True, separators=(",", ":"))
    require(len(data) < 16 << 20, "Split this library into smaller projects.")
    page = (ASSETS / "page.html").read_text(encoding="utf-8")
    for name in ("player.css", "player.js", "../static/mark.svg"):
        page = page.replace("{{" + name + "}}", (ASSETS / name).read_text(encoding="utf-8"))
    return page.replace("{{DATA}}", data.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--waveform", action="store_true", help="Measure film audio with local FFmpeg")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Validate without writing")
    mode.add_argument("--out", help="New HTML filename beside the project")
    args = parser.parse_args(argv)
    if args.out is not None and not re.fullmatch(NAME + r"\.html", args.out):
        parser.error("Choose a simple .html filename beside the project.")
    try:
        films = build(args.project, args.waveform)
        page = render(films)
        if args.out is not None:
            with (args.project.parent / args.out).open("x", encoding="utf-8") as f:
                f.write(page)
    except FileExistsError:
        parser.error("Choose a new output name.")
    except (KeyError, TypeError, ValueError, OSError, RecursionError) as error:
        parser.error(str(error) if isinstance(error, InvalidReplay) else "Check the project and local files.")
    print(json.dumps({"films": len(films), **{key: sum(len(f[key]) for f in films)
                                              for key in ("chapters", "cues", "changes")}}))


if __name__ == "__main__":
    main()
