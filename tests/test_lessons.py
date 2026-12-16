from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest.mock import patch
from fourcast import __main__ as cli
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fourcast.console import Console
from fourcast.identity import Refused
from fourcast.kits import example_path
from fourcast.launch import load_plan
from fourcast.lesson import load_lesson
from fourcast.rehearsal import Rehearsal, source_item


class MediaDesk(Rehearsal):
    def __init__(self, path):
        super().__init__()
        self.settings = {"local_file": str(path), "looping": False}
        self.layers["Gateway"] = [source_item("Gateway", 1, "Lesson", "ffmpeg_source")]
        self.commands = []
        self.phase = "PLAYING"

    def call(self, request, **args):
        if request == "GetInputSettings":
            return dict(inputSettings=self.settings)
        if request == "GetMediaInputStatus":
            return dict(mediaState="OBS_MEDIA_STATE_" + self.phase, mediaCursor=1234, mediaDuration=5000)
        if request == "TriggerMediaInputAction":
            self.commands.append(args)
            self.phase = "PAUSED" if args["mediaAction"].endswith("PAUSE") else "PLAYING"
            return {}
        return super().call(request, **args)


class Lessons(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name).resolve()
        self.launch = load_plan(example_path("synthobs"))
        blobs = {"lesson.mp4": b"0000ftyp", "poster.jpg": b"\xff\xd8\xff", "captions.vtt": b"WEBVTT\n",
                 "captions.srt": b"1", "transcript.txt": b"Wind"}
        for name, blob in blobs.items():
            (self.path / name).write_bytes(blob)
        self.data = dict(title="Wind", version=1, bundle="synthobs", segment=3, duration_ms=5000,
                         agenda_sha256=self.launch["sha256"], credits=["Weather"], rights="Fixture",
                         sha256={k: sha256(v).hexdigest() for k, v in blobs.items()},
                         chapters=[dict(start_ms=0, title="First")])
        self.binding = dict(profile="Rehearsal", collection="Practice show", sha256=self.launch["sha256"],
                            scenes=[s["role"] for s in self.launch["bundle"]["segments"]])
        self.desk = MediaDesk(self.path / "lesson.mp4")
        self.console = Console(self.desk, mode="test", binding=self.binding, lesson=self.pack())

    def pack(self, **overrides):
        (self.path / "lesson.json").write_text(json.dumps(dict(self.data, **overrides)))
        return load_lesson(self.path, self.launch)

    def test_preflight_needs_dedicated_scene_only_when_mapped(self):
        self.pack(segment=2)
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        mapping = Path(folder.name) / "scenes.json"
        mapping.write_text(json.dumps(self.binding))
        cmd = ["fourcast", "--example", "synthobs", "--check", "--lesson-pack", str(self.path)]
        with patch("sys.argv", cmd), redirect_stdout(StringIO()):
            cli.main()
        with patch("sys.argv", cmd + ["--bindings", str(mapping)]), redirect_stderr(StringIO()) as err:
            with self.assertRaises(SystemExit):
                cli.main()
            self.assertIn("dedicated OBS scene", err.getvalue())
            self.pack(segment=3)
            with redirect_stdout(StringIO()):
                cli.main()

    def test_rejects_malformed_packs(self):
        for bad in (dict(segment=0), dict(segment=True), dict(version=True), dict(duration_ms=180500),
                    dict(duration_ms=-1), dict(agenda_sha256="b"*64), dict(credits=[]), dict(rights=None),
                    dict(sha256={"../private": "a"*64}), dict(url="file:///"), dict(bundle="../a"),
                    dict(chapters=[dict(start_ms=1, title="Late")])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.pack(**bad)
        with self.assertRaises(ValueError):
            self.pack().content("../other")
        with self.assertRaises(ValueError):
            self.pack(segment=2).native_scene(self.binding)
        target = self.path / "poster.jpg"
        target.replace(self.path / "image")
        target.symlink_to(self.path / "image")
        with self.assertRaises(ValueError):
            self.pack()

    def test_guards_and_source_changes(self):
        def send(operation="PAUSE", **kwargs):
            state = self.console.state()
            args = dict(action="media", operation=operation, source=state["media"].get("source"), guard=state["guard"])
            self.console.dispatch({**args, **kwargs})
        with self.assertRaises(Refused):
            send()
        self.desk.program = "Gateway"
        send()
        self.assertEqual(self.desk.commands[0]["mediaAction"], "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_PAUSE")
        for invalid in [dict(source="other"), dict(guard="old"),dict(operation="NEXT"),dict(operation="PAUSE")]:
            with self.assertRaises(Refused):
                send(**invalid)
        self.desk.settings["looping"] = True
        with self.assertRaises(Refused):
            send()
        self.desk.settings["looping"] = False
        (self.path / "lesson.mp4").write_bytes(b"changed")
        self.assertFalse(self.console.state()["media"]["verified"])
        with self.assertRaises(ValueError):
            self.pack()
        self.assertEqual(len(self.desk.commands), 1)

    def test_reject_unverified_take_and_wrong_modes(self):
        self.desk.preview = "Gateway"
        self.desk.settings["local_file"] = "/other"
        state = self.console.state()
        with self.assertRaises(Refused):
            self.console.dispatch(dict(action="take", style="cut", guard=state["guard"]))
        self.assertEqual(self.desk.program, "Opening")
        for mode in ["monitor", "control", "rehearsal"]:
            console = Console(self.desk, mode=mode, binding=self.binding, lesson=self.console.lesson)
            state = console.state()
            self.assertNotIn("media",state)
            with self.assertRaises(Refused):
                console.dispatch(dict(action="media",guard=state["guard"],operation="RESTART"))

    def test_lost_confirmation_is_not_a_second_write(self):
        self.desk.program = "Gateway"
        original = self.desk.call
        def ignore(request, **args):
            if request == "TriggerMediaInputAction":
                self.desk.commands.append(args)
                return {}
            return original(request, **args)
        self.desk.call = ignore
        state = self.console.state()
        with self.assertRaises(Refused):
            self.console.dispatch(dict(action="media", operation="PAUSE", guard=state["guard"],
                                       source=state["media"]["source"]))
        self.assertEqual(len(self.desk.commands), 1)
        self.assertEqual(self.console.write_count, 1)

    def test_reject_already_playing_lesson_before_native_take(self):
        self.desk.preview = "Gateway"
        state = self.console.state()
        with self.assertRaises(Refused):
            self.console.dispatch(dict(action="take", style="cut", guard=state["guard"]))
        self.assertEqual(self.desk.program, "Opening")

    def test_only_authenticated_rehearsal_can_read_named_assets(self):
        from http.client import HTTPConnection
        from threading import Thread
        from fourcast.server import Server

        console = Console(Rehearsal(), mode="rehearsal", lesson=self.console.lesson)
        with Server(console) as server:
            t = Thread(target=server.serve_forever, args=(.01,), daemon=True)
            t.start()
            def fetch(name, code, *, method="POST", key=server.token):
                client = HTTPConnection(*server.server_address, timeout=3)
                try:
                    client.request(method, "/lesson", headers={"Content-Type":"application/json",
                        "Origin":server.origin, "X-Desk-Key":key}, body=json.dumps({"name":name}))
                    response = client.getresponse()
                    data = response.read()
                    self.assertEqual(response.status, code)
                    self.assertNotIn(str(self.path).encode(),data)
                    return data
                finally:
                    client.close()
            try:
                fetch("lesson.mp4",404,method="GET")
                fetch("lesson.mp4",403,key="")
                for value in (None, [], "../lesson.mp4", "lesson.json", "transcript.txt", "captions.srt"):
                    fetch(value,404)
                self.assertEqual(fetch("lesson.mp4",200),b"0000ftyp")
                (self.path/"lesson.mp4").write_bytes(b"replaced")
                fetch("lesson.mp4",409)
                server.console=self.console
                fetch("poster.jpg",404)
            finally:
                server.shutdown()
                t.join()

    def test_monitor_export_preserves_exact_original_agenda(self):
        from fourcast.lesson_bindings import pair
        agenda = example_path("synthobs")
        copy = json.loads(agenda.read_bytes())
        with TemporaryDirectory() as work:
            exported = Path(work) / "export.json"
            mapping = Path(work) / "map.json"
            def save():
                exported.write_text(json.dumps(copy))
                mapping.write_text(json.dumps({**self.binding, "sha256":sha256(exported.read_bytes()).hexdigest()}))
            for i, s in enumerate(copy["segments"]):
                s["role"] = f"Shot {i+1}"
            save()
            self.assertEqual(pair(agenda,self.path,exported,mapping), self.binding)
            copy["segments"].reverse()
            save()
            with self.assertRaises(ValueError):
                pair(agenda,self.path,exported,mapping)
