"""Read-only, packaged stream examples. Imported agendas cannot extend this catalog."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).parent
EXAMPLES = ("interview", "roundtable", "review", "synthobs")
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
