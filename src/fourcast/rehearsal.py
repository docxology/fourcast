"""An isolated, in-memory show that exercises the same command and crop paths."""
import base64
from functools import lru_cache
from io import BytesIO
import math
import time
import uuid

from PIL import Image, ImageDraw, ImageFont

from .console import OUTPUTS
from .kits import MEDIA, SOLAR


TITLES = {"Opening": "FourCast", "Holding": "Stand by", "Discussion": "Discussion",
          "Slides": "Presentation", "Closing": "Thank you"}
# Separate role names prevent replacing replay sources in real collections.
CURRENT = {"NOAA · Solar title": "opening.jpg", "NOAA · Current wind": "wind.jpg",
           "NOAA · Gateway": "phase.jpg", "NOAA · Discussion": "lower.png"}
TRACKS = ("Microphone", "Guest audio", "Playback")
SIZE = (1280, 720)


def font(size):
    for face in ("HelveticaNeue.ttc", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(face, size, index=1 if face.endswith(".ttc") else 0)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


@lru_cache(maxsize=22)
def artwork(scene, layer):
    if scene in CURRENT:
        with Image.open(MEDIA / CURRENT[scene]) as graphic:
            image = Image.new("RGBA", SIZE, "#101113")
            image.alpha_composite(graphic.convert("RGBA").resize(SIZE, Image.Resampling.LANCZOS))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, SIZE[0], 44), fill="#101113")
        draw.text((640, 22), "REHEARSAL   /   RECORDED SOLAR WIND", anchor="mm",
                  font=font(22), fill="#ffb580")
        return image
    if scene in SOLAR:
        with Image.open(MEDIA / SOLAR[scene]) as graphic:
            return graphic.convert("RGBA").resize(SIZE, Image.Resampling.LANCZOS)
    image = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(image)
    if layer == 1:
        draw.rectangle((0, 0, *SIZE), fill="#08090a")
    if layer == 2:
        phase = list(TITLES).index(scene) * .95
        for index in range(-16, 17):
            z = index / 16
            path = []
            for x in range(-2, 1282, 3):
                u = x / 1280
                y = 454 + z * 178 + (116 + 40 * z) * math.sin(u * 6 + phase + z * 1.9)
                y += 52 * math.sin(u * 10 + phase + 2 * z)
                if scene == "Opening":
                    y += 198 - 450 * u**3 + 50 * math.sin(u * 11 + z * 3)
                elif scene == "Holding":
                    y = (466 + 77 * math.sin(u * 6 - 1.5) + 37 * math.sin(u * 13 + 1)
                         + (83 + 186 * math.cos(u * 6)) * z + 48 * math.sin(u * 10 + z * 2.4))
                path.append((x, y))
            shade = round(49 + 125 * (1 - abs(z)) ** 3)
            draw.line(path, fill="#ed3946" if index == -4 else (shade, shade, shade), width=3 if index == -4 else 1)
    if layer == 3:
        if scene == "Opening":
            # The three faces echo the mark in the desk header.
            draw.polygon([(348, 210), (242, 391), (336, 348)], fill="#ffffff")
            draw.polygon([(357, 211), (365, 348), (455, 391)], fill="#ef3445")
            draw.polygon([(249, 406), (348, 360), (449, 406), (350, 428)], fill="#acafb6")
            draw.text((482, 338), TITLES[scene], anchor="lm", font=font(130), fill="white", stroke_width=1)
        else:
            draw.text((640, 276), TITLES[scene], anchor="mm", font=font(103), fill="white", stroke_width=1)
    return image


def source_item(scene, number, title, kind):
    return {
        "sceneItemId": number, "sourceUuid": f"{scene}-{number}", "sourceName": title,
        "inputKind": kind, "sceneItemEnabled": True, "sceneItemLocked": False,
        "sceneItemTransform": dict(sourceWidth=SIZE[0], sourceHeight=SIZE[1],
                                   cropLeft=0, cropTop=0, cropRight=0, cropBottom=0),
    }


