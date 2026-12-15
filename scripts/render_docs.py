"""Build the operator guide using an isolated snapshot of docxology/template."""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = "12312ca8697d00a375b902d3e7a8867c4e3e3781"
PROJECT = "working/fourcast"


def standalone(source, target, cover):
    """Wrap the validated manuscript body for offline reading without external assets."""
    html = source.read_text()
    body = html.split("<body>", 1)[1].split("</body>", 1)[0]
    if "<script" in body or "<math " in body or 'class="math ' in body:
        raise ValueError("Review standalone rendering before adding scripts or math.")
    image = base64.b64encode(cover.read_bytes()).decode("ascii")
    body = body.replace(
        "</header>",
        '<img alt="FourCast rehearsal, showing the agenda alongside Preview and Program" src="data:image/png;base64,'
        + image
        + '"></header>',
        1,
    )
    css = (ROOT / "docs" / "reader.css").read_text()
    header = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>FourCast · Operator field guide</title><style>"""
    target.write_text(
        header + css + "</style></head><body>" + body + "</body></html>",
        encoding="utf-8",
    )


def worked_examples():
    """Derive the agenda intervals from the shipped plan and the crop from its edges."""
    bundle = ROOT / "src/fourcast/static/examples/review.json"
    rows = json.loads(bundle.read_text())["segments"]
    if [r["role"] for r in rows] != [
        "Opening",
        "Slides",
        "Slides",
        "Holding",
        "Slides",
        "Slides",
        "Discussion",
        "Closing",
    ]:
        raise ValueError("Recheck the episode timeline after changing the sample.")
    clock = 0
    intervals = []
    for indices in [(0,), (1, 2), (3,), (4, 5), (6,), (7,)]:
        minutes = sum(rows[i]["minutes"] for i in indices)
        intervals.append(dict(start=clock, minutes=minutes, end=clock + minutes))
        clock += minutes
    width, height = 1920, 1080
    x, y = width // 12, height // 12
    right, bottom = width - x, height - y
    crop = dict(
        width=width,
        height=height,
        left=x,
        top=y,
        right=right,
        bottom=bottom,
        kept_width=right - x,
        kept_height=bottom - y,
    )
    return dict(
        agenda=intervals,
        crop=crop,
        source_digest=hashlib.sha256(bundle.read_bytes()).hexdigest(),
    )


def render(template, destination, python):
    if destination.exists():
        raise FileExistsError(
            "Use a fresh output directory to preserve the previous build."
        )
    if not python.is_file():
        raise FileNotFoundError(
            "Prepare the template virtual environment or pass --python."
        )
    with tempfile.TemporaryDirectory(prefix="fourcast-manual-") as temp:
        base = Path(temp)
        archive = base / "engine.tar"
        subprocess.run(
            [
                "git",
                "-C",
                str(template),
                "archive",
                "-o",
                str(archive),
                TEMPLATE,
                "infrastructure",
                "scripts",
                "pyproject.toml",
                "uv.lock",
                "README.md",
                "run.sh",
            ],
            check=True,
        )
        with tarfile.open(archive) as tar:
            tar.extractall(base, filter="data")
        project = base / "projects" / PROJECT
        source = ROOT / "docs" / "manuscript"
        manual = project / "docs" / "manuscript"
        manual.mkdir(parents=True)
        manifest = {}
        for path in [
            *sorted(source.glob("[0-9][0-9]_*.md")),
            source / "config.yaml",
            source / "preamble.md",
            ROOT / "docs" / "reader.css",
            source / "references.bib",
            ROOT / "docs" / "fourcast.png",
            ROOT / "README.md",
            ROOT / "pyproject.toml",
        ]:
            relative = path.relative_to(ROOT)
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                raise ValueError(f"Unexpected source path {relative}")
            shutil.copyfile(path, project / relative)
            manifest[str(relative)] = hashlib.sha256(path.read_bytes()).hexdigest()

        data = project / "data"
        data.mkdir()
        facts = worked_examples()
        (data / "worked_examples.json").write_text(json.dumps(facts, indent=2))
        manifest["src/fourcast/static/examples/review.json"] = facts["source_digest"]
        figures = project / "output" / "figures"
        figures.mkdir(parents=True)
        shutil.copyfile(project / "docs" / "fourcast.png", figures / "fourcast.png")
        epoch = subprocess.check_output(
            ["git", "-C", str(template), "show", "-s", "--format=%ct", TEMPLATE],
            text=True,
        ).strip()
        env = dict(
            os.environ,
            SOURCE_DATE_EPOCH=os.getenv("SOURCE_DATE_EPOCH", epoch),
            PYTHONPATH=str(base),
            PYTHONDONTWRITEBYTECODE="1",
            PATH=str(python.parent) + os.pathsep + os.environ["PATH"],
        )

        def run(*args):
            subprocess.run([str(python), "-B", *args], cwd=base, env=env, check=True)

        run(
            "-m",
            "infrastructure.validation.cli",
            "markdown",
            str(manual.relative_to(base)),
        )
        run(
            "scripts/pipeline/stage_03_render.py",
            "--project",
            PROJECT,
            "--skip-manuscript-hydration",
        )
        run("scripts/pipeline/stage_04_validate.py", "--project", PROJECT)
        output = project / "output"
        reports = output / "reports"
        report = json.loads((reports / "validation_report.json").read_text())
        if not report["summary"]["all_passed"]:
            raise RuntimeError("Template validation failed.")
        (pdf,) = output.rglob("fourcast_combined.pdf")
        website = output / "web"
        if not (website / "index.html").is_file():
            raise FileNotFoundError("Missing HTML entry point.")
        destination.mkdir(parents=True)
        shutil.copyfile(pdf, destination / "FourCast.pdf")
        shutil.copytree(website, destination / "web")
        standalone(
            website / "index.html",
            destination / "FourCast.html",
            project / "docs" / "fourcast.png",
        )
        evidence = destination / "reports"
        evidence.mkdir()
        shutil.copyfile(
            data / "worked_examples.json", evidence / "worked_examples.json"
        )
        for name in (
            "validation_report",
            "manuscript_composition",
            "rendered_provenance",
        ):
            shutil.copyfile(reports / f"{name}.json", evidence / f"{name}.json")
        (evidence / "inputs.json").write_text(
            json.dumps({"template": TEMPLATE, "files": manifest}, indent=2)
        )
        print(f"Verified manual written to {destination}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--template",
        type=Path,
        required=True,
        help="Trusted template repository with the pinned commit",
    )
    cli.add_argument("--python", type=Path, help="Prepared template Python executable")
    cli.add_argument("--dest", type=Path, default=ROOT / "build" / "manual")
    args = cli.parse_args()
    python = args.python or args.template / ".venv" / "bin" / "python"
    render(args.template.absolute(), args.dest.absolute(), python.absolute())


if __name__ == "__main__":
    main()
