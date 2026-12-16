"""Draw opening plates, the paper sequence and formal comparisons. Requires only the standard library."""

import argparse
from html import escape
import json
from pathlib import Path
from itertools import groupby

if __package__:
    from .observables import channel_table, design_cells, disagreement_checks, receiver_cases
else:
    from observables import channel_table, design_cells, disagreement_checks, receiver_cases


MANUAL = Path(__file__).resolve().parents[1] / "docs" / "manuscript"
FIGURES = MANUAL / "figures"
INK, TEXT, LINE, PAPER = "#15181e", "#424b55", "#c6cdd0", "#f1f3f3"
RED, TEAL, WHITE = "#ac2d21", "#006855", "#ffffff"
MINT, BLUSH = "#ddf2ea", "#fce8e4"
WIDTH, HEIGHT = 1080, 1060


class Plate:
    """Keep geometry in viewBox units for the print and browser renderers."""

    def __init__(self, meta, index, subject, context, height=HEIGHT):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(meta["alt_text"])}</title>',
            f'<desc id="desc">{escape(meta["long_description"])}</desc>',
        ]
        self.box(0, 0, WIDTH, height, WHITE)
        self.box(0, 0, WIDTH, 80, INK)
        self.box(0, 0, 86, 80, RED)
        self.text(43, 52, str(index).zfill(2), 32, WHITE, True, "middle")
        self.text(116, 51, subject, 30, WHITE, True)
        self.text(1054, 50, context, 24, "#e9e9ed", False, "end")

    def box(self, x, y, w, h, color):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def text(self, x, y, label, size=26, color=INK, bold=False, align="start", mono=False):
        family = "DejaVu Sans Mono,monospace" if mono else "Arial,Helvetica,sans-serif"
        weight = 700 if bold else 400
        self.items.append(
            f'<text x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" '
            f'font-size="{size}" text-anchor="{align}" fill="{color}">{escape(label)}</text>'
        )

    def line(self, x, y, x2, y2, color=LINE, weight=2, dash="none"):
        self.items.append(
            f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{weight}" stroke-dasharray="{dash}"/>'
        )

    def arrow(self, x, y, dest, color=INK, reply=False):
        end = dest + (16 if dest < x else -16)
        self.line(x, y, end, y, color, 3, "9 6" if reply else "none")
        self.items.append(
            f'<path d="M{dest},{y} L{end},{y-9} L{end},{y+9}Z" fill="{color}"/>'
        )

    def finish(self):
        return "\n".join([*self.items, "</svg>", ""])


def card(p, x, y, scene, role):
    """Use the same miniature title card wherever a composition recurs."""
    p.box(x, y, 336, 170, INK)
    p.box(x, y, 336, 7, role)
    if scene == "Opening":
        for i, h in enumerate((40, 66, 94, 54, 77, 105)):
            p.box(x + 30 + i * 12, y + 138 - h, 6, h, "#ff7360")
        p.text(x + 301, y + 82, "Review", 42, WHITE, True, "end")
        p.text(x + 301, y + 126, "2026", 40, WHITE, False, "end")
    elif scene == "Holding":
        for dx in (36, 64):
            p.box(x + dx, y + 58, 16, 66, "#9fcac3")
        p.text(x + 112, y + 102, "Stand by", 40, WHITE, True)
    else:
        p.box(x + 15, y + 20, 306, 136, "#faf6ef")
        p.box(x + 32, y + 38, 43, 6, RED)
        p.text(x + 32, y + 85, "Paper 233", 38, INK, True)
        p.text(x + 32, y + 124, "Blakean Entomology", 25, TEXT)


def workflow(meta):
    p = Plate(meta, 1, "ReviewStream", "Studio Mode   /   simulated swap")
    for x, name, color in [(12, "OPERATOR", TEXT), (364, "PREVIEW", TEAL), (732, "PROGRAM", RED)]:
        p.text(x, 136, name, 24, color, True)
    rows = [
        ("Select", "Highlight paper 233.", "Both scenes stay put.", "Holding", "Opening"),
        ("Cue", "Queue Slides.", "Read the title.", "Slides", "Opening"),
        ("Take", "Cut once.", "Check both pictures.", "Opening", "Slides"),
    ]
    for i, (act, line1, line2, preview, program) in enumerate(rows):
        y = 163 + i * 240
        p.line(0, y-11, WIDTH, y-11)
        p.text(12, y + 68, act, 47, INK, True)
        p.text(12, y + 117, line1, 27)
        p.text(12, y + 154, line2, 27, TEXT)
        for x, name, color in [(364, preview, TEAL), (732, program, RED)]:
            card(p, x, y, name, color)
            p.text(x, y + 205, name, 26, color, True)
    p.box(0, 884, WIDTH, 176, PAPER)
    p.box(0, 884, 8, 176, RED)
    p.text(32, 934, "Next paper, same scene", 32, INK, True)
    p.text(32, 983, "To move from 233 to 196, advance the document. A second cut", 28)
    p.text(32, 1022, "would bring Opening back. Inspect the title inside the frame.", 28)
    return p.finish()


