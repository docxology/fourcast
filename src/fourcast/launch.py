"""Read only the requested local show files. Never expose an arbitrary file endpoint."""

from hashlib import sha256
import json
import re


def _read(path):
    with path.open("rb") as stream:
        raw = stream.read(131073)
    if len(raw) > 131072:
        raise ValueError("File exceeds 128 KiB.")
    return raw, json.loads(raw.decode("utf-8"), parse_constant=lambda _: None)


def _label(value, limit):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and not re.search(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", value)
        and len(value.encode("utf-16-le")) <= limit * 2
    )


def load_plan(bundle=None, bindings=None):
    if bundle is None:
        if bindings:
            raise ValueError("Supply --bundle with --bindings.")
        return None
    raw, data = _read(bundle)
    if not isinstance(data, dict) or set(data) != {"version", "title", "segments"}:
        raise ValueError("Expected a FourCast v1 bundle.")
    rows = data["segments"]
    if (
        not _label(data["title"], 80)
        or type(data["version"]) is not int
        or data["version"] != 1
        or not isinstance(rows, list)
        or not 1 <= len(rows) <= 256
    ):
        raise ValueError("Expected 1–256 segments in a v1 bundle.")
    if not all(
        isinstance(r, dict)
        and set(r) == {"role", "label", "minutes"}
        and _label(r["role"], 40)
        and _label(r["label"], 80)
        and type(r["minutes"]) is int
        and 1 <= r["minutes"] <= 1440
        for r in rows
    ):
        raise ValueError("Invalid segment fields.")
    local = None
    if bindings:
        _, local = _read(bindings)
        if (
            not isinstance(local, dict)
            or set(local) != {"profile", "collection", "sha256", "scenes"}
            or local["sha256"] != sha256(raw).hexdigest()
        ):
            raise ValueError("The binding must match the exact bundle file.")
        if (
            not isinstance(local["scenes"], list)
            or len(local["scenes"]) != len(rows)
            or not all(
                isinstance(x, str) and x.strip()
                for x in (local["profile"], local["collection"], *local["scenes"])
            )
        ):
            raise ValueError(
                "Expected profile, collection and one scene UUID per segment."
            )
    return {"bundle": data, "binding": local}
