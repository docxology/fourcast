"""Read only the requested local show files. Never expose an arbitrary file endpoint."""

from hashlib import sha256
import json
import re


MAX_BYTES = 128 * 1024
# Keep in sync with validLabel in static/bundles.mjs. Python's str.strip()
# omits U+FEFF, which JavaScript trims. Count non-BMP characters as two units.
_FORBIDDEN = re.compile(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff\u2028-\u202e\u2066-\u2069]")
_PADDING = " \u00a0\u1680\u202f\u205f\u3000\ufeff" + "".join(
    map(chr, range(0x2000, 0x200B))
)


def _invalid_number(_):
    raise ValueError("Expected a JSON number.")


def _read(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("File exceeds 128 KiB.")
    # The digest covers the original bytes, including an optional UTF-8 BOM.
    return raw, json.loads(raw.decode("utf-8-sig"), parse_constant=_invalid_number)


def _label(value, limit=None):
    if not isinstance(value, str) or _FORBIDDEN.search(value):
        raise ValueError("Use single-line names and labels.")
    if limit is not None and len(value.encode("utf-16-le")) > limit * 2:
        raise ValueError("Name or label too long.")
    trimmed = value.strip(_PADDING)
    if not trimmed:
        raise ValueError("Use nonempty names and labels.")
    return trimmed


def _whole(value, maximum):
    # JSON has one number type. A whole value such as 2.0 is valid in both
    # readers, whereas Python bool is an int subclass and must be excluded.
    if (
        type(value) not in (int, float)
        or not 1 <= value <= maximum
        or int(value) != value
    ):
        raise ValueError("Expected a whole number in range.")
    return int(value)


def load_plan(bundle=None, bindings=None):
    if bundle is None:
        if bindings:
            raise ValueError("Supply --bundle with --bindings.")
        return None
    raw, data = _read(bundle)
    data = validate_bundle(data)
    local = None
    if bindings:
        _, local = _read(bindings)
        if (
            not isinstance(local, dict)
            or set(local) != {"profile", "collection", "sha256", "scenes"}
            or local["sha256"] != sha256(raw).hexdigest()
        ):
            raise ValueError("The binding must match the exact bundle file.")
        if not isinstance(local["scenes"], list) or len(local["scenes"]) != len(data["segments"]):
            raise ValueError("Expected one scene UUID per segment.")
        # Preserve exact OBS identities including any padding.
        for name in (local["profile"], local["collection"], *local["scenes"]):
            _label(name)
    return {"bundle": data, "binding": local, "sha256": sha256(raw).hexdigest()}


def validate_bundle(data):
    """Normalize an in-memory portable agenda without changing the caller's object."""
    if not isinstance(data, dict) or set(data) != {"version", "title", "segments"}:
        raise ValueError("Expected a FourCast v1 bundle.")
    rows = data["segments"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 256:
        raise ValueError("Expected 1–256 segments in a v1 bundle.")
    data = dict(data, segments=[])
    data["title"] = _label(data["title"], 80)
    data["version"] = _whole(data["version"], 1)
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"role", "label", "minutes"}:
            raise ValueError("Invalid segment fields.")
        row = dict(row)
        data["segments"].append(row)
        row["role"] = _label(row["role"], 40)
        row["label"] = _label(row["label"], 80)
        row["minutes"] = _whole(row["minutes"], 1440)
    return data
