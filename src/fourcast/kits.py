"""Read-only, packaged stream examples. Imported agendas cannot extend this catalog."""
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from .briefing import brief_page, handoffs
from .launch import load_plan
from . import institute_review, year

ROOT = Path(__file__).parent
SERIES = tuple(f"daf-{n:02}" for n in range(1, 10))
INSTITUTE_SCREENING = "aii-screening"
EXAMPLES = (
    "interview", "roundtable", "review", "synthobs", "lightning", "demo", "workshop",
    "synthobs-current", year.SHOW, *SERIES, institute_review.SHOW, INSTITUTE_SCREENING,
)
SOLAR = {
    "Solar title": "opening.jpg",
    "Solar wind": "wind.jpg",
    "Gateway": "phase.jpg",
    "Solar standby": "standby.jpg",
}
MEDIA = ROOT / "solar"


def example_path(name):
    if name not in EXAMPLES:
        raise ValueError("Choose a built-in example")
    return ROOT / "static" / "examples" / (name + ".json")


@lru_cache(maxsize=1)
def solar_kit():
    """Build the same data-only ZIP in the dashboard and at the command line."""
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        names = [*SOLAR.values(), "lower.png", "measurements.json", "README.md", "LICENSE-SynthOBS.txt"]
        for path in [example_path("synthobs"), *(MEDIA / name for name in names)]:
            archive.writestr(ZipInfo("SynthOBS/" + path.name), path.read_bytes())
    return output.getvalue()


def timeline(bundle):
    """Derive one clock for CLI, browser catalog, run sheets and MCP."""
    rows = []
    minutes = 0
    for row in bundle["segments"]:
        rows.append(dict(row, startMinute=minutes))
        minutes += row["minutes"]
    return dict(title=bundle["title"], minutes=minutes, count=len(rows),
                roles=list(dict.fromkeys(r["role"] for r in rows)), segments=rows)


def show_plan(name):
    return timeline(load_plan(example_path(name))["bundle"])


def catalog():
    entries = []
    for name in EXAMPLES:
        plan = show_plan(name)
        del plan["segments"]
        group = "Shows"
        if name in SERIES or name == year.SHOW:
            group = "DAF ReviewStream 2026"
        elif name in (institute_review.SHOW, INSTITUTE_SCREENING):
            group = institute_review.GROUP
            if name == institute_review.SHOW:
                plan["recordings"] = len(institute_review.edition()["recordings"])
        entries.append(dict(id=name, group=group, **plan))
    return entries


def review_sources(name):
    if name == year.SHOW:
        return year.bibliography(year.edition())
    if name not in SERIES:
        raise ValueError("Choose a ReviewStream episode")
    data = json.loads((ROOT / "reviewstream.json").read_bytes())
    data["entries"] = [row for row in data["entries"] if row["episode"] == name]
    return data


def run_sheet(name):
    plan = show_plan(name)
    lines = [plan["title"], f'{plan["minutes"]} minutes · {plan["count"]} cues', "",
             "Start   Length   Role / host cue"]
    for row in plan["segments"]:
        hour, minute = divmod(row["startMinute"], 60)
        lines.append(f'{hour:02}:{minute:02}   {row["minutes"]:3} min  {row["role"]} / {row["label"]}')
    lines += ["", "Load the JSON in Bundles. Cue selects Preview. Check the picture before taking.",
              "Repeated roles may share a scene. Inspect the mapping and read each title."]
    if name == "synthobs-current":
        lines += ["Read CURRENT.md before connecting OBS. Rehearsal uses replay pictures.",
                  "On HOLD or WAITING cue local standby. Verify UTC before returning."]
    if name == year.SHOW:
        lines += ["Open host.html for timed paper cues. Keep host notes off the captured display.",
                  "The separate audience view is available from Bundles or --export-review."]
    if name == institute_review.SHOW:
        lines += ["Open host-guide.html for representative recordings and prompts.",
                  "Use the clean cue slates for OBS. Share watch-list.html with viewers."]
    if name == INSTITUTE_SCREENING:
        lines += ["Open lecture-guide.html for the module scripts and their sources.",
                  "Planned slots round to whole minutes. Review the actual film chapter timings.",
                  "Load one verified module at a time in Media, or stage each film in its own OBS scene."]
    if name in SERIES:
        lines += ["Match each catalog number to sources.json. Confirm versions and dates before presenting."]
    return "\n".join(lines) + "\n"


@lru_cache(maxsize=1)
def institute_kit():
    """Serve identical public companion assets from the bundle and the desk."""
    files = institute_review.kit_files(show_plan(institute_review.SHOW))
    files["README.md"] = (ROOT / "institute-2026.md").read_bytes()
    return files


@lru_cache(maxsize=1)
def institute_lecture_kit():
    """Return source and cue material for the narrated edition."""
    from . import institute_lecture

    files = dict(institute_lecture.kit_files())
    files[f"{INSTITUTE_SCREENING}.json"] = example_path(INSTITUTE_SCREENING).read_bytes()
    return files


@lru_cache(maxsize=2)
def library_zip(name=None):
    """Deterministic, public, inert files only. Never inspect the active show."""
    if name is not None and name not in EXAMPLES:
        raise ValueError("Unknown example")
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        def add(path, data):
            archive.writestr(ZipInfo("FourCast/" + path), data)
        add("README.md", (ROOT / "fork.md").read_bytes())
        add("LICENSE", (ROOT / "LICENSE").read_bytes())
        for key in (EXAMPLES if name is None else (name,)):
            add(f"{key}/{key}.json", example_path(key).read_bytes())
            add(f"{key}/run-sheet.txt", run_sheet(key))
            add(f"{key}/rehearsal.html", brief_page(handoffs(show_plan(key))))
            if key == year.SHOW:
                book = year.edition()
                add(f"{key}/host.html", year.reader(book))
                add(f"{key}/moderator.md", (ROOT / "moderator.md").read_bytes())
                add(f"{key}/reading-list.html", year.reading_list(book))
                add(f"{key}/stream-title.txt", year.TITLE + "\n")
                add(f"{key}/stream-description.txt", year.description(book))
                add(f"{key}/sources.json", json.dumps(year.bibliography(book), ensure_ascii=False, indent=2))
            if key in (institute_review.SHOW, INSTITUTE_SCREENING):
                common = institute_kit()
                companion = institute_lecture_kit()
                if key == INSTITUTE_SCREENING:
                    common = {filename: common[filename] for filename in
                              ("README.md", "watch-list.html", "recordings.json", "cue-slates.html",
                               "host-guide.html")}
                    common[f"{institute_review.SHOW}.json"] = example_path(institute_review.SHOW).read_bytes()
                for filename, content in {**common, **companion}.items():
                    if filename != f"{key}.json":
                        add(f"{key}/{filename}", content)
            if key in SERIES:
                add(f"{key}/sources.json", json.dumps(review_sources(key), ensure_ascii=False, indent=2))
            if key == "synthobs-current":
                add(f"{key}/CURRENT.md", (MEDIA / "CURRENT.md").read_bytes())
            if key == "synthobs":
                with ZipFile(BytesIO(solar_kit())) as solar:
                    for item in solar.namelist():
                        if item.endswith("/synthobs.json"):
                            continue
                        add("synthobs/" + item.split("/")[-1], solar.read(item))
    return buf.getvalue()
