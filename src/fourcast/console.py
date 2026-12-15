"""Narrow operator actions. Never accept arbitrary WebSocket methods from HTTP."""
import time

from .crop import ChangedTarget, preview_crop
from .identity import fingerprint, item_stamp


class Refused(Exception):
    """Operator-facing validation message."""


def require(condition, message="OBS changed. Check the new state and try again."):
    if not condition:
        raise Refused(message)


def describe_item(item):
    t = item["sceneItemTransform"]
    dimensions = [int(t[k]) for k in ("sourceWidth", "sourceHeight")]
    left, top, right, bottom = (t["crop" + k] for k in ("Left", "Top", "Right", "Bottom"))
    return {
        "id": item["sceneItemId"], "source": item["sourceUuid"], "name": item["sourceName"],
        "kind": item.get("inputKind") or "scene", "visible": item["sceneItemEnabled"],
        "locked": item["sceneItemLocked"],
        "size": dimensions, "rect": [left, top, dimensions[0] - right, dimensions[1] - bottom],
        "stamp": item_stamp(item),
    }


class Health:
    def __init__(self):
        self.previous = None

    def sample(self, stats, stream, epoch):
        now = time.monotonic()
        current = (now, stream.get("outputBytes"), stream.get("outputDuration"), epoch)
        bitrate = None
        if stream["outputActive"] and not stream.get("outputReconnecting"):
            if self.previous:
                then, size, duration, old_epoch = self.previous
                if (epoch == old_epoch and 0.05 < now - then < 6 and None not in
                        (size, duration, current[1], current[2]) and current[1] >= size and current[2] > duration):
                    bitrate = round(8 * (current[1] - size) / (now - then) / 1000)
            self.previous = current
        else:
            self.previous = None
        return {
            "fps": stats.get("activeFps"), "kbps": bitrate,
            "network": stream.get("outputSkippedFrames"), "render": stats.get("renderSkippedFrames"),
            "encode": stats.get("outputSkippedFrames"), "ms": stats.get("averageFrameRenderTime"),
            "cpu": stats.get("cpuUsage"), "disk": stats.get("availableDiskSpace"),
            "congestion": stream.get("outputCongestion"),
        }


OUTPUTS = {
    "stream": ("GetStreamStatus", "StartStream", "StopStream"),
    "record": ("GetRecordStatus", "StartRecord", "StopRecord"),
    "camera": ("GetVirtualCamStatus", "StartVirtualCam", "StopVirtualCam"),
    "replay": ("GetReplayBufferStatus", "StartReplayBuffer", "StopReplayBuffer"),
}


