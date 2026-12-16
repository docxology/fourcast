"""Pair a Monitor export with its original agenda after checking every row."""
import argparse
import json
import os
from pathlib import Path

from .launch import load_plan
from .lesson import load_lesson


def pair(agenda, pack, exported, bindings):
    """Accept only a verified local export differing in role aliases or formatting."""
    original = load_plan(agenda)
    copy = load_plan(exported, bindings)
    lesson = load_lesson(pack, original)
    def signature(bundle):
        return bundle["title"], [(row["label"], row["minutes"]) for row in bundle["segments"]]
    if signature(original["bundle"]) != signature(copy["bundle"]):
        raise ValueError("Title, cue order, labels or timings changed.")
    new = {**copy["binding"], "sha256": original["sha256"]}
    lesson.native_scene(new)
    return new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("agenda", "pack", "export", "bindings", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    try:
        data = pair(args.agenda, args.pack, args.export, args.bindings)
        content = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        with open(args.out, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as target:
            target.write(content)
    except (ValueError, OSError, RecursionError):
        parser.error("Check both agendas, the original pack, the exported map and a unique lesson scene. Use a new output path.")


if __name__ == "__main__":
    main()
