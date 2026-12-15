"""Shared observations for commands that depend on a specific OBS state."""
import hashlib
import json


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def item_stamp(item):
    return fingerprint([item["sourceUuid"], item["sceneItemTransform"],
                        item["sceneItemEnabled"], item["sceneItemLocked"]])
