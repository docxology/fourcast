"""Explicit local lesson imports. Manifests never supply filenames or commands."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import stat

from .identity import Refused
from .launch import _label

LIMITS = {"lesson.mp4": 512 << 20, "poster.jpg": 8 << 20, "captions.vtt": 2 << 20,
          "captions.srt": 2 << 20, "transcript.txt": 2 << 20}
FIELDS = {"version", "bundle", "title", "agenda_sha256", "segment", "duration_ms",
          "chapters", "credits", "rights", "sha256"}


def _read(path, limit):
    entry = path.lstat()
    if not stat.S_ISREG(entry.st_mode) or entry.st_size > limit:
        raise ValueError("Expected a regular lesson file.")
    with path.open("rb") as f:
        data = f.read(entry.st_size + 1)
    _check(len(data) == entry.st_size)
    if not 0 < len(data) <= limit:
        raise ValueError("Invalid lesson file size.")
    return data


def _pairs(rows):
    if len(dict(rows)) != len(rows):
        raise ValueError("Duplicate manifest key.")
    return dict(rows)


def _check(condition):
    if not condition:
        raise ValueError("Invalid lesson pack or agenda mismatch.")


@dataclass(frozen=True)
class Lesson:
    directory: Path
    manifest: dict
    stamp: tuple

    def content(self, name):
        if name not in LIMITS:
            raise ValueError("Unknown file.")
        data = _read(self.directory / name, LIMITS[name])
        _check(sha256(data).hexdigest() == self.manifest["sha256"][name])
        return data

    def video_stamp(self):
        s = (self.directory / "lesson.mp4").lstat()
        return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns

    def native_scene(self, binding):
        if not binding or binding["sha256"] != self.manifest["agenda_sha256"]:
            raise ValueError("Supply matching local scene bindings.")
        scenes = binding["scenes"]
        scene = scenes[self.manifest["segment"] - 1]
        if scenes.count(scene) != 1:
            raise ValueError("Use a dedicated OBS scene for the lesson segment.")
        return scene

    def observe(self, console, state):
        """Inspect one direct OBS Media Source, without exposing its filesystem path."""
        info = {"manifest": self.manifest, "verified": False}
        if state["lock"] or not state["studio"]:
            return info
        try:
            scene = self.native_scene(console.binding)
            if self.video_stamp() != self.stamp:
                return info
            rows = console.call("GetSceneItemList", sceneUuid=scene)["sceneItems"]
            active = [row for row in rows if row["sceneItemEnabled"]]
            if len(active) != 1 or active[0].get("inputKind") != "ffmpeg_source":
                return info
            source = active[0]["sourceUuid"]
            settings = console.call("GetInputSettings", inputUuid=source)["inputSettings"]
            if (settings.get("is_local_file") is False or settings.get("looping")
                    or settings.get("restart_on_activate") is False
                    or settings.get("local_file") != str(self.directory / "lesson.mp4")):
                return info
            media = console.call("GetMediaInputStatus", inputUuid=source)
            phase = media["mediaState"].removeprefix("OBS_MEDIA_STATE_")
            if phase not in ("NONE", "OPENING", "BUFFERING", "PLAYING", "PAUSED", "STOPPED", "ENDED"):
                return info
            cursor = media.get("mediaCursor")
            if cursor is None and phase in ("NONE", "OPENING", "STOPPED", "ENDED"):
                cursor = 0
            length = media.get("mediaDuration") or 0
            if (type(cursor) is not int or type(length) is not int or cursor < 0
                    or (length and abs(length - self.manifest["duration_ms"]) > 150)):
                return info
            return dict(info, verified=True, scene=scene, source=source,
                        position=cursor, phase=phase, active=state["program"] == scene)
        except (OSError, RuntimeError, KeyError, ValueError, TypeError, AttributeError, IndexError):
            return info

    def before_take(self, console, state):
        scene = self.native_scene(console.binding)
        if scene not in (state["program"], state["preview"]):
            return None
        media = self.observe(console, state)
        if not media["verified"]:
            # Never block a safety cut away from an unverified Program.
            if state["preview"] == scene:
                raise Refused("Check the dedicated lesson source before the take.")
            return None
        identity = media["source"]
        if state["preview"] == scene:
            if (console.call("GetSourceActive", sourceUuid=identity)["videoActive"] is not False
                    or media["phase"] not in ("NONE", "ENDED", "STOPPED")):
                raise Refused("The lesson is already active. Use a dedicated input.")
            if (console.call("GetInputMute", inputUuid=identity)["inputMuted"] is not False
                    or not any(console.call("GetInputAudioTracks", inputUuid=identity)["inputAudioTracks"].values())):
                raise Refused("Check lesson mute and audio routing.")
        elif any(item["source"] == identity and item["visible"] for item in state["items"]):
            raise Refused("This return scene reuses the lesson input. Choose a separate scene.")
        return media

    def after_take(self, console, before):
        if before["active"]:
            console.wait_for(lambda: console.call("GetSourceActive", sourceUuid=before["source"])["videoActive"] is False)
        else:
            self.confirm(console, before, "PLAYING")

    def confirm(self, console, before, phase, *, restarting=False):
        def observed():
            state, _ = console.context()
            now = self.observe(console, state)
            if not now.get("active") or now["source"] != before["source"]:
                raise Refused("Lesson source changed. Check Program and audio.")
            return now["phase"] == phase and (not restarting or now["position"] < 1000)
        console.wait_for(observed)

    def control(self, console, state, payload):
        media = self.observe(console, state)
        operation = payload.get("operation")
        valid = {"PAUSE": ("PLAYING",), "PLAY": ("PAUSED",),
                 "RESTART": ("PLAYING", "PAUSED", "STOPPED", "ENDED")}
        if (console.mode != "test" or not media.get("active") or media["source"] != payload.get("source")
                or not isinstance(operation, str) or media["phase"] not in valid.get(operation, ())):
            raise Refused("Recheck the dedicated lesson on Program.")
        if operation == "RESTART" and media["phase"] == "PLAYING" and media["position"] < 1000:
            raise Refused("Let the first second play before restarting.")
        # Status reads can span a context change. Recheck the output and bus guard.
        latest = self.observe(console, console.checked(payload))
        if not latest.get("active") or (latest["source"], latest["phase"]) != (media["source"], media["phase"]):
            raise Refused("Lesson changed. Check playback.")
        console.call("TriggerMediaInputAction", inputUuid=media["source"],
                     mediaAction="OBS_WEBSOCKET_MEDIA_INPUT_ACTION_" + operation)
        self.confirm(console, media, "PAUSED" if operation == "PAUSE" else "PLAYING",
                     restarting=operation == "RESTART")


def load_lesson(directory, launch):
    if not launch or directory.is_symlink() or not directory.is_dir():
        raise ValueError("Supply a lesson directory and its agenda.")
    directory = directory.resolve(strict=True)
    _check({p.name for p in directory.iterdir()} == set(LIMITS) | {"lesson.json"})
    data = _read(directory / "lesson.json", 128 << 10)
    m = json.loads(data.decode("utf-8"), object_pairs_hook=_pairs)
    _check(isinstance(m, dict) and set(m) == FIELDS)
    _check(type(m["version"]) is int and m["version"] == 1)
    _check(m["agenda_sha256"] == launch["sha256"])
    _check(isinstance(m["bundle"], str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", m["bundle"]))
    _label(m["title"], 200)
    _label(m["rights"], 2048)
    _check(isinstance(m["credits"], list) and 1 <= len(m["credits"]) <= 128)
    for credit in m["credits"]:
        _label(credit, 2048)
    segments = launch["bundle"]["segments"]
    n = m["segment"]
    _check(type(n) is int and 1 <= n <= len(segments))
    duration = m["duration_ms"]
    _check(type(duration) is int and 0 < duration <= segments[n - 1]["minutes"] * 60000 + 100)
    _check(isinstance(m["chapters"], list) and 1 <= len(m["chapters"]) <= 256)
    previous = -1
    for chapter in m["chapters"]:
        _check(isinstance(chapter, dict) and set(chapter) == {"start_ms", "title"})
        t = chapter["start_ms"]
        _check(type(t) is int and previous < t < duration and (previous >= 0 or t == 0))
        _label(chapter["title"], 200)
        previous = t
    _check(isinstance(m["sha256"], dict) and set(m["sha256"]) == set(LIMITS))
    lesson = Lesson(directory, m, ())
    stamp = lesson.video_stamp()
    for name in LIMITS:
        blob = lesson.content(name)
        if name == "lesson.mp4":
            _check(blob[4:8] == b"ftyp")
        elif name == "poster.jpg":
            _check(blob.startswith(b"\xff\xd8\xff"))
        else:
            text = blob.decode("utf-8-sig")
            _check(text.strip() and (name != "captions.vtt" or text.startswith("WEBVTT")))
        del blob
    _check(stamp == lesson.video_stamp())
    return Lesson(directory, m, stamp)
