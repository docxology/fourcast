"""A single-flight, offline-only ReviewStream presenter for a bound OBS collection."""
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import secrets
import stat
import time

from PIL import Image

from . import year
from .console import require
from .identity import fingerprint, item_stamp


def artwork(book):
    for i, card in enumerate(book["cards"]):
        yield (i, False), f"{i:03}.png"
        if card.get("figure"):
            yield (i, True), f"{i:03}-compare.png"


def _read(path, limit=8 << 20):
    entry = path.lstat()
    if not stat.S_ISREG(entry.st_mode) or not 0 < entry.st_size <= limit:
        raise ValueError("Expected a bounded regular file.")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    if len(data) != entry.st_size:
        raise ValueError("Artwork changed.")
    return data


def manifest(book, folder):
    """For the trusted local renderer. A manifest never supplies a path."""
    return {"edition": fingerprint(book), "sha256": {
        name: sha256(_read(folder / name)).hexdigest() for _, name in artwork(book)}}


def _sample(data, size):
    # Integer 3:1 center sampling on the native 1080p image. Leave the audio strips out.
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        if image.size != size:
            raise ValueError("Unexpected artwork dimensions.")
        pixels = image.convert("RGB").resize((640, 360), Image.Resampling.NEAREST)
        return sha256(pixels.crop((0, 16, 640, 320)).tobytes()).digest()


