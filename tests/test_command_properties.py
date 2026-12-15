"""Seeded model checks against an in-memory show. No sockets or real clock delays."""

import json
from random import Random
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from fourcast.console import Console, Refused
from fourcast.crop import crop_for_rect
from fourcast.link import channel_peaks
from fourcast.rehearsal import Rehearsal


SEED = 0x4CA57
OUTPUT_KEYS = ("record", "camera", "stream", "replay")


class ObservedShow(Rehearsal):
    """Record mutations and allow independent operator edits between reads."""

    def __init__(self):
        super().__init__()
        self.writes = []
        self.hook = None

    def call(self, method, **values):
        if method.startswith(
            ("Set", "Trigger", "Start", "Stop", "Pause", "Resume", "Save")
        ):
            self.writes.append(method)
        result = super().call(method, **values)
        if self.hook:
            self.hook(method, result)
        return result


class CommandProperties(unittest.TestCase):
    def test_crop_edges_round_trip_or_refuse(self):
        rng = Random(SEED)
        for case in range(2048):
            w, h = rng.randint(1, 8192), rng.randint(1, 8192)
            left, top = rng.randrange(w), rng.randrange(h)
            right, bottom = rng.randint(left + 1, w), rng.randint(top + 1, h)
            rect = [left, top, right, bottom]
            with self.subTest(case=case):
                if case % 2 == 0:
                    crop = crop_for_rect(w, h, rect)
                    self.assertEqual(
                        [
                            crop["cropLeft"],
                            crop["cropTop"],
                            w - crop["cropRight"],
                            h - crop["cropBottom"],
                        ],
                        rect,
                    )
                    self.assertGreaterEqual(min(crop.values()), 0)
                else:
                    bad = rng.choice(
                        [
                            True,
                            False,
                            None,
                            0.0,
                            float("inf"),
                            float("nan"),
                            -1,
                            "1",
                            [],
                            {},
                        ]
                    )
                    index = rng.randrange(6)
                    args = [w, h, *rect]
                    args[index] = bad
                    with self.assertRaises(ValueError):
                        crop_for_rect(*args[:2], args[2:])
        for rect in (
            None,
            [],
            [0, 0, 1],
            [0, 0, 1, 1, 1],
            [0, 0, 0, 1],
            [1, 0, 0, 1],
            [0, 0, 1, 2],
            [0, 0, 2, 1],
            b"\0\0\1\1",
        ):
            with self.assertRaises(ValueError):
                crop_for_rect(1, 1, rect)

    def test_stateful_outputs_against_independent_model(self):
        # The model accumulates elapsed recording time directly, independent of
        # the adapter's pause timestamp and shifted start time.
        rng = Random(SEED + 1)
        for mode, permission in (
            ("monitor", True),
            ("test", True),
            ("control", False),
            ("control", True),
            ("rehearsal", False),
        ):
            show = ObservedShow()
            desk = Console(show, mode=mode, outputs=permission)
            active = set()
            paused = False
            now = elapsed = 0
            with patch(
                "fourcast.rehearsal.time", SimpleNamespace(monotonic=lambda: now / 8)
            ):
                for case in range(256):
                    delta = rng.randrange(20) if case else 0
                    now += delta
                    if "record" in active and not paused:
                        elapsed += delta
                    key = rng.choice(OUTPUT_KEYS) if case else "record"
                    op = (
                        rng.choice(("start", "stop", "save", "resume", "pause"))
                        if case
                        else "start"
                    )
                    confirmed = not case or rng.random() > 0.17
                    enabled = mode == "rehearsal" or (mode == "control" and permission)
                    valid = (op == "start" and key not in active) or (
                        key in active
                        and (
                            op == "stop"
                            or (op == "save" and key == "replay")
                            or (
                                key == "record"
                                and op == ("resume" if paused else "pause")
                            )
                        )
                    )
                    state, _ = desk.context()
                    request = dict(
                        action="output",
                        output=key,
                        operation=op,
                        guard=state["guard"],
                        confirm=f"{op} {key}" if confirmed else "cancel",
                    )
                    count = len(show.writes)
                    with self.subTest(mode=mode, permission=permission, case=case):
                        if enabled and valid and confirmed:
                            desk.dispatch(request)
                            self.assertEqual(len(show.writes), count + 1)
                            if op == "start":
                                active.add(key)
                            elif op == "stop":
                                active.remove(key)
                                if key == "record":
                                    paused = False
                                    elapsed = 0
                            elif op in ("pause", "resume"):
                                paused = op == "pause"
                        else:
                            with self.assertRaises(Refused):
                                desk.dispatch(request)
                            self.assertEqual(len(show.writes), count)
                        result, _ = desk.context()
                        self.assertEqual({k for k in OUTPUT_KEYS if result[k]}, active)
                        self.assertEqual(result["paused"], paused)
                        self.assertEqual(result["timers"]["record"], elapsed * 125)

    def test_fade_boundaries_and_transition_restoration(self):
        rng = Random(SEED + 2)
        show = ObservedShow()
        desk = Console(show, mode="rehearsal")
        with patch("fourcast.console.time.sleep", lambda _: None):
            for case in range(256):
                show.transition = rng.choice(("Fade", "Cut", "Wipe"))
                show.duration = rng.randint(50, 2000)
                requested = rng.choice(
                    (49, 50, 2000, 2001, rng.randint(51, 1999), True, 300.0, None)
                )
                before = (show.program, show.preview)
                settings = (show.transition, show.duration)
                command = dict(
                    action="take",
                    style="fade",
                    duration=requested,
                    guard=desk.context()[0]["guard"],
                )
                show.writes.clear()
                with self.subTest(case=case):
                    if type(requested) is int and 50 <= requested <= 2000:
                        desk.dispatch(command)
                        self.assertEqual((show.program, show.preview), before[::-1])
                        self.assertEqual(
                            show.writes.count("TriggerStudioModeTransition"), 1
                        )
                    else:
                        with self.assertRaises(Refused):
                            desk.dispatch(command)
                        self.assertEqual((show.program, show.preview), before)
                        self.assertFalse(show.writes)
                    self.assertEqual((show.transition, show.duration), settings)

    def test_malformed_meter_samples_leave_valid_channels_intact(self):
        rng = Random(SEED + 3)
        good = dict(inputName="Local", inputLevelsMul=[[0, 0.5, 1]])
        for case in range(512):
            sample = [0, 0.5, 1]
            sample[rng.choice((1, 2))] = rng.choice(
                [True, -1, None, "loud", {}, [], float("nan"), float("inf")]
            )
            bad = rng.choice([{}, None, [], 1, [sample], [[]], [[0]], [[0, 1]], [None]])
            event = {
                "inputs": [None, dict(inputName="Remote", inputLevelsMul=bad), good]
            }
            with self.subTest(case=case):
                values = channel_peaks(event)
                self.assertEqual(values, {"Local": {"input": 0, "levels": [-6.02]}})
                json.dumps(values, allow_nan=False)

    def test_invalid_operation_arguments_do_not_dispatch(self):
        show = ObservedShow()
        desk = Console(show, mode="rehearsal")
        show.faders["Microphone"] = 0
        guard = desk.context()[0]["guard"]
        for key in ([], {}, True, None, 1, "unknown"):
            with self.assertRaises(Refused):
                desk.dispatch(
                    dict(
                        action="output",
                        output=key,
                        operation="start",
                        confirm=f"start {key}",
                        guard=guard,
                    )
                )
        for arg, values in (
            ("previous", (False, None, "0")),
            ("db", (True, "6", float("nan"), float("inf"), -61, 7)),
        ):
            for value in values:
                request = dict(
                    action="volume",
                    name="Microphone",
                    input="Microphone",
                    previous=0,
                    db=-30,
                    guard=guard,
                )
                request[arg] = value
                with self.assertRaises(Refused):
                    desk.dispatch(request)
        self.assertFalse(show.writes)

    def test_every_action_refuses_a_stale_review_before_any_write(self):
        for change in ("connection", "scene", "output", "item"):
            show = ObservedShow()
            desk = Console(show, mode="control", outputs=True)
            state, _ = desk.context()
            item = state["items"][0]
            source = dict(item=item["id"], stamp=item["stamp"])
            channel = dict(input="Microphone", name="Microphone")
            actions = [
                dict(action="take", style="cut"),
                dict(action="cue", scene="Slides"),
                dict(action="visibility", visible=False, **source),
                dict(action="crop", rect=[0, 0, 100, 200], **source),
                dict(action="mute", mute=True, **channel),
                dict(action="volume", previous=-6, db=-12, **channel),
                dict(
                    action="output",
                    output="record",
                    operation="start",
                    confirm="start record",
                ),
                dict(action="studio", enabled=False),
            ]
            if change == "connection":
                show.epoch = "reconnected"
            elif change == "scene":
                show.preview = "Discussion"
            elif change == "output":
                show.starts["stream"] = 1
            else:
                show.layers[show.preview][0]["sceneItemEnabled"] = False
            for command in actions:
                with self.subTest(change=change, action=command["action"]):
                    with self.assertRaises(Refused):
                        desk.dispatch(dict(command, guard=state["guard"]))
                    self.assertFalse(show.writes)

    def test_test_mode_refuses_output_that_started_during_crop(self):
        show = ObservedShow()
        desk = Console(show, mode="test")
        state = desk.state()
        item = state["items"][0]

        reads = 0
        def start_during_planning(method, result):
            nonlocal reads
            if method == "GetSceneList":
                reads += 1
            if reads == 2:
                show.starts["record"] = 1

        show.hook = start_during_planning
        with self.assertRaisesRegex(Refused, "locked"):
            desk.dispatch(
                dict(
                    action="crop",
                    item=item["id"],
                    stamp=item["stamp"],
                    guard=state["guard"],
                    rect=[0, 0, 320, 180],
                )
            )
        self.assertFalse(show.writes)

    def test_failed_duration_restore_is_reported_even_after_a_successful_take(self):
        show = ObservedShow()
        desk = Console(show, mode="rehearsal")

        def ignore_restore(method, result):
            if (
                method == "SetCurrentSceneTransitionDuration"
                and show.program == "Holding"
            ):
                show.duration = 550

        show.hook = ignore_restore
        with (
            patch("fourcast.console.time.sleep", lambda _: None),
            self.assertRaisesRegex(Refused, "duration"),
        ):
            desk.dispatch(
                dict(
                    action="take",
                    style="fade",
                    duration=550,
                    guard=desk.context()[0]["guard"],
                )
            )
        self.assertEqual(show.program, "Holding")
        self.assertEqual(show.writes.count("TriggerStudioModeTransition"), 1)

    def test_late_operator_edit_is_neither_taken_nor_overwritten(self):
        for change in ("name", "duration", "override"):
            show = ObservedShow()
            desk = Console(show, mode="rehearsal")
            desk.context()
            desk.requests.add("GetSceneSceneTransitionOverride")
            changed = False

            def edit_during_guard(method, **args):
                nonlocal changed
                if method == "GetSceneSceneTransitionOverride":
                    return {
                        "transitionName": "Wipe"
                        if changed and change == "override"
                        else ""
                    }
                if (
                    method == "GetSceneList"
                    and "SetCurrentSceneTransitionDuration" in show.writes
                ):
                    changed = True
                    if change == "duration":
                        show.duration = 950
                    if change == "name":
                        show.transition = "Wipe"
                return show.call(method, **args)

            with (
                patch.object(desk, "call", edit_during_guard),
                self.subTest(change=change),
            ):
                with self.assertRaises(Refused):
                    desk.dispatch(
                        dict(
                            action="take",
                            style="fade",
                            duration=450,
                            guard=desk.context()[0]["guard"],
                        )
                    )
                self.assertTrue(changed)
                self.assertEqual(show.program, "Opening")
                self.assertNotIn("TriggerStudioModeTransition", show.writes)
                if change == "override":
                    self.assertEqual(show.duration, 300)
                else:
                    self.assertEqual(show.writes, ["SetCurrentSceneTransitionDuration"])
                    self.assertEqual(
                        (show.transition, show.duration),
                        ("Wipe", 450) if change == "name" else ("Fade", 950),
                    )

    def test_studio_blocks_reconnecting_and_additional_outputs(self):
        for scenario in ("reconnect", "extra"):
            show = ObservedShow()
            desk = Console(show, mode="control", outputs=True)
            desk.context()
            desk.requests.add("GetOutputList")

            def status(method, **args):
                if method == "GetOutputList":
                    return {"outputs": [{"outputActive": scenario == "extra"}]}
                data = show.call(method, **args)
                if method == "GetStreamStatus":
                    data["outputReconnecting"] = scenario == "reconnect"
                return data

            with patch.object(desk, "call", status), self.subTest(scenario=scenario):
                guard = desk.context()[0]["guard"]
                with self.assertRaises(Refused):
                    desk.dispatch(dict(action="studio", enabled=False, guard=guard))
                if scenario == "reconnect":
                    with self.assertRaises(Refused):
                        desk.dispatch(
                            dict(
                                action="output",
                                output="stream",
                                operation="start",
                                confirm="start stream",
                                guard=guard,
                            )
                        )
                self.assertFalse(show.writes)

    def test_cleanup_checks_collection_again_after_duration_restore(self):
        show = ObservedShow()
        show.transition = "Cut"
        desk = Console(show, mode="control")
        state = desk.state()

        def switch(method, result):
            if (
                method == "GetSceneCollectionList"
                and show.writes.count("SetCurrentSceneTransitionDuration") == 2
            ):
                result["currentSceneCollectionName"] = "Different show"

        show.hook = switch
        with (
            patch("fourcast.console.time.sleep"),
            self.assertRaisesRegex(Refused, "restore"),
        ):
            desk.dispatch(
                dict(action="take", style="fade", duration=800, guard=state["guard"])
            )
        self.assertEqual(show.program, "Holding")
        self.assertEqual(show.transition, "Fade")
        self.assertEqual(show.duration, 300)
        self.assertEqual(show.writes.count("SetCurrentSceneTransition"), 1)

    def test_keep_edited_duration_even_when_name_is_unchanged(self):
        show = ObservedShow()
        desk = Console(show, mode="control")
        state = desk.state()
        reads = 0

        def retime(method, result):
            nonlocal reads
            if method == "GetCurrentSceneTransition":
                reads += 1
                if reads == 2:
                    show.duration = 650

        show.hook = retime
        with self.assertRaisesRegex(Refused, "duration"):
            desk.dispatch(
                dict(action="take", style="fade", duration=800, guard=state["guard"])
            )
        self.assertEqual(show.duration, 650)
        self.assertFalse(show.writes)

    def test_unknown_geometry_is_readable_but_not_croppable(self):
        for dimension in (None, "640", True, 640.5, 0, -1):
            show = ObservedShow()
            desk = Console(show, mode="test")
            show.layers[show.preview][-1]["sceneItemTransform"]["sourceWidth"] = (
                dimension
            )
            state = desk.state()
            item = state["items"][0]
            self.assertEqual(item["size"], [0, 0])
            with self.assertRaisesRegex(Refused, "size unavailable"):
                desk.dispatch(
                    dict(
                        action="crop",
                        guard=state["guard"],
                        item=item["id"],
                        stamp=item["stamp"],
                        rect=[0, 0, 20, 20],
                    )
                )
            self.assertFalse(show.writes)