def interfaces(meta):
    p = Plate(meta, 2, "A successful cut", "Selected calls   /   time runs down")
    for x, name, sub in [(104, "Browser", "Operator"), (515, "Bridge", "Python"), (974, "OBS", "Studio Mode")]:
        p.text(x, 141, name, 34, INK, True, "middle")
        p.text(x, 178, sub, 23, TEXT, False, "middle")
        p.line(x, 202, x, 842, LINE, 3)
    # In each exchange show selected calls and the information used next.
    steps = [
        (INK, "POST /state", "GetSceneList", "Opening  /  Holding", "Guard + ticket"),
        (TEAL, "POST /action   ·   cue", "SetCurrentPreviewScene", "Preview reads Slides", "Updated guard + ticket"),
        (RED, "POST /action   ·   take", "TriggerStudioModeTransition", "Program reads Slides", "Refreshed scene pair"),
    ]
    for i, (color, request, method, readback, result) in enumerate(steps):
        y = 235 + i * 215
        p.box(507, y + 7, 16, 158, color)
        p.box(966, y + 46, 16, 77, color)
        p.text(303, y, request, 26, color, True, "middle")
        p.arrow(104, y + 13, 507, color)
        p.text(743, y + 40, method, 23, color, True, "middle")
        p.arrow(523, y + 53, 966, color)
        p.text(743, y + 103, readback, 25, TEXT, False, "middle")
        p.arrow(966, y + 116, 523, color, True)
        p.text(303, y + 146, result, 25, TEXT, False, "middle")
        p.arrow(507, y + 159, 105, color, True)
    p.box(0, 869, WIDTH, 191, PAPER)
    p.text(26, 917, "Audio samples follow another path", 32, INK, True)
    p.text(26, 970, "Browser", 26, INK, True)
    p.text(515, 970, "Meter cache", 26, INK, True, "middle")
    p.text(1052, 970, "OBS", 26, INK, True, "end")
    p.arrow(410, 960, 167, TEAL)
    p.arrow(959, 960, 620, TEAL)
    p.text(289, 1016, "/meters", 24, TEAL, False, "middle", True)
    p.text(788, 1016, "InputVolumeMeters", 24, TEAL, False, "middle", True)
    return p.finish()


def recovery(meta):
    rows = json.loads((MANUAL / "recovery.json").read_text())
    data = {(r["case"], r["policy"]): r for r in rows}
    if len(data) != 6 or len(rows) != 6 or any(r["http"][0] != 503 for r in rows):
        raise ValueError("Revisit the two-fault comparison")
    p = Plate(meta, 3, "After HTTP 503", "Six trials   /   target scene: Holding")
    p.text(0, 143, "Program starts on Opening. Holding waits in Preview.", 32, INK, True)
    p.text(0, 189, "Each column follows the same Cut request through a different fault.", 27, TEXT)
    for i, case in enumerate(["dispatch_failure", "refresh_failure"]):
        x = 352 + i * 372
        label = ["Dispatch fails", "Refresh fails"][i]
        p.box(x, 237, 356, 79, INK)
        p.text(x + 178, 286, label, 30, WHITE, True, "middle")
        for j, event in enumerate([["No cut", "HTTP 503"], ["One cut", "HTTP 503"]][i]):
            p.text(x + 178, 366 + 47*j, event, 28, RED if j else INK, True, "middle")
        p.box(x, 443, 356, 103, PAPER)
        seen = data[case, "replay"]
        for k, key in enumerate(["observed_program", "observed_preview"]):
            p.text(x + 178, 484 + k*41, seen[key], 28, INK, not k, "middle")
        for n, policy in enumerate(["replay", "fresh", "conditional"]):
            row = data[case, policy]
            y = 652 + n * 111
            match = row["program"] == "Holding"
            p.box(x, y, 356, 101, MINT if match else BLUSH)
            p.text(x + 178, y + 41, row["program"], 30, TEAL if match else RED, True, "middle")
            count = row["triggers"]
            status = str(row["http"][1]) if len(row["http"]) == 2 else "No retry"
            detail = f"{count} {'cut' if count == 1 else 'cuts'}   /   {status}"
            p.text(x + 178, y + 80, detail, 24, INK, False, "middle")
    for y, label in [(287, "FAULT"), (366, "First attempt"), (413, "Reply"), (484, "Program"), (525, "Preview")]:
        p.text(6, y, label, 26, TEXT, y in (287, 484))
    p.line(0, 585, WIDTH, 585)
    p.text(6, 627, "NEXT DECISION", 24, INK, True)
    p.text(352, 627, "FINAL PROGRAM   /   TOTAL CUTS   /   SECOND REPLY", 23, TEXT, True)
    for i, (label, sub) in enumerate([("Replay", "Reuse old ticket"), ("Cut again", "Use fresh ticket"), ("Check first", "Cut only if needed")]):
        p.text(6, 694 + 111*i, label, 30, INK, True)
        p.text(6, 732 + 111*i, sub, 25, TEXT)
    p.text(6, 1035, "Only the last row ends on Holding with one cut in both cases.", 28, INK, True)
    return p.finish()


