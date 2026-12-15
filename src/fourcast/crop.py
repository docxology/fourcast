"""Recheck the item and crop an isolated Studio Mode Preview source."""
import math
from collections.abc import Mapping, Sequence
from typing import TypedDict

from .identity import item_stamp


class ChangedTarget(RuntimeError):
    """The reviewed item can no longer be edited safely."""


class PreviewState(TypedDict):
    stamp: str
    program: str
    preview: str
    address: dict[str, str]
    program_uuid: str | None
    source: str
    source_uuid: str | None
    source_pixels: tuple[int, int]
    transform: Mapping[str, object]


class CropPlan(TypedDict):
    applied: bool
    program: str
    preview: str
    scene_item_id: int
    source: str
    source_pixels: tuple[int, int]
    rect: Sequence[int]
    previous_crop: dict[str, object]
    crop: dict[str, int]


def validate_rect(rect: Sequence[int]) -> None:
    """Reject non-integer rectangle coordinates before they can reach OBS."""
    if (not isinstance(rect, Sequence) or isinstance(rect, (str, bytes, bytearray))
            or len(rect) != 4 or any(type(value) is not int for value in rect)):
        raise ValueError("Crop rectangle must use integer source pixels")


def crop_for_rect(width: int, height: int, rect: Sequence[int]) -> dict[str, int]:
    """Convert a half-open source-pixel rectangle to OBS crop values."""
    if type(width) is not int or type(height) is not int or width <= 0 or height <= 0:
        raise ValueError("Source dimensions must be positive integers")
    validate_rect(rect)
    x0, y0, x1, y1 = rect
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError(f"Crop rectangle must be nonempty and inside {width} × {height} source pixels")
    return {"cropLeft": x0, "cropTop": y0, "cropRight": width - x1, "cropBottom": height - y1}


def source_pixels(transform: Mapping[str, object]) -> tuple[int, int]:
    """Normalize observed pixel dimensions, keeping unknown geometry unavailable."""
    dimensions = (transform.get("sourceWidth"), transform.get("sourceHeight"))
    for value in dimensions:
        if (
            not isinstance(value, (int, float)) or isinstance(value, bool)
            or (isinstance(value, float) and not math.isfinite(value))
            or value <= 0 or value != int(value)
        ):
            raise RuntimeError("Source pixel dimensions are unavailable")
    return int(dimensions[0]), int(dimensions[1])


def snapshot(obs, scene, item_id, scene_uuid) -> PreviewState:
    if not obs.call("GetStudioModeEnabled")["studioModeEnabled"]:
        raise RuntimeError("Enable Studio Mode before staging a crop")
    current_program = obs.call("GetCurrentProgramScene")
    current_preview = obs.call("GetCurrentPreviewScene")
    program = current_program["currentProgramSceneName"]
    preview = current_preview["currentPreviewSceneName"]
    if scene == program:
        raise RuntimeError("Target scene is active on Program")
    if scene != preview:
        raise RuntimeError("Select the target scene in Preview first")
    if not scene_uuid or current_preview.get("currentPreviewSceneUuid") != scene_uuid:
        raise ChangedTarget("Preview was replaced")
    address = {"sceneUuid": scene_uuid}
    source = {"sourceUuid": scene_uuid}
    if obs.call("GetSourceActive", **source)["videoActive"]:
        raise RuntimeError("Target scene is active on Program")
    items = obs.call("GetSceneItemList", **address)["sceneItems"]
    item = next((item for item in items if item["sceneItemId"] == item_id), None)
    if item is None or item.get("sceneItemLocked") is not False:
        raise ChangedTarget("Target item missing or locked")
    if not item["sceneItemEnabled"]:
        raise RuntimeError("Enable the target item in Preview first")
    transform = item["sceneItemTransform"]
    pixels = source_pixels(transform)
    return {"program": program, "preview": preview, "address": address, "stamp": item_stamp(item),
            "program_uuid": current_program.get("currentProgramSceneUuid"), "source": item["sourceName"],
            "source_uuid": item.get("sourceUuid"), "source_pixels": pixels,
            "transform": transform}


def build_crop_plan(state: PreviewState, item_id: int, rect: Sequence[int]) -> CropPlan:
    """Plan from supplied state only; this does not observe OBS or rendered pixels."""
    crop = crop_for_rect(*state["source_pixels"], rect)
    return {
        "applied": False, "program": state["program"], "preview": state["preview"],
        "scene_item_id": item_id, "source": state["source"],
        "source_pixels": state["source_pixels"], "rect": rect,
        "previous_crop": {key: state["transform"][key] for key in crop}, "crop": crop,
    }


def preview_crop(obs, scene, item_id, rect, *, scene_uuid, expected_stamp, apply=False, before_write=None):
    validate_rect(rect)
    original = snapshot(obs, scene, item_id, scene_uuid)
    if original["stamp"] != expected_stamp:
        raise ChangedTarget("Source or geometry changed")
    result = build_crop_plan(original, item_id, rect)
    if not apply:
        return result
    if snapshot(obs, scene, item_id, scene_uuid) != original:
        raise RuntimeError("Program, Preview or item state changed while planning the crop")
    crop = result["crop"]
    # A profile or output can change while the geometry snapshots are being read.
    if before_write is not None:
        before_write()
    obs.call("SetSceneItemTransform", **original["address"], sceneItemId=item_id, sceneItemTransform=crop)
    current = snapshot(obs, scene, item_id, scene_uuid)
    identity_fields = ("address", "source", "source_uuid", "source_pixels")
    if any(current[key] != original[key] for key in identity_fields) or any(
        current["transform"][key] != value for key, value in crop.items()
    ):
        raise RuntimeError("Crop write did not match readback. Inspect Preview before taking the scene.")
    result["applied"] = True
    return result
