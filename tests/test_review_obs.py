"""Offline presenter transaction tests. No connection to a running OBS instance."""
from base64 import b64encode
from http.client import HTTPConnection
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

from PIL import Image

from fourcast import year
from fourcast.console import Console, Refused
from fourcast.rehearsal import Rehearsal, source_item
from fourcast.review_obs import Review, artwork, manifest
from fourcast.server import Server


def png(size, color):
    data = BytesIO()
    Image.new("RGB", size, color).save(data, "PNG")
    return data.getvalue()


class Images(Rehearsal):
    def __init__(self, review):
        super().__init__()
        self.calls = []
        self.program, self.preview = review.scenes[:2]
        self.layers, self.paths = {}, {}
        self.covered = self.start_after_cue = False
        for n, name in enumerate(review.scenes, 1):
            self.layers[name] = [source_item(name, 1, f"Review card {n:02}", "image_source")]
            idx = next(i for i, card in enumerate(review.cards) if card["cue"] == n)
            self.paths[name + "-1"] = str(review.paths[idx, False])

    def call(self, request, **params):
        if not request.startswith("Get"):
            self.calls.append(request)
        source = params.get("inputUuid")
        if request == "GetOutputList":
            return {"outputs": []}
        if request == "GetInputSettings":
            return dict(inputKind="image_source", inputSettings={"file": self.paths[source]})
        if request == "SetInputSettings":
            self.paths[source] = params["inputSettings"]["file"]
            return {}
        if request == "GetSourceScreenshot":
            name = self.paths[params["sourceUuid"] + "-1"]
            with Image.open(name) as image:
                color = "red" if self.covered else image.getpixel((0, 0))
            return {"imageData": "data:image/png;base64," + b64encode(png((640, 360), color)).decode()}
        result = super().call(request, **params)
        if request == "GetVersion":
            result["availableRequests"].append("GetOutputList")
        if request == "GetCurrentSceneTransition":
            result["transitionKind"] = "fade_transition"
        if request == "SetCurrentPreviewScene" and self.start_after_cue:
            self.starts["record"] = 1
        return result


class ReviewChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        folder = cls.root / "cards"
        folder.mkdir()
        book = year.edition()
        # Three distinct frames suffice to catch stale same-scene artwork.
        palette = [png((1920, 1080), color) for color in ("black", "white", "blue")]
        for (i, reveal), name in artwork(book):
            (folder / name).write_bytes(palette[(i + reveal) % 3])
        (cls.root / "artwork.json").write_text(json.dumps(manifest(book, folder)))
        cls.binding = dict(scenes=[str(n) for n in range(31)], sha256=book["agenda_sha256"],
                           profile="Rehearsal", collection="Practice show")
        cls.plan = dict(sha256=book["agenda_sha256"], binding=cls.binding)

    def setUp(self):
        self.panel = Review(self.plan, self.root)
        self.link = Images(self.panel)
        self.desk = Console(self.link, mode="test", binding=self.binding)

    def ticket(self, i, reveal=False):
        stamp = self.panel.probe(self.desk, {})["stamp"]
        return {"ticket": self.panel.probe(self.desk, dict(i=i, reveal=reveal, previous=stamp))["ticket"]}

    def test_edition_and_bindings(self):
        for plan in (None, dict(self.plan, sha256="other"),
                     dict(self.plan, binding=dict(self.binding, scenes=["a"]*31))):
            with self.assertRaises(ValueError):
                Review(plan, self.root)
        self.assertEqual(len(self.panel.paths), 163)
        for i, reveal in ((False, False), (-1, False), (154, False), (3, True), (17, 1)):
            with self.assertRaises(Refused):
                self.ticket(i, reveal)
        self.assertFalse(self.link.calls)

    @patch("fourcast.review_obs.time.sleep")
    def test_same_scene_and_cross_scene(self, _):
        result = self.panel.present(self.desk, self.ticket(2))
        self.assertEqual(result["cue"], 3)
        self.assertEqual(self.link.calls, ["SetCurrentPreviewScene", "TriggerStudioModeTransition"])
        stamp = result["stamp"]
        self.panel.present(self.desk, self.ticket(3))
        self.assertEqual(self.link.calls[2:], ["SetInputSettings"])
        with self.assertRaises(Refused):
            self.panel.probe(self.desk, dict(i=4, reveal=False, previous=stamp))
        self.assertTrue(self.panel.present(self.desk, self.ticket(17, True))["reveal"])
        self.assertFalse(self.panel.present(self.desk, self.ticket(17))["reveal"])
        self.assertEqual(self.link.calls.count("TriggerStudioModeTransition"), 2)
        self.assertTrue(all(not method.startswith("Start") for method in self.link.calls))

    def test_no_replay_or_outdated_bus(self):
        old = self.ticket(2)
        current = self.ticket(3)
        for ticket in (old, current):
            with self.assertRaises(Refused):
                self.panel.present(self.desk, ticket)
        current = self.ticket(3)
        self.link.preview = "6"
        with self.assertRaises(Refused):
            self.panel.present(self.desk, current)
        ticket = self.ticket(3)
        with patch("fourcast.review_obs.time.monotonic", return_value=10**14), self.assertRaises(Refused):
            self.panel.present(self.desk, ticket)
        self.assertFalse(self.link.calls)

    def test_output_locks_and_wrong_mode(self):
        for mode in ("monitor", "control", "rehearsal"):
            self.desk.mode = mode
            with self.assertRaises(Refused):
                self.ticket(1)
        self.desk.mode = "test"
        for key in self.link.starts:
            ticket = self.ticket(1)
            self.link.starts[key] = 1
            with self.assertRaises(Refused):
                self.panel.present(self.desk, ticket)
            self.link.starts[key] = None
        self.assertFalse(self.link.calls)
        self.link.start_after_cue = True
        with self.assertRaises(Refused):
            self.panel.present(self.desk, self.ticket(2))
        self.assertEqual(self.link.calls, ["SetCurrentPreviewScene"])

    def test_wrong_file_hidden_source_and_changed_pixels(self):
        self.panel.present(self.desk, self.ticket(0))
        self.link.covered = True
        with self.assertRaises(Refused):
            self.panel.probe(self.desk, {})
        self.link.covered = False
        ticket = self.ticket(2)
        self.link.paths["2-1"] = self.link.paths["0-1"]
        with self.assertRaises(Refused):
            self.panel.present(self.desk, ticket)
        self.link.layers["1"][0]["sceneItemEnabled"] = False
        with self.assertRaises(Refused):
            self.ticket(1)
        self.assertFalse(self.link.calls)

    def test_http_scope_and_uncertainty(self):
        with Server(self.desk, launch=self.plan, review=self.panel) as server:
            thread = Thread(target=server.serve_forever, args=(.01,), daemon=True)
            thread.start()
            def post(path, body, status, key=None, origin=None):
                http = HTTPConnection(*server.server_address, timeout=5)
                try:
                    http.request("POST", path, json.dumps(body), headers={
                        "Content-Type": "application/json", "Origin": origin or server.origin,
                        "X-Review-Key": key or self.panel.key})
                    response = http.getresponse()
                    data = response.read()
                    self.assertEqual(response.status, status)
                    self.assertNotIn(str(self.root).encode(), data)
                    return json.loads(data)
                finally:
                    http.close()
            try:
                post("/action", {"action":"take"}, 403)
                post("/review-probe", {}, 403, key=server.token)
                post("/review-probe", {}, 403, origin="null")
                stamp = post("/review-probe", {}, 200)["stamp"]
                request = dict(i=2, reveal=False, previous=stamp)
                ticket = post("/review-probe", request, 200)["ticket"]
                self.link.start_after_cue = True
                post("/review-step", {"ticket":ticket}, 503)
                post("/review-step", {"ticket":ticket}, 409)
                self.assertEqual(self.link.calls, ["SetCurrentPreviewScene"])
            finally:
                server.shutdown()
                thread.join(2)
