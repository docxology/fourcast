"""FourCast tests use an isolated show and a temporary loopback listener."""
from contextlib import closing, redirect_stdout
from copy import deepcopy
from http.client import HTTPConnection
from io import StringIO
import json
from threading import Thread
import unittest
from unittest.mock import patch

from fourcast import __main__ as launcher
from fourcast.console import Console, Health, Refused
from fourcast.link import Link, channel_peaks
from fourcast.rehearsal import Rehearsal
from fourcast.server import Server


class DeskChecks(unittest.TestCase):
    def setUp(self):
        self.show = Rehearsal()
        self.desk = Console(self.show, mode="rehearsal")
        self.initial = self.desk.state()
        self.target = next(s["id"] for s in self.initial["scenes"]
                           if s["id"] not in (self.initial["program"], self.initial["preview"]))

    def command(self, action, **args):
        return {"action": action, "guard": self.desk.state()["guard"], **args}

    def output(self, operation, key):
        self.desk.dispatch(self.command("output", output=key, operation=operation, confirm=f"{operation} {key}"))

    def test_default_launch_uses_no_obs_connection(self):
        with (patch("sys.argv", ["fourcast"]), patch.object(launcher, "Link") as real_link,
              patch.object(launcher, "Server") as serve, patch.object(launcher.webbrowser, "open"),
              redirect_stdout(StringIO())):
            launcher.main()
        real_link.assert_not_called()
        console = serve.call_args.args[0]
        self.assertEqual(console.mode, "rehearsal")
        self.assertIsInstance(console.link, Rehearsal)

    def test_monitor_denies_mutations_even_with_outputs_flag(self):
        self.desk = Console(self.show, mode="monitor", outputs=True)
        self.assertFalse(self.desk.state()["outputs"])
        for command in (self.command("cue", scene=self.target), self.command("take", style="cut"),
                        self.command("output", operation="start", output="stream", confirm="start stream")):
            with self.assertRaises(Refused):
                self.desk.dispatch(command)
        self.assertFalse(self.desk.state()["stream"])
        self.assertEqual(self.show.program, self.initial["program"])
        self.assertEqual(self.show.preview, self.initial["preview"])

    def test_cue_changes_preview_only_and_invalidates_old_commands_and_frames(self):
        command = self.command("take", style="cut")
        self.desk.dispatch(self.command("cue", scene=self.target))
        self.assertEqual(self.show.program, self.initial["program"])
        self.assertEqual(self.show.preview, self.target)
        with self.assertRaises(Refused):
            self.desk.dispatch(command)
        with self.assertRaises(Refused):
            self.desk.snapshot({"which": "preview", "guard": command["guard"]})
        frame = self.desk.snapshot({"which": "preview", "guard": self.desk.state()["guard"]})
        self.assertTrue(frame["data"].startswith("data:image/jpeg;base64,"))

    def test_reconnection_makes_identical_scene_queue_stale(self):
        command = self.command("take", style="cut")
        self.show.epoch = "different-connection"
        with self.assertRaises(Refused):
            self.desk.dispatch(command)
        self.assertEqual(self.show.program, self.initial["program"])

    def test_studio_off_blocks_cue_take_and_source_edits(self):
        self.desk.dispatch(self.command("studio", enabled=False))
        state = self.desk.state()
        self.assertFalse(state["edit"])
        self.assertFalse(state["items"])
        for command in (self.command("cue", scene=self.target), self.command("take", style="cut"),
                        self.command("visibility", item=1, visible=False)):
            with self.assertRaises(Refused):
                self.desk.dispatch(command)
        self.assertEqual(self.show.program, self.initial["program"])

    def test_cut_and_fade_restore_operator_transition_and_duration(self):
        self.show.transition, self.show.duration = "Wipe", 640
        for style in ("cut", "fade"):
            target = self.show.preview
            self.desk.dispatch(self.command("take", style=style, duration=100))
            self.assertEqual(self.show.program, target)
            self.assertEqual((self.show.transition, self.show.duration), ("Wipe", 640))

    def test_take_rechecks_queue_before_trigger_and_restores_duration(self):
        command = self.command("take", style="fade", duration=200)
        original = (self.show.transition, self.show.duration)

        def operator_cues_during_setup(method, **data):
            response = self.show.call(method, **data)
            if method == "SetCurrentSceneTransitionDuration":
                self.show.preview = self.target
            return response

        with patch.object(self.desk, "call", operator_cues_during_setup), self.assertRaises(Refused):
            self.desk.dispatch(command)
        self.assertEqual(self.show.program, self.initial["program"])
        self.assertEqual((self.show.transition, self.show.duration), original)

    def test_take_rejects_unreviewed_preview_item_change(self):
        command = self.command("take", style="cut")
        self.show.layers[self.show.preview][0]["sceneItemEnabled"] = False
        with self.assertRaises(Refused):
            self.desk.dispatch(command)
        self.assertEqual(self.show.program, self.initial["program"])

    def test_take_refuses_a_scene_transition_override(self):
        self.show.epoch = "connection-with-overrides"

        def overridden(method, **data):
            if method == "GetSceneSceneTransitionOverride":
                return {"transitionName": "Wipe"}
            response = self.show.call(method, **data)
            if method == "GetVersion":
                response["availableRequests"].append("GetSceneSceneTransitionOverride")
            return response

        with patch.object(self.desk, "call", overridden):
            command = self.command("take", style="cut")
            with self.assertRaises(Refused):
                self.desk.dispatch(command)
        self.assertEqual(self.show.program, self.initial["program"])

    def test_crop_and_visibility_address_the_same_preview_item_only(self):
        item = self.initial["items"][0]
        program = deepcopy(self.show.layers[self.show.program])
        width, height = item["size"]
        rect = [10, 20, width - 25, height - 40]
        self.desk.dispatch(self.command("crop", item=item["id"], stamp=item["stamp"], rect=rect))
        cropped = self.desk.state()["items"][0]
        self.assertEqual(cropped["rect"], rect)
        with self.assertRaises(Refused):
            self.desk.dispatch(self.command("visibility", item=item["id"], stamp=item["stamp"], visible=False))
        self.desk.dispatch(self.command("visibility", item=item["id"], stamp=cropped["stamp"], visible=False))
        self.assertFalse(self.desk.state()["items"][0]["visible"])
        self.assertEqual(self.show.layers[self.show.program], program)

    def test_bad_rect_and_program_target_are_refused(self):
        item = self.initial["items"][0]
        width, height = item["size"]
        for rect in ([True, 0, 5, 5], [1, 0, 1, 5], [0, 0, width + 1, height]):
            with self.assertRaises(Refused):
                self.desk.dispatch(self.command("crop", item=item["id"], stamp=item["stamp"], rect=rect))
        self.show.preview = self.show.program
        state = self.desk.state()
        self.assertFalse(state["edit"])
        item = state["items"][0]
        with self.assertRaises(Refused):
            self.desk.dispatch(self.command("visibility", item=item["id"], stamp=item["stamp"], visible=False))
        with self.assertRaises(Refused):
            self.desk.snapshot({"guard": state["guard"], "which": "source", "item": item["id"], "stamp": item["stamp"]})

    def test_crop_rechecks_the_reviewed_item_during_handoff(self):
        for change in ("source", "lock", "scene", "geometry", "late_lock"):
            with self.subTest(change=change):
                show = Rehearsal()
                desk = Console(show, mode="rehearsal")
                state = desk.state()
                reviewed = state["items"][0]
                target = show.layers[show.preview][-1]
                original = show.call
                checks = 0
                writes = []

                def during_crop(request, **kwargs):
                    nonlocal checks
                    if request == "GetSceneList":
                        checks += 1
                        if checks == 1:
                            return original(request, **kwargs)
                        if change == "scene":
                            return dict(original(request, **kwargs), currentPreviewSceneUuid="new")
                        if change == "source":
                            target["sourceUuid"] = "replacement"
                        if change == "lock" or (change == "late_lock" and checks == 3):
                            target["sceneItemLocked"] = True
                        if change == "geometry":
                            target["sceneItemTransform"]["cropLeft"] = 1
                    if request == "SetSceneItemTransform":
                        writes.append(kwargs)
                    return original(request, **kwargs)

                with patch.object(show, "call", during_crop), self.assertRaises(Refused):
                    desk.dispatch(dict(action="crop", guard=state["guard"], item=reviewed["id"],
                                       stamp=reviewed["stamp"], rect=[0, 0, 100, 100]))
                self.assertFalse(writes)

    def test_locked_preview_item_refuses_crop(self):
        self.show.layers[self.show.preview][-1]["sceneItemLocked"] = True
        item = self.desk.state()["items"][0]
        self.assertTrue(item["locked"])
        with self.assertRaisesRegex(Refused, "Unlock"):
            self.desk.dispatch(self.command("crop", item=item["id"], stamp=item["stamp"], rect=[0, 0, 100, 100]))

    def test_transition_cleanup_does_not_modify_a_different_collection(self):
        self.show.transition = "Wipe"
        original = self.show.program

        def switch_collection(method, **data):
            if method == "GetSceneCollectionList" and self.show.program != original:
                return {"currentSceneCollectionName": "Another show"}
            return self.show.call(method, **data)

        with patch.object(self.desk, "call", switch_collection):
            self.desk.dispatch(self.command("take", style="cut"))
        self.assertNotEqual(original, self.show.program)
        self.assertEqual(self.show.transition, "Cut")

    def test_prior_stop_cannot_stop_an_observed_restart(self):
        self.output("start", "record")
        self.show.starts["record"] -= 30
        stop = self.command("output", output="record", operation="stop", confirm="stop record")
        self.show.call("StopRecord")
        self.show.call("StartRecord")
        with self.assertRaises(Refused):
            self.desk.dispatch(stop)
        self.assertTrue(self.desk.state()["record"])

    def test_nested_active_scene_is_read_only(self):
        item = self.initial["items"][0]

        def active_scene(method, **data):
            if method == "GetSourceActive":
                return {"videoActive": True}
            return self.show.call(method, **data)

        with patch.object(self.desk, "call", active_scene):
            self.assertFalse(self.desk.state()["edit"])
            with self.assertRaises(Refused):
                self.desk.dispatch(self.command("visibility", item=item["id"], stamp=item["stamp"], visible=False))

    def test_mute_and_gain_have_explicit_channel_and_stale_value_checks(self):
        channel = self.initial["mixer"][0]
        name = channel["name"]
        gain = self.command("volume", name=name, input=channel["id"], previous=channel["db"], db=-25.5)
        with self.assertRaises(Refused):
            self.desk.dispatch({**gain, "input": "renamed-or-replaced"})
        for value in (True, 7, -61):
            with self.assertRaises(Refused):
                self.desk.dispatch({**gain, "db": value})
        self.desk.dispatch(gain)
        self.assertEqual(self.desk.state()["mixer"][0]["db"], -25.5)
        with self.assertRaises(Refused):
            self.desk.dispatch({**gain, "db": -20})
        self.desk.dispatch(self.command("mute", name=name, input=channel["id"], mute=True))
        self.assertTrue(self.desk.state()["mixer"][0]["mute"])
        self.assertTrue(all(level is None for level in self.show.meters()[name]["levels"]))
        with self.assertRaises(Refused):
            self.desk.dispatch(self.command("mute", name="missing", input=channel["id"], mute=True))

    def test_output_requires_launch_permission_and_exact_confirmation(self):
        self.desk = Console(self.show, mode="control")
        with self.assertRaises(Refused):
            self.output("start", "stream")
        self.desk = Console(self.show, mode="control", outputs=True)
        command = self.command("output", output="stream", operation="start")
        for confirm in (None, "stop stream", "start record"):
            with self.assertRaises(Refused):
                self.desk.dispatch({**command, "confirm": confirm})
        self.assertFalse(self.desk.state()["stream"])
        self.output("start", "stream")
        self.assertTrue(self.desk.state()["stream"])
        self.output("stop", "stream")

    def test_absent_replay_capabilities_do_not_enable_commands(self):
        self.show.epoch = "connection-without-replay"

        def no_replay(method, **data):
            response = self.show.call(method, **data)
            if method == "GetVersion":
                response["availableRequests"] = [r for r in response["availableRequests"] if "Replay" not in r]
            return response

        with patch.object(self.desk, "call", no_replay):
            state = self.desk.state()
            self.assertIsNone(state["replay"])
            self.assertNotIn("StartReplayBuffer", state["available"])
            with self.assertRaises(Refused):
                self.desk.dispatch(self.command("studio", enabled=False))
            with self.assertRaises(Refused):
                self.output("start", "replay")

    def test_output_readback_and_studio_interlock(self):
        for key in ("record", "replay", "camera"):
            self.output("start", key)
            self.assertTrue(self.desk.state()[key])
            with self.assertRaises(Refused):
                self.desk.dispatch(self.command("studio", enabled=False))
            if key == "record":
                self.output("pause", key)
                self.assertTrue(self.desk.state()["paused"])
                self.output("resume", key)
                self.assertFalse(self.desk.state()["paused"])
            if key == "replay":
                self.output("save", key)
            self.output("stop", key)
            self.assertFalse(self.desk.state()[key])