class Console:
    def __init__(self, link, *, mode="monitor", outputs=False, binding=None):
        self.binding = binding
        self.test_context = None
        self.link = link
        self.call = link.call
        self.mode = mode
        self.outputs = mode == "rehearsal" or (mode == "control" and outputs)
        self.health = Health()
        self.version_epoch = None
        self.requests = set()
        self.output_generation = 0
        self.last_outputs = {}

    def context(self):
        scenes = self.call("GetSceneList")
        if self.version_epoch != self.link.epoch:
            version = self.call("GetVersion")
            self.requests = set(version["availableRequests"])
            self.version = version["obsVersion"]
            self.version_epoch = self.link.epoch
        studio = self.call("GetStudioModeEnabled")["studioModeEnabled"]
        program = scenes["currentProgramSceneUuid"]
        preview = scenes.get("currentPreviewSceneUuid") if studio else None
        require(program and (not studio or preview), "Waiting for scene identities from OBS.")
        state = {
            "studio": studio, "program": program, "preview": preview,
            "collection": self.call("GetSceneCollectionList")["currentSceneCollectionName"],
            "profile": self.call("GetProfileList")["currentProfileName"],
            "mode": self.mode, "outputs": self.outputs, "version": self.version,
        }
        raw = {}
        for key, (getter, start, stop) in OUTPUTS.items():
            result = None
            if getter in self.requests:
                try:
                    result = self.call(getter)
                except RuntimeError as exc:
                    if key in ("stream", "record") or "OBS code 604" not in str(exc):
                        raise
            if key in ("stream", "record"):
                require(result is not None, "This OBS connection lacks output status requests.")
            raw[key] = result or {}
            state[key] = result["outputActive"] if result else None
        state["paused"] = raw["record"].get("outputPaused", False)
        state["reconnecting"] = raw["stream"].get("outputReconnecting", False)
        # Compare elapsed times as well as active flags to detect output restarts.
        for key, output in raw.items():
            current = (state[key], output.get("outputDuration") or 0)
            active, duration = self.last_outputs.get(key, current)
            if active != current[0] or current[1] < duration:
                self.output_generation += 1
            self.last_outputs[key] = current
        state["items"] = self.items(preview)
        state["scenes"] = [{"name": scene["sceneName"], "id": scene["sceneUuid"]}
                           for scene in sorted(scenes["scenes"], key=lambda x: x["sceneIndex"])]
        if self.binding:
            order = {id_: i for i, id_ in reversed(list(enumerate(self.binding["scenes"])))}
            state["scenes"].sort(key=lambda s: order.get(s["id"], len(self.binding["scenes"])))
        # Include displayed names and scene ordering in the action guard.
        context = (state["profile"], state["collection"])
        state["lock"] = ""
        if self.binding:
            expected = (self.binding["profile"], self.binding["collection"])
            if context != expected or not set(self.binding["scenes"]) <= {s["id"] for s in state["scenes"]}:
                state["lock"] = "The launch binding no longer matches this show. Check profile, collection and scenes."
        if self.mode == "test":
            if self.test_context is None:
                self.test_context = expected if self.binding else context
            if context != self.test_context:
                state["lock"] = "The show changed. Return to the initial profile and collection or relaunch."
            elif (state["reconnecting"] or any(state[k] is not False for k in ("stream", "record"))
                  or state["camera"] or state["replay"]):
                state["lock"] = "Output active or reconnecting. Test controls are locked."
            elif "GetOutputList" in self.requests:
                if any(o.get("outputActive") is not False for o in self.call("GetOutputList")["outputs"]):
                    state["lock"] = "An additional OBS output is active. Test controls are locked."
        state["guard"] = fingerprint([self.link.epoch, self.output_generation, state])
        state["timers"] = {key: value.get("outputDuration") for key, value in raw.items()}
        state["available"] = [request for request in sorted(self.requests)
                              if request in {m for methods in OUTPUTS.values() for m in methods}
                              or request in ("PauseRecord", "ResumeRecord", "SaveReplayBuffer")]
        return state, raw["stream"]

    def items(self, preview):
        if not preview:
            return []
        rows = self.call("GetSceneItemList", sceneUuid=preview)["sceneItems"]
        return [describe_item(row) for row in reversed(rows)]

    def input_ids(self):
        return {i["inputName"]: i["inputUuid"] for i in self.call("GetInputList")["inputs"]}

    def audio(self, name, identity):
        volume = self.call("GetInputVolume", inputUuid=identity)["inputVolumeDb"]
        return {
            "name": name, "id": identity, "db": round(max(-100, volume), 2),
            "mute": self.call("GetInputMute", inputUuid=identity)["inputMuted"],
            "tracks": [n for n, enabled in self.call("GetInputAudioTracks", inputUuid=identity)["inputAudioTracks"].items() if enabled],
            "monitor": self.call("GetInputAudioMonitorType", inputUuid=identity)["monitorType"].removeprefix("OBS_MONITORING_TYPE_").lower(),
        }

    def active_audio(self):
        # A missing meter sample is not evidence that a muted device disappeared.
        signals = self.link.meters()
        inputs = self.call("GetInputList")["inputs"]
        active = {}
        for row in inputs:
            name, identity = row["inputName"], row["inputUuid"]
            kind = row.get("inputKind", "")
            if name in signals:
                active[name] = identity
            elif any(k in kind for k in ("audio", "wasapi", "pulse_", "alsa_", "jack_")):
                if self.call("GetSourceActive", sourceUuid=identity).get("videoActive"):
                    active[name] = identity
            if len(active) == 32:
                break
        return active

    def mixer(self):
        channels = []
        ids = self.active_audio()
        for name in ids:
            try:
                channels.append(self.audio(name, ids[name]))
            except RuntimeError as exc:
                if "OBS code" not in str(exc):
                    raise
        return channels

    def state(self):
        state, stream = self.context()
        state["thumbnails"] = (self.binding["scenes"] if self.binding and self.mode == "test" and not state["lock"] else [])
        state["edit"] = bool(state["preview"] and state["preview"] != state["program"]
                             and not self.call("GetSourceActive", sourceUuid=state["preview"])["videoActive"])
        state["mixer"] = self.mixer()
        state["health"] = self.health.sample(self.call("GetStats"), stream, self.link.epoch)
        return state

    def checked(self, payload, *, reading=False):
        state, _ = self.context()
        if not reading:
            require(not state["lock"], state["lock"])
        require(state["guard"] == payload.get("guard"))
        return state

    def preview_target(self, state, payload):
        preview = state["preview"]
        require(preview and state["program"] != preview, "Cue a different scene in Studio Mode.")
        require(not self.call("GetSourceActive", sourceUuid=preview)["videoActive"],
                "This scene is also active on Program.")
        require(type(payload.get("item")) is int, "Choose a source item.")
        item = next((i for i in self.items(preview) if i["id"] == payload["item"]), None)
        require(item and item["stamp"] == payload.get("stamp"), "Source or geometry changed. Inspect Preview again.")
        return item

    def snapshot(self, payload):
        state = self.checked(payload, reading=True)
        which = payload.get("which")
        if which == "thumbnail" and self.mode == "rehearsal":
            scene = payload.get("scene")
            require(scene in [s["id"] for s in state["scenes"]])
            return {"data": self.link.picture(scene, 144)["imageData"]}
        require(which in ("preview", "program", "source", "thumbnail"), "Unknown monitor.")
        if which == "thumbnail":
            source = payload.get("scene")
            require(self.mode == "test" and self.binding and not state["lock"]
                    and source in self.binding["scenes"], "Thumbnail unavailable.")
        elif which == "source":
            source = self.preview_target(state, payload)["source"]
        else:
            source = state[which]
        require(source, "No scene selected.")
        width = 1024 if which == "source" else 672
        if which == "thumbnail":
            width = 144
        data = self.call("GetSourceScreenshot", sourceUuid=source, imageFormat="jpg",
                         imageWidth=width, imageCompressionQuality=76)["imageData"]
        require(data.startswith("data:image/jpeg;base64,") or data.startswith("data:image/jpg;base64,"),
                "Expected a JPEG scene snapshot.")
        return {"data": data, "guard": state["guard"]}

    def wait_for(self, check, duration=2):
        deadline = time.monotonic() + duration
        while not check():
            if time.monotonic() >= deadline:
                raise Refused("OBS has not confirmed the change. Inspect OBS before retrying.")
            time.sleep(.06)

    def take(self, state, payload):
        require(state["studio"] and state["preview"] != state["program"], "Cue another scene first.")
        style = payload.get("style")
        require(style in ("cut", "fade"), "Choose Cut or Fade.")
        duration = payload.get("duration", 300)
        require(type(duration) is int and 50 <= duration <= 2000, "Invalid fade time.")
        transitions = self.call("GetSceneTransitionList")["transitions"]
        target = next((t["transitionName"] for t in transitions if t["transitionKind"] == style + "_transition"), None)
        require(target, "This transition is unavailable.")
        if "GetSceneSceneTransitionOverride" in self.requests:
            override = self.call("GetSceneSceneTransitionOverride", sceneUuid=state["preview"])
            require(not override.get("transitionName"), "Preview has a transition override. Take it in OBS.")
        original = self.call("GetCurrentSceneTransition")
        previous = original["transitionName"]
        changed_duration = False
        epoch = self.link.epoch
        self.checked(payload)
        try:
            if previous != target:
                self.call("SetCurrentSceneTransition", transitionName=target)
            selected = self.call("GetCurrentSceneTransition")
            require(selected["transitionName"] == target)
            old_duration = selected.get("transitionDuration")
            if style == "fade" and old_duration != duration:
                self.checked(payload)
                self.call("SetCurrentSceneTransitionDuration", transitionDuration=duration)
                changed_duration = True
            active = self.call("GetCurrentSceneTransition")
            require(active["transitionName"] == target)
            if style == "fade":
                require(active["transitionDuration"] == duration)
            self.checked(payload)
            self.call("TriggerStudioModeTransition")
            self.wait_for(lambda: self.call("GetCurrentProgramScene")["currentProgramSceneUuid"] == state["preview"],
                          2 + duration / 1000)
            # Program can switch before OBS finishes swapping the Studio Mode
            # scene copies. Do not change the transition in that same frame.
            time.sleep((duration / 1000 if style == "fade" else 0) + .18)
        finally:
            current = self.call("GetCurrentSceneTransition")
            same_show = (self.link.epoch == epoch and
                         self.call("GetSceneCollectionList")["currentSceneCollectionName"] == state["collection"] and
                         self.call("GetProfileList")["currentProfileName"] == state["profile"])
            if (same_show and current["transitionName"] == target and
                    (not changed_duration or current.get("transitionDuration") == duration)):
                def check_restore():
                    if self.mode == "test":
                        fresh, _ = self.context()
                        require(not fresh["lock"] and self.link.epoch == epoch,
                                "Output or context changed. Check Program and restore the transition in OBS.")
                if changed_duration and old_duration is not None:
                    check_restore()
                    self.call("SetCurrentSceneTransitionDuration", transitionDuration=old_duration)
                if previous != target:
                    check_restore()
                    self.call("SetCurrentSceneTransition", transitionName=previous)
                    self.wait_for(lambda: self.call("GetCurrentSceneTransition")["transitionName"] == previous)
                    if self.mode != "rehearsal":
                        time.sleep(.08)

    def source_action(self, state, payload):
        item = self.preview_target(state, payload)
        ref = dict(sceneUuid=state["preview"], sceneItemId=item["id"])
        if payload["action"] == "visibility":
            value = payload.get("visible")
            require(type(value) is bool and value != item["visible"])
            self.preview_target(self.checked(payload), payload)
            self.call("SetSceneItemEnabled", **ref, sceneItemEnabled=value)
            require(self.call("GetSceneItemEnabled", **ref)["sceneItemEnabled"] == value)
        else:
            require(not item["locked"], "Unlock this item in OBS before cropping.")
            require(item["visible"], "Enable the source in Preview before cropping.")
            rect = payload.get("rect")
            require(isinstance(rect, list) and len(rect) == 4, "Select a rectangle.")
            name = next(s["name"] for s in state["scenes"] if s["id"] == state["preview"])
            self.preview_target(self.checked(payload), payload)
            try:
                preview_crop(self.link, name, item["id"], rect, scene_uuid=state["preview"],
                             expected_stamp=item["stamp"], apply=True)
            except ChangedTarget as exc:
                raise Refused("Preview target changed. Inspect the item in OBS before retrying.") from exc
            except ValueError as exc:
                raise Refused("Use a nonempty rectangle inside native source dimensions.") from exc

    def audio_action(self, payload):
        name = payload.get("name")
        require(isinstance(name, str) and name in self.active_audio(), "Channel is no longer active.")
        identity = payload.get("input")
        require(identity and self.input_ids().get(name) == identity, "Input changed. Check the mixer.")
        self.checked(payload)
        before = self.audio(name, identity)
        if payload["action"] == "mute":
            value = payload.get("mute")
            require(type(value) is bool and before["mute"] is not value)
            self.call("SetInputMute", inputUuid=identity, inputMuted=value)
            require(self.audio(name, identity)["mute"] == value)
        else:
            db = payload.get("db")
            require(type(db) in (int, float) and -60 <= db <= 6, "Use a level between −60 and +6 dB.")
            require(before["db"] == payload.get("previous"))
            self.call("SetInputVolume", inputUuid=identity, inputVolumeDb=db)
            require(abs(self.audio(name, identity)["db"] - db) < .1)

    def output_action(self, state, payload):
        require(self.outputs, "Output controls are disabled at launch.")
        key = payload.get("output")
        require(key in OUTPUTS and state[key] is not None, "This output is unavailable.")
        operation = payload.get("operation")
        require(payload.get("confirm") == f"{operation} {key}", "Confirm this output change.")
        getter, start, stop = OUTPUTS[key]
        if operation in ("start", "stop"):
            expected = operation == "start"
            require(state[key] != expected)
            method = start if expected else stop
            field = "outputActive"
        elif key == "record" and operation in ("pause", "resume"):
            expected = operation == "pause"
            require(state[key] and state["paused"] != expected)
            method = "PauseRecord" if expected else "ResumeRecord"
            field = "outputPaused"
        elif key == "replay" and operation == "save":
            require(state[key] and "SaveReplayBuffer" in state["available"])
            self.checked(payload)
            self.call("SaveReplayBuffer")
            return
        else:
            raise Refused("Unsupported output command.")
        require(method in state["available"], "OBS does not offer this output action.")
        self.checked(payload)
        self.call(method)
        self.wait_for(lambda: self.call(getter)[field] == expected, 4)

    def dispatch(self, payload):
        action = payload.get("action")
        require(self.mode in ("test", "control", "rehearsal"), "This session is monitor only.")
        state = self.checked(payload)
        if action == "cue":
            require(state["studio"], "Enable Studio Mode in OBS to cue scenes.")
            target = payload.get("scene")
            require(target in [s["id"] for s in state["scenes"]], "Unknown scene.")
            self.call("SetCurrentPreviewScene", sceneUuid=target)
            self.wait_for(lambda: self.call("GetCurrentPreviewScene")["currentPreviewSceneUuid"] == target)
        elif action == "studio":
            value = payload.get("enabled")
            require(type(value) is bool and value != state["studio"])
            require(all(state[k] is False for k in OUTPUTS), "Use OBS if an output is active or unknown.")
            self.call("SetStudioModeEnabled", studioModeEnabled=value)
            self.wait_for(lambda: self.call("GetStudioModeEnabled")["studioModeEnabled"] == value)
        elif action == "take":
            self.take(state, payload)
        elif action in ("visibility", "crop"):
            self.source_action(state, payload)
        elif action in ("mute", "volume"):
            self.audio_action(payload)
        elif action == "output":
            self.output_action(state, payload)
        else:
            raise Refused("Unsupported command.")