def paper_blocks():
    """Group only adjacent Slides cues within each public episode."""
    examples = MANUAL.parents[1] / "src/fourcast/static/examples"
    schedules = {}
    for filename in sorted(examples.glob("daf-*.json")):
        rows = json.loads(filename.read_text())["segments"]
        groups = groupby(rows, key=lambda row: row["role"])
        schedules[filename.stem] = [list(group) for role, group in groups if role == "Slides"]
    return schedules


def boundaries(meta):
    schedules = paper_blocks()
    if len(schedules) != 9 or any([len(g) for g in groups] != [7, 7]
                                 for groups in schedules.values()):
        raise ValueError("Recalculate paper boundaries for the changed episode plans.")
    blocks = schedules["daf-01"]
    p = Plate(meta, "01", "DAF ReviewStream", "Catalog numbers   /   two blocks", height=405)
    for i, group in enumerate(blocks):
        y = 114 + i * 98
        p.text(10, y + 44, ["After opening", "After break"][i], 27, INK, True)
        for j, row in enumerate(group):
            x = 225 + j * 123
            number = row["label"].removeprefix("Deep dive · ").split(" · ")[0]
            p.box(x, y, 110, 69, RED if j == 0 else MINT)
            p.text(x + 55, y + 46, str(int(number)), 33, WHITE if j == 0 else TEAL, True, "middle")
    p.line(0, 314, WIDTH, 314)
    for x, fill, label in [(10, RED, "First Slides cue in block"), (490, MINT, "Slides follows Slides")]:
        p.box(x, 348, 36, 31, fill)
        p.text(x + 49, 374, label, 28, INK)
    return p.finish()


def evidence(meta):
    """Group the four design cells by progressively finer observations."""
    cells = design_cells(json.loads((MANUAL / "intervention.json").read_text()))
    cells.sort(key=lambda row: (row["fault"], row["timing"] != "before_read"))
    channels = channel_table(cells)
    plate = Plate(meta, 3, "What one read reveals", "Experiment 3   /   before retry", height=514)
    for x, label in [(24, "Fault"), (212, "Cue"), (406, "Status"), (618, "Program"), (871, "Preview")]:
        plate.text(x, 129, label, 26, TEXT, True)
    for i, row in enumerate(cells):
        y = 147 + 72*i
        plate.box(0, y, 361, 67, PAPER)
        plate.text(24, y+43, row["fault"].split("_")[0].title(), 26, INK, True)
        plate.text(212, y+43, row["timing"].split("_")[0].title(), 26, TEXT)
    for key, x, w, fields in [
        ("status", 373, 149, ("status",)),
        ("program", 534, 243, ("program",)),
        ("pair", 789, 291, ("program", "preview")),
    ]:
        index = 0
        for group, rows in groupby(cells, lambda row: tuple(row[k] for k in fields)):
            members = list(rows)
            y, h = 147 + 72*index, 72*len(members)-5
            active = key == "pair" and members[0]["eligible"]
            plate.box(x, y, w, h, TEAL if active else (INK if key == "status" else MINT if key == "program" else PAPER))
            color = WHITE if active or key == "status" else INK
            plate.text(x+w/2, y+h/2+10, str(group[-1]), 29, color, True, "middle")
            index += len(members)
        bits = channels[key]["information_bits"]
        unit = "bit" if bits == 1 else "bits"
        plate.text(x+w/2, 485, f"{bits:g} {unit}", 27, RED, True, "middle")
    plate.text(24, 485, "Information to this point", 24, TEXT)
    return plate.finish()


