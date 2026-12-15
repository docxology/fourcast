"""Test the real-control policy using only the in-memory adapter."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fourcast.console import Console, Refused
from fourcast.launch import load_plan
from fourcast.rehearsal import Rehearsal


class TestOffline(unittest.TestCase):
    def setUp(self):
        self.link = Rehearsal()
        self.desk = Console(self.link, mode="test", outputs=True)

    def test_test_mode_can_cue_but_never_start_an_output(self):
        initial = self.desk.state()
        self.assertFalse(initial["outputs"])
        self.desk.dispatch(dict(action="cue", scene="Slides", guard=initial["guard"]))
        self.assertEqual(self.link.preview, "Slides")
        with self.assertRaises(Refused):
            self.desk.dispatch(
                dict(
                    action="output",
                    output="stream",
                    operation="start",
                    confirm="start stream",
                    guard=self.desk.state()["guard"],
                )
            )
        self.assertIsNone(self.link.starts["stream"])

    def test_active_output_locks_commands_but_snapshots_work(self):
        for key in self.link.starts:
            with self.subTest(output=key):
                self.link.starts[key] = 1
                state = self.desk.state()
                self.assertTrue(state["lock"])
                with self.assertRaises(Refused):
                    self.desk.dispatch(
                        dict(action="cue", scene="Slides", guard=state["guard"])
                    )
                self.assertTrue(
                    self.desk.snapshot(dict(which="program", guard=state["guard"]))[
                        "data"
                    ]
                )
                self.link.starts[key] = None
                self.assertFalse(self.desk.state()["lock"])
        self.assertEqual(self.link.preview, "Holding")

    def test_external_record_start_during_transition_selection_stops_writes(self):
        calls = []
        original = self.link.call

        def start_record(method, **args):
            if method.startswith(("Set", "Trigger")):
                calls.append(method)
            result = original(method, **args)
            if method == "SetCurrentSceneTransition":
                self.link.starts["record"] = 1
            return result

        with patch.object(self.link, "call", start_record):
            desk = Console(self.link, mode="test")
            with self.assertRaises(Refused):
                desk.dispatch(
                    dict(action="take", style="cut", guard=desk.state()["guard"])
                )
        self.assertEqual(calls, ["SetCurrentSceneTransition"])
        self.assertEqual(self.link.program, "Opening")

    def test_guard_rejects_a_renamed_scene(self):
        initial = self.desk.state()
        original = self.desk.call

        def renamed(method, **args):
            result = original(method, **args)
            if method == "GetSceneList":
                result["scenes"][0]["sceneName"] = "New name"
            return result

        with patch.object(self.desk, "call", renamed), self.assertRaises(Refused):
            self.desk.dispatch(dict(action="take", style="cut", guard=initial["guard"]))

    def test_binding_orders_scenes_and_refuses_missing_or_wrong_context(self):
        binding = dict(
            profile="Rehearsal",
            collection="Practice show",
            scenes=["Slides", "Opening", "Slides"],
        )
        desk = Console(self.link, mode="test", binding=binding)
        initial = desk.state()
        self.assertFalse(initial["lock"])
        self.assertEqual(initial["scenes"][0]["id"], "Slides")
        self.assertEqual(initial["scenes"][1]["id"], "Opening")
        with self.assertRaises(Refused):
            desk.snapshot(
                dict(which="thumbnail", scene="Holding", guard=initial["guard"])
            )
        for change in [
            dict(profile="Other"),
            dict(collection="Other"),
            dict(scenes=["Missing"]),
        ]:
            with patch.dict(binding, change):
                state = desk.state()
                self.assertTrue(state["lock"])
                with self.assertRaises(Refused):
                    desk.dispatch(
                        dict(action="cue", scene="Slides", guard=state["guard"])
                    )

    def test_active_mic_remains_addressable_when_meter_feed_stalls(self):
        original = self.desk.call

        def device(method, **args):
            if method == "GetInputList":
                return {
                    "inputs": [
                        dict(
                            inputName="Mic",
                            inputUuid="mic",
                            inputKind="coreaudio_input_capture",
                        )
                    ]
                }
            if method == "GetSourceActive":
                return {"videoActive": True}
            return original(method, **args)

        with (
            patch.object(self.desk, "call", device),
            patch.object(self.link, "meters", return_value={}),
        ):
            self.assertEqual(self.desk.active_audio(), {"Mic": "mic"})

    def test_reject_invalid_labels_and_durations_before_contacting_obs(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "show.json"
            for change in [
                dict(label=""),
                dict(label="new\nline"),
                dict(minutes=True),
                dict(minutes=0),
                dict(minutes=1441),
                dict(minutes=1e100),
                dict(role="🎵" * 21),
            ]:
                row = {"role": "intro", "label": "Start", "minutes": 5, **change}
                path.write_text(
                    json.dumps(dict(version=1, title="Draft", segments=[row]))
                )
                with self.assertRaises(ValueError):
                    load_plan(path)

    def test_bundle_and_binding_are_paired_by_exact_bytes(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "show.json"
            local = Path(temp) / "binding.json"
            path.write_text(
                json.dumps(
                    dict(
                        version=1,
                        title="Sample",
                        segments=[dict(label="Welcome", role="Intro", minutes=2)],
                    )
                )
            )
            binding = dict(
                profile="Rehearsal",
                collection="Practice show",
                sha256=sha256(path.read_bytes()).hexdigest(),
                scenes=["Opening"],
            )
            local.write_text(json.dumps(binding))
            self.assertEqual(load_plan(path, local)["binding"], binding)
            with self.assertRaises(ValueError):
                load_plan(None, local)
            for fields in [dict(scenes=[]), dict(scenes=[None]), dict(extra="unused")]:
                local.write_text(json.dumps({**binding, **fields}))
                with self.assertRaises(ValueError):
                    load_plan(path, local)
            local.write_text(json.dumps(binding))
            path.write_text(path.read_text() + " ")
            with self.assertRaises(ValueError):
                load_plan(path, local)
            path.write_text(" " * 131073)
            with self.assertRaises(ValueError):
                load_plan(path)