class Review:
    """One instance per bridge. All methods after setup run under Server.lock."""

    def __init__(self, launch, root):
        book = year.edition()
        if (not launch or launch["sha256"] != book["agenda_sha256"] or not launch["binding"]
                or launch["binding"]["sha256"] != book["agenda_sha256"]
                or len(launch["binding"]["scenes"]) != 31
                or len(set(launch["binding"]["scenes"])) != 31):
            raise ValueError("Use the exact ReviewStream edition and 31 dedicated scenes.")
        self.binding = launch["binding"]
        self.scenes = self.binding["scenes"]
        self.cards = book["cards"]
        self.key = secrets.token_urlsafe(32)
        self.pending = None
        self.revision = 0
        self.last = None
        root = Path(root).resolve(strict=True)
        folder = root / "cards"
        if folder.is_symlink() or (root / "scenes").is_symlink():
            raise ValueError("Use local artwork folders.")
        catalog = json.loads(_read(root / "artwork.json", 65536))
        if catalog != manifest(book, folder):
            raise ValueError("Check the edition and artwork digests.")
        self.paths, self.known, self.hashes = {}, {}, {}
        for pair, name in artwork(book):
            cue = self.cards[pair[0]]["cue"]
            file = folder / name
            self.known[str(file)] = pair
            self.hashes[file] = catalog["sha256"][name]
            # Support original per-scene placeholders, only when byte-identical
            # to the first card of this cue. Return to that path on rewind.
            if not pair[1] and (not pair[0] or self.cards[pair[0]-1]["cue"] != cue):
                original = root / "scenes" / f"{cue:02}.png"
                if original.exists() and sha256(_read(original)).hexdigest() == self.hashes[file]:
                    self.known[str(original)] = pair
                    self.hashes[original] = self.hashes[file]
                    file = original
            self.paths[pair] = file

    def _pixels(self, file):
        data = _read(file)
        require(sha256(data).hexdigest() == self.hashes[file], "Artwork changed. Check the pack.")
        return _sample(data, (1920, 1080))

    def _context(self, desk):
        require(desk.mode == "test" and not desk.outputs and desk.binding == self.binding and not desk.lesson)
        s, _ = desk.context()
        require(not s["lock"] and s["studio"] and not s["reconnecting"] and not s["paused"]
                and all(s[k] is False for k in ("stream", "record", "camera"))
                and s["replay"] is not True and "GetOutputList" in desk.requests
                and s["program"] in self.scenes and s["preview"] in self.scenes,
                "Check the bound collection, Studio Mode and idle outputs in OBS.")
        return s

    def _source(self, desk, scene):
        cue = self.scenes.index(scene) + 1
        rows = desk.call("GetSceneItemList", sceneUuid=scene)["sceneItems"]
        items = [r for r in rows if r["sourceName"] == f"Review card {cue:02}"]
        require(len(items) == 1 and items[0]["sceneItemEnabled"] is True
                and items[0].get("inputKind") == "image_source", "Check the cue image in OBS.")
        item = items[0]
        identity = item["sourceUuid"]
        config = desk.call("GetInputSettings", inputUuid=identity)
        path = config["inputSettings"].get("file")
        pair = self.known.get(path)
        require(config["inputKind"] == "image_source" and pair and self.cards[pair[0]]["cue"] == cue,
                "Check the bound image path in OBS.")
        return identity, item_stamp(item), path

    def _frame(self, desk, scene, expected):
        data = desk.call("GetSourceScreenshot", sourceUuid=scene, imageFormat="png",
                         imageWidth=640, imageHeight=360)["imageData"]
        return _sample(b64decode(data.split(",", 1)[1], validate=True), (640, 360)) == expected

    def _readback(self, desk):
        s = self._context(desk)
        source = self._source(desk, s["program"])
        i, reveal = self.known[source[2]]
        stamp = fingerprint([s["guard"], desk.write_count, self.revision, source])
        return s, dict(stamp=stamp, i=i, reveal=reveal, cue=self.cards[i]["cue"],
                       preview=self.scenes.index(s["preview"])+1)

    def probe(self, desk, data):
        s, status = self._readback(desk)
        if self.last and status == self.last:
            path = self.paths[status["i"], status["reveal"]]
            require(self._frame(desk, s["program"], self._pixels(path)),
                    "Program scene artwork changed in OBS.")
        if not data:
            return status
        pair = data.get("i"), data.get("reveal")
        require(set(data) == {"i", "reveal", "previous"} and type(pair[0]) is int
                and type(pair[1]) is bool and pair in self.paths)
        require(data["previous"] == status["stamp"], "OBS or another presenter changed the show.")
        target = self.scenes[self.cards[pair[0]]["cue"]-1]
        source = self._source(desk, target)
        ticket = secrets.token_urlsafe(24)
        self.pending = (ticket, time.monotonic(), status["stamp"], pair, target, source)
        return dict(status, ticket=ticket)

    def present(self, desk, data):
        pending, self.pending = self.pending, None
        require(pending and data == {"ticket": pending[0]} and time.monotonic()-pending[1] < 5,
                "Step expired. Inspect OBS and reconnect.")
        _, _, stamp, pair, target, source = pending
        file = self.paths[pair]
        expected = self._pixels(file)
        s, status = self._readback(desk)
        require(status["stamp"] == stamp and self._source(desk, target) == source)
        original, generation = s["program"], (desk.link.epoch, desk.output_generation, s["scenes"])
        identity = source[0]
        desired = (*source[:2], str(file))

        def stable(program, preview, item):
            require(self._source(desk, target) == item)
            current = self._context(desk)
            require((current["program"], current["preview"]) == (program, preview)
                    and (desk.link.epoch, desk.output_generation, current["scenes"]) == generation)
            return current

        # Invalidate older browser observations even on a same-picture step.
        self.revision += 1
        self.last = None
        switching = target != original
        if switching:
            selected = desk.call("GetCurrentSceneTransition")
            kind = selected["transitionKind"]
            require(kind in ("cut_transition", "fade_transition"), "Select Cut or Fade in OBS.")
            duration = selected.get("transitionDuration") if kind == "fade_transition" else 0
            require(type(duration) is int and 0 <= duration <= 2000, "Use a transition of two seconds or less.")
            desk.check_override(target)
            require(desk.call("GetSourceActive", sourceUuid=identity)["videoActive"] is False)
        if source != desired:
            before = stable(original, s["preview"], source)
            require(before["guard"] == s["guard"])
            desk.call("SetInputSettings", inputUuid=identity, inputSettings={"file": str(file)}, overlay=True)
        if switching and s["preview"] != target:
            before = stable(original, s["preview"], desired)
            require(before["guard"] == s["guard"])
            desk.dispatch(dict(action="cue", scene=target, guard=before["guard"]))
        desk.wait_for(lambda: self._frame(desk, target, expected))
        if switching:
            # A presenter never changes the selected transition or its duration.
            # A regular desk take may temporarily substitute one by style.
            current = stable(original, target, desired)
            desk.check_override(target)
            require(desk.call("GetCurrentSceneTransition") == selected)
            require(self._source(desk, target) == desired)
            desk.checked(current)
            desk.call("TriggerStudioModeTransition")
            desk.wait_for(lambda: self._context(desk)["program"] == target, 2 + duration/1000)
            time.sleep(duration/1000 + .18)
            desk.wait_for(lambda: self._frame(desk, target, expected))
        final, status = self._readback(desk)
        require(final["program"] == target and (status["i"], status["reveal"]) == pair
                and (desk.link.epoch, desk.output_generation, final["scenes"]) == generation
                and self._source(desk, target) == desired)
        require(final["preview"] in ({original, target} if switching else {s["preview"]}))
        self.last = status
        return status