def disagreement(meta):
    """Plot the covariance interval and variance floor for the three worked examples."""
    p = Plate(meta, 4, "Which reports can coexist?", "Synthetic judgments", height=526)
    left, scale = 375, 660
    p.text(30, 133, "First yes rates", 25, TEXT, True)
    for i in range(5):
        x = left + i*scale/4
        p.line(x, 148, x, 417, LINE)
        p.text(x, 132, f"{i/4:g}", 25, TEXT, False, "middle")
    for i, case in enumerate(disagreement_checks()):
        y = 193 + i*88
        d = case["disagreement"]
        p.text(30, y+8, f'A {case["a"]:.2f}     B {case["b"]:.2f}', 27, INK, True)
        low, high = case["lower"], case["upper"]
        p.line(left, y, left+scale, y, LINE, 2)
        p.line(left+low*scale, y, left+high*scale, y, TEAL, 17)
        floor = left + case["variance_floor"]*scale
        p.line(floor, y-22, floor, y+22, INK, 4)
        x = left + d*scale
        p.items.append(f'<circle cx="{x}" cy="{y}" r="12" fill="{RED}" stroke="white" stroke-width="3"/>')
        p.text(x, y-22, f"{d:.2f}", 24, RED, True, "middle")
    p.line(0, 440, WIDTH, 440)
    p.line(30, 483, 86, 483, TEAL, 16)
    p.text(102, 491, "Covariance interval", 25, INK)
    p.line(427, 463, 427, 502, INK, 4)
    p.text(447, 491, "Variance floor", 25, INK)
    p.items.append(f'<circle cx="748" cy="483" r="11" fill="{RED}"/>')
    p.text(772, 491, "Disagreement", 25, INK)
    return p.finish()


def participation(meta):
    """A common time axis and separate bars for visual and caption availability."""
    plate = Plate(meta, 5, "Time to answer", "Receiver clock   /   hypothetical", height=445)
    x = lambda t: 212 + 78*(t-54)
    cases = receiver_cases()
    for t in range(54, 64):
        plate.line(x(t), 143, x(t), 407)
        plate.text(x(t), 132, str(t), 22, TEXT, False, "middle")
    plate.text(23, 132, "Seconds", 22, TEXT)
    for letter, case, y in zip("ABC", cases, (165, 253, 341), strict=True):
        plate.text(22, y+36, letter, 28, INK, True)
        for label, key, offset, color in (("Picture", "visual", 0, INK), ("Caption", "caption", 31, TEAL)):
            start, end = case[key]
            plate.text(74, y+offset+20, label, 21, TEXT)
            plate.box(x(start), y+offset, x(end)-x(start), 22, color)
        joint = case["joint_seconds"]
        start = max(case["visual"][0], case["caption"][0])
        if joint:
            plate.box(x(start), y, x(start+joint)-x(start), 53, RED)
        plate.text(1045, y+36, f"{joint} s", 27, RED if joint else INK, True, "end")
    plate.text(1045, 132, "Joint", 21, INK, True, "end")
    for label, key in (("Speech ends", "spoken"), ("Send by", "deadline")):
        t = cases[0][key]
        plate.line(x(t), 143, x(t), 405, INK, 3, "5 5")
        plate.text(x(t), 432, label, 21, INK, True, "middle")
    return plate.finish()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Detect stale diagrams without writing")
    args = cli.parse_args()
    registry = json.loads((FIGURES / "figure_registry.json").read_text())
    for draw in (workflow, interfaces, recovery, boundaries, evidence, disagreement, participation):
        entry = registry["fig:" + draw.__name__]
        path = FIGURES / entry["filename"]
        svg = draw(entry)
        if args.check:
            if svg != path.read_text():
                raise SystemExit(f"Regenerate {path.name}")
        else:
            path.write_text(svg)


if __name__ == "__main__":
    main()