class TelemetryChecks(unittest.TestCase):
    def test_channel_peaks_keep_input_and_stereo_output_separate(self):
        event = {"inputs": [
            {"inputName": "local", "inputLevelsMul": [[.01, .5, 1], [.03, .25, .5]]},
            {"inputName": "muted", "inputLevelsMul": [[0, 0, .1]]},
            {"inputName": "empty", "inputLevelsMul": []},
        ]}
        peaks = channel_peaks(event)
        self.assertEqual(peaks["local"]["levels"], [-6.02, -12.04])
        self.assertEqual(peaks["local"]["input"], 0)
        self.assertIsNone(peaks["muted"]["levels"][0])
        self.assertEqual(peaks["muted"]["input"], -20)
        self.assertNotIn("empty", peaks)

    def test_meter_data_expires_if_events_stop(self):
        with patch("fourcast.link.threading.Thread"):
            link = Link()
            link.latest = (10, {"mic": {"levels": [-9]}})
            with patch("fourcast.link.time.monotonic", side_effect=[10.1, 20]):
                self.assertIn("mic", link.meters())
                self.assertEqual(link.meters(), {})
            link.close()

    def test_bitrate_uses_bytes_over_time_and_resets_on_discontinuity(self):
        health = Health()
        stats = {"renderSkippedFrames": 4, "outputSkippedFrames": 2}

        def sample(n, epoch="a", **extra):
            stream = dict(outputActive=True, outputSkippedFrames=3, outputBytes=500_000 * n, outputDuration=1000 * n)
            return health.sample(stats, {**stream, **extra}, epoch)

        with patch("fourcast.console.time.monotonic", side_effect=range(1, 9)):
            self.assertIsNone(sample(1)["kbps"])
            second = sample(2)
            self.assertEqual(second["kbps"], 4000)
            self.assertEqual((second["network"], second["render"], second["encode"]), (3, 4, 2))
            self.assertIsNone(sample(3, "b")["kbps"])
            self.assertIsNone(sample(1, "b")["kbps"])
            self.assertIsNone(sample(2, "b", outputReconnecting=True)["kbps"])
            self.assertIsNone(sample(3, "b")["kbps"])
            self.assertIsNone(sample(4, "b", outputActive=False)["kbps"])
            self.assertIsNone(sample(5, "b")["kbps"])


