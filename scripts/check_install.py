"""Smoke-test an installed wheel outside the source tree. No OBS connection."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import fourcast


def main():
    root = Path(fourcast.__file__).resolve().parent
    if root == Path(__file__).resolve().parents[1] / "src/fourcast":
        raise SystemExit("Install the wheel into a fresh environment and run python -I scripts/check_install.py.")
    for module in ("desk.js", "review.js", "handoff.mjs", "levels.mjs", "rundown.js", "index.html", "desk.css"):
        assert (root / "static" / module).stat().st_size
    with TemporaryDirectory() as tmp:
        def run(*args):
            return subprocess.check_output([sys.executable, "-IB", "-m", "fourcast", *args], cwd=tmp)

        catalog = json.loads(run("--list-examples"))
        assert len({show["id"] for show in catalog}) == len(catalog) == 18
        run("--example", "review-2026", "--export-review", "presenter.html")
        deck = (Path(tmp) / "presenter.html").read_text(encoding="utf-8")
        assert "Light for a lost ant" in deck and 'src="/year.js"' not in deck
        assert "/review-step" not in deck and "X-Review-Key" not in deck
        run("--export-library", "shows.zip")
        with ZipFile(Path(tmp) / "shows.zip") as archive:
            assert archive.testzip() is None
            for entry in catalog:
                key = entry["id"]
                info = json.loads(run("--example", key, "--check", "--at", "00:00:00"))
                assert info["position"]["currentCue"]["number"] == 1
                assert info["minutes"] == entry["minutes"]
                assert info["handoffs"]["basis"] == "role"
                run("--example", key, "--export-brief", key + ".html")
                assert (Path(tmp) / (key + ".html")).read_text(encoding="utf-8") == archive.read(
                    f"FourCast/{key}/rehearsal.html").decode()
    print("PASS installed wheel, 18 offline schedules, briefs, and library ZIP")


if __name__ == "__main__":
    main()
