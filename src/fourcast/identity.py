"""Shared observations for commands that depend on a specific OBS state."""
import hashlib
import json


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def item_stamp(item):
    return fingerprint([item["sourceUuid"], item["sceneItemTransform"],
                        item["sceneItemEnabled"], item["sceneItemLocked"]])


class Refused(Exception):
    """Operator-facing validation message."""


def scene_pair(scenes, studio):
    """Resolve both buses against a single, internally consistent scene list."""
    message = "Waiting for scene identities from OBS."
    if type(studio) is not bool or not isinstance(scenes, dict) or not isinstance(scenes.get("scenes"), list):
        raise Refused(message)
    names = {}
    for row in scenes["scenes"]:
        if not isinstance(row, dict):
            raise Refused(message)
        key, name = row.get("sceneUuid"), row.get("sceneName")
        if (not isinstance(key, str) or not key.strip() or key in names
                or not isinstance(name, str) or not name.strip()):
            raise Refused(message)
        names[key] = name
    program = scenes.get("currentProgramSceneUuid")
    preview = scenes.get("currentPreviewSceneUuid") if studio else None
    for bus, key in (("Program", program), ("Preview", preview)):
        if bus == "Preview" and not studio:
            continue
        if not isinstance(key, str) or key not in names:
            raise Refused(message)
        if scenes.get(f"current{bus}SceneName", names[key]) != names[key]:
            raise Refused(message)
    return program, preview, names