class LocalHTTPChecks(unittest.TestCase):
    def setUp(self):
        self.desk = Console(Rehearsal(), mode="rehearsal")
        self.server = Server(self.desk)
        self.addCleanup(self.server.server_close)
        thread = Thread(target=self.server.serve_forever, args=(.01,), daemon=True)
        thread.start()
        self.addCleanup(thread.join, 2)
        self.addCleanup(self.server.shutdown)

    def request(self, path, status, *, method="POST", body="{}", headers=None):
        fields = {"Content-Type": "application/json", "Origin": self.server.origin, "X-Desk-Key": self.server.token}
        fields.update(headers or {})
        with closing(HTTPConnection(*self.server.server_address, timeout=3)) as client:
            client.request(method, path, body=body if method == "POST" else None, headers=fields)
            response = client.getresponse()
            data = response.read()
            self.assertEqual(response.status, status)
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            self.assertIsNone(response.headers.get("Access-Control-Allow-Origin"))
            self.assertNotIn(self.server.token.encode(), data)
            return data

    def command(self, action, **args):
        state = json.loads(self.request("/state", 200))
        return {"action": action, "guard": state["guard"], "ticket": state["ticket"], **args}

    def test_loopback_host_origin_and_key_are_all_required(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.assertEqual(self.server.launch_url(), self.server.origin + "/#" + self.server.token)
        for headers in ({"Host": "example.invalid"}, {"Origin": "null"}, {"Origin": "https://example.invalid"},
                        {"X-Desk-Key": ""}, {"X-Desk-Key": "wrong"}):
            self.request("/state", 403, headers=headers)
        state = json.loads(self.request("/state", 200))
        self.assertEqual(state["mode"], "rehearsal")
        self.assertTrue(json.loads(self.request("/meters", 200)))

    def test_launch_data_never_travels_as_a_static_asset(self):
        self.server.launch = {"bundle": {"title": "Local example"}}
        self.request("/launch", 404, method="GET")
        self.request("/launch", 403, headers={"X-Desk-Key": ""})
        self.assertEqual(json.loads(self.request("/launch", 200)), self.server.launch)
        self.assertNotIn(b"Local example", self.request("/state", 200))

    def test_path_allowlist_and_body_validation(self):
        self.assertIn(b"FourCast", self.request("/", 200, method="GET"))
        for path in ("/state", "/action", "/../obs_rpc.py", "/config.json"):
            self.request(path, 404, method="GET")
        self.request("/rpc", 404)
        for body in ("[]", "{", " " * 8192 + "{}"):
            self.request("/action", 400, body=body)
        self.request("/action", 400, headers={"Content-Type": "text/plain"})
        command = self.command("StartStream")
        self.request("/action", 409, body=json.dumps(command))
        self.assertFalse(self.desk.state()["stream"])

    def test_each_ticket_authorizes_at_most_one_dispatch(self):
        command = self.command("take", style="cut")
        with patch.object(self.desk, "dispatch", wraps=self.desk.dispatch) as dispatch:
            self.request("/action", 200, body=json.dumps(command))
            self.request("/action", 409, body=json.dumps(command))
            dispatch.assert_called_once()
        command.pop("ticket")
        self.request("/action", 409, body=json.dumps(command))

    def test_command_ticket_expires_and_rejects_changed_preview(self):
        command = self.command("take", style="cut")
        ticket = command["ticket"]
        guard, issued = self.server.tickets[ticket]
        self.server.tickets[ticket] = (guard, issued - 6)
        self.request("/action", 409, body=json.dumps(command))
        command = self.command("take", style="cut")
        self.desk.link.preview = "Slides"
        self.request("/action", 409, body=json.dumps(command))
        self.assertEqual(self.desk.link.program, "Opening")

    def test_picture_gap_invalidates_existing_ticket_even_after_restoring_preview(self):
        cmd = self.command("take", style="cut")
        show = self.desk.link
        old, call = show.preview, show.call
        def during(method, **args):
            result = call(method, **args)
            if method == "GetSourceScreenshot":
                show.preview = "Slides"
            return result
        with patch.object(show, "call", during):
            self.request("/snapshot", 409, body=json.dumps(dict(which="preview",guard=cmd["guard"])))
        show.preview = old
        self.request("/action", 409, body=json.dumps(cmd))
        self.assertEqual(show.program, "Opening")

    def test_gap_revokes_ticket_and_gap_after_write_is_unconfirmed(self):
        cmd = self.command("take", style="cut")
        with patch.object(self.desk, "state", side_effect=Refused("gap")):
            self.request("/state", 409)
        self.request("/action", 409, body=json.dumps(cmd))
        self.assertEqual(self.desk.link.program, "Opening")
        cmd = self.command("take", style="cut")
        with patch.object(self.desk, "state", side_effect=Refused("gap")):
            result = self.request("/action", 503, body=json.dumps(cmd))
            self.assertIn(b"unconfirmed",result)
        self.request("/action", 409, body=json.dumps(cmd))
        self.assertEqual(self.desk.link.program,"Holding")

    def test_catalog_and_archive_endpoints_are_exact(self):
        from fourcast.kits import catalog, library_zip
        self.assertEqual(json.loads(self.request("/catalog.json",200,method="GET")), catalog())
        self.assertEqual(self.request("/fork/demo.zip",200,method="GET"),library_zip("demo"))
        from fourcast.kits import institute_kit
        for name in ("watch-list.html", "host-guide.html", "cue-slates.html"):
            data = self.request("/aii-2026/" + name, 200, method="GET")
            self.assertEqual(data, institute_kit()[name].encode())
        for path in ("/fork/unknown.zip","/fork/../demo.zip","/catalog.json?path=config",
                     "/aii-2026/recordings.json","/aii-2026/watch-list.html?atlas=other"):
            self.request(path,404,method="GET")

    def test_malformed_readback_after_action_is_unconfirmed(self):
        command = self.command("take", style="cut")
        with patch.object(self.desk, "state", side_effect=KeyError("private-source-detail")):
            data = self.request("/action", 503, body=json.dumps(command))
        self.assertIn(b"unconfirmed", data)
        self.assertNotIn(b"private-source-detail", data)
        self.assertEqual(self.desk.link.program, "Holding")

    def test_unencodable_readback_cannot_issue_a_ticket_or_repeat_a_take(self):
        command = self.command("take", style="cut")
        original = self.desk.state

        def invalid_readback():
            return {**original(), "fault": float("nan")}

        with patch.object(self.desk, "state", side_effect=invalid_readback):
            data = self.request("/action", 503, body=json.dumps(command))
            self.assertIn(b"unconfirmed", data)
            self.assertNotIn(b"fault", data)
            self.assertFalse(self.server.tickets)
            self.request("/state", 503)
        self.request("/action", 409, body=json.dumps(command))
        self.assertEqual(self.desk.link.program, "Holding")
        self.assertIn("ticket", json.loads(self.request("/state", 200)))

    def test_unencodable_meter_reading_recovers(self):
        with patch.object(self.desk.link, "meters", return_value={"mic": float("inf")}):
            self.request("/meters", 503)
        self.request("/meters", 200)

    def test_busy_command_is_discarded_and_never_replayed(self):
        state = self.desk.state()
        body = json.dumps(self.command("take", style="cut"))
        with self.server.lock:
            self.request("/action", 429, body=body)
        self.assertEqual(self.desk.state()["program"], state["program"])
        body = json.dumps(self.command("take", style="cut"))
        result = json.loads(self.request("/action", 200, body=body))
        self.assertEqual(result["program"], state["preview"])
        self.request("/action", 409, body=body)

    def test_failed_action_is_not_retried_or_echoed(self):
        with patch.object(self.desk, "dispatch", side_effect=RuntimeError("private-source-detail")) as dispatch:
            data = self.request("/action", 503, body=json.dumps(self.command("take", style="cut")))
            dispatch.assert_called_once()
        self.assertNotIn(b"private-source-detail", data)
        self.request("/state", 200)