class Rehearsal:
    def __init__(self):
        self.epoch = uuid.uuid4().hex
        self.program, self.preview, self.studio = "Opening", "Holding", True
        self.transition, self.duration = "Fade", 300
        self.faders = dict(zip(TRACKS, [-6, -12, -3]))
        self.muted = set()
        self.starts = {key: None for key in OUTPUTS}
        self.paused = False
        self.pause_time = None
        self.layers = {
            name: [source_item(name, 1, "Background", "color_source_v3"),
                   source_item(name, 2, "Wave field", "image_source"),
                   source_item(name, 3, "Standby title" if name == "Holding" else name + " title", "text_ft2_source_v2")]
            for name in TITLES
        }
        # Image Sources match the four offline stills, including their replay labels.
        for name in (*SOLAR, *CURRENT):
            self.layers[name] = [source_item(name, 1, name + " · SynthOBS", "image_source")]

    def reset(self):
        pass

    def close(self):
        pass

    def meters(self):
        levels = {}
        for i, name in enumerate(TRACKS):
            t = time.monotonic() * (4 + i) + i * 3
            peak = -8 + 5 * math.sin(t) + 2 * math.cos(t * 1.7)
            post = peak + self.faders[name]
            levels[name] = {"input": peak, "levels": [None, None] if name in self.muted else [post, post - 2]}
        return levels

    def picture(self, source, width):
        result = Image.new("RGBA", SIZE, "black")
        for scene, layers in self.layers.items():
            if source != scene and not source.startswith(scene + "-"):
                continue
            for layer in layers:
                art = artwork(scene, layer["sceneItemId"])
                if source == layer["sourceUuid"]:
                    result.alpha_composite(art)
                if source == scene and layer["sceneItemEnabled"]:
                    tr = layer["sceneItemTransform"]
                    rect = (tr["cropLeft"], tr["cropTop"], SIZE[0] - tr["cropRight"], SIZE[1] - tr["cropBottom"])
                    result.alpha_composite(art.crop(rect), dest=rect[:2])
        buffer = BytesIO()
        result.convert("RGB").resize((width, round(width * 9 / 16))).save(buffer, "JPEG", quality=89)
        return {"imageData": "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()}

    def output(self, key, request):
        get, start, stop = OUTPUTS[key]
        if request == get:
            at = self.starts[key]
            now = self.pause_time if key == "record" and self.paused else time.monotonic()
            elapsed = now - at if at is not None else 0
            return dict(outputActive=at is not None, outputDuration=int(elapsed * 1000),
                        outputPaused=key == "record" and self.paused,
                        outputBytes=int(elapsed * 725000 + 12000 * math.sin(elapsed * 2)),
                        outputReconnecting=False, outputCongestion=0, outputSkippedFrames=0)
        self.starts[key] = time.monotonic() if request == start else None
        if key == "record":
            self.paused = False
            self.pause_time = None
        return {}

    def call(self, request, **args):
        scene = args.get("sceneUuid")
        name = args.get("inputUuid")
        for key, methods in OUTPUTS.items():
            if request in methods:
                return self.output(key, request)
        if "sceneItemId" in args:
            item = next(i for i in self.layers[scene] if i["sceneItemId"] == args["sceneItemId"])
        match request:
            case "GetVersion":
                methods = [m for group in OUTPUTS.values() for m in group]
                return dict(obsVersion="Simulation", availableRequests=methods + ["PauseRecord", "ResumeRecord", "SaveReplayBuffer"])
            case "GetSceneList":
                return dict(currentProgramSceneUuid=self.program, currentPreviewSceneUuid=self.preview if self.studio else None,
                            scenes=[dict(sceneUuid=s, sceneName=s, sceneIndex=i) for i, s in enumerate(self.layers)])
            case "GetSceneCollectionList":
                return dict(currentSceneCollectionName="Practice show")
            case "GetProfileList":
                return dict(currentProfileName="Rehearsal")
            case "GetCurrentProgramScene":
                return dict(currentProgramSceneUuid=self.program, currentProgramSceneName=self.program)
            case "GetCurrentPreviewScene":
                return dict(currentPreviewSceneUuid=self.preview, currentPreviewSceneName=self.preview)
            case "GetStudioModeEnabled":
                return dict(studioModeEnabled=self.studio)
            case "SetStudioModeEnabled":
                self.studio = args["studioModeEnabled"]
            case "SetCurrentPreviewScene":
                self.preview = scene
            case "GetSceneItemList":
                return dict(sceneItems=self.layers[scene])
            case "GetSourceActive":
                return dict(videoActive=args["sourceUuid"] == self.program)
            case "GetSceneItemEnabled":
                return dict(sceneItemEnabled=item["sceneItemEnabled"])
            case "SetSceneItemEnabled":
                item["sceneItemEnabled"] = args["sceneItemEnabled"]
            case "SetSceneItemTransform":
                item["sceneItemTransform"].update(args["sceneItemTransform"])
            case "GetSourceScreenshot":
                return self.picture(args["sourceUuid"], args["imageWidth"])
            case "GetSceneTransitionList":
                return dict(transitions=[dict(transitionName=s, transitionKind=s.lower()+"_transition") for s in ("Cut", "Fade")])
            case "GetCurrentSceneTransition":
                return dict(transitionName=self.transition, transitionDuration=self.duration)
            case "SetCurrentSceneTransition":
                self.transition = args["transitionName"]
            case "SetCurrentSceneTransitionDuration":
                self.duration = args["transitionDuration"]
            case "TriggerStudioModeTransition":
                self.program, self.preview = self.preview, self.program
            case "GetInputList":
                return dict(inputs=[dict(inputName=n, inputUuid=n) for n in TRACKS])
            case "GetInputMute":
                return dict(inputMuted=name in self.muted)
            case "SetInputMute":
                (self.muted.add if args["inputMuted"] else self.muted.discard)(name)
            case "GetInputVolume":
                return dict(inputVolumeDb=self.faders[name])
            case "SetInputVolume":
                self.faders[name] = args["inputVolumeDb"]
            case "GetInputAudioTracks":
                return dict(inputAudioTracks={"1": True, "2": name == "Microphone"})
            case "GetInputAudioMonitorType":
                return dict(monitorType="OBS_MONITORING_TYPE_NONE")
            case "GetStats":
                return dict(activeFps=30, renderSkippedFrames=0, outputSkippedFrames=0,
                            averageFrameRenderTime=2.6, cpuUsage=8.1, availableDiskSpace=65536)
            case "SaveReplayBuffer":
                pass
            case "PauseRecord":
                self.paused, self.pause_time = True, time.monotonic()
            case "ResumeRecord":
                self.starts["record"] += time.monotonic() - self.pause_time
                self.paused = False
                self.pause_time = None
            case _:
                raise RuntimeError("Unknown simulation request")
        return {}
