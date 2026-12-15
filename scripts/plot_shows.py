"""Draw the manuscript's two quantitative SVGs directly from the public examples."""
from datetime import datetime
from html import escape
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/fourcast"
FIGURES = ROOT / "docs/manuscript/figures"
INK = "#17252c"
GREY = "#485862"
RED = "#b23825"
TEAL = "#126c70"


def text(x, y, label, size=22, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(label))}</text>')


def line(x1, y1, x2, y2, color="#ced4d4", width=1):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>'


def diagram(title, description, parts, height):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{height}" viewBox="0 0 1080 {height}" role="img">',
        f"<title>{escape(title)}</title>", f"<desc>{escape(description)}</desc>",
        '<rect width="100%" height="100%" fill="#faf9f6"/>', *parts, "</svg>", ""
    ])


def wind():
    rows = json.loads((SOURCE / "solar/measurements.json").read_text())
    dates = [datetime.fromisoformat(row["time_tag"]) for row in rows if row["active"]]
    values = [row["proton_speed"] for row in rows]
    if len(dates) != 61 or any((b-a).total_seconds() != 60 for a,b in zip(dates,dates[1:])):
        raise ValueError("Review replay coverage before regenerating the chart")
    if not 410 <= min(values) <= max(values) <= 450:
        raise ValueError("Update the chart scale")
    peak = values.index(max(values))
    mid = median(values)
    x = lambda i: 105 + 15*i
    y = lambda v: round(410 - (v-410)*7, 1)
    items = [text(34,45,"01    /    ARCHIVED OBSERVATIONS",20,TEAL,700),
             text(1045,45,"15 DEC 2026    ·    UTC",20,GREY,400,"end"),
             text(34,91,"Solar wind proton speed",34,INK,700),
             text(1045,91,"km/s",25,GREY,400,"end")]
    for value in range(410,451,10):
        items.extend([text(85,y(value)+7,value,22,GREY,400,"end"),line(x(0),y(value),x(60),y(value))])
    for i in range(0,61,10):
        items.append(text(x(i),445,dates[i].strftime("%H:%M"),21,GREY,400,"middle"))
    points = " ".join(f"{x(i)},{y(v)}" for i,v in enumerate(values))
    items.extend([f'<path d="M105 {y(mid)} H1005" stroke="{RED}" stroke-dasharray="8 6" stroke-width="2"/>',
                  f'<polyline points="{points}" stroke="{TEAL}" stroke-width="4" fill="none" stroke-linejoin="round"/>'])
    for i in [0,peak,60]:
        items.append(f'<circle cx="{x(i)}" cy="{y(values[i])}" r="7" fill="{INK}" stroke="white" stroke-width="2"/>')
    items.extend([line(34,469,1046,469),text(34,509,f"Peak   {values[peak]:.1f}   /   {dates[peak]:%H:%M}",23,INK,700),
                  text(448,509,f"Median   {mid:.1f}",23,RED,700),text(1045,509,f"Last   {values[-1]:.1f}   /   {dates[-1]:%H:%M}",23,INK,700,"end")])
    return diagram("One hour of recorded solar wind speed.",
                   f"The trace joins 61 one-minute observations. It rises from {values[0]} to a peak of {max(values)} km/s at {dates[peak]:%H:%M} UTC. The dashed line marks the median at {mid}. The last sample is {values[-1]} km/s.",
                   items,540)


def shows():
    examples = [("lightning","Lightning talk"),("demo","Product demo"),("synthobs","Solar wind"),
                ("workshop","Workshop"),("roundtable","Roundtable"),("interview","Interview"),
                ("review","Grouped review"),("daf-01","DAF episode 01")]
    items = [text(32,46,"02    /    RUNNING ORDERS",20,TEAL,700),
             text(1045,46,"ELAPSED MINUTES",20,GREY,400,"end"),
             text(32,95,"Same time budget, different cue counts",34,INK,700)]
    for minute in range(0,81,20):
        pos = 240 + 8*minute
        items += [text(pos,142,minute,21,GREY,400,"middle"),line(pos,156,pos,628)]
    for i,(key,label) in enumerate(examples):
        rows = json.loads((SOURCE / f"static/examples/{key}.json").read_text())["segments"]
        y = 174+i*57
        items.append(text(32,y+23,label,23,INK,600))
        start = 0
        for j,row in enumerate(rows):
            width = row["minutes"]*8
            color = (TEAL if i<6 else RED) if j%2==0 else INK
            items.append(f'<rect x="{240+start*8}" y="{y}" width="{width-1}" height="30" fill="{color}"/>')
            start += row["minutes"]
        items.append(text(1046,y+23,f"{start} m / {len(rows)} cues",20,GREY,500,"end"))
    items += [line(32,640,1046,640),text(32,678,"Each boundary marks a planned cue. Repeated scene roles keep their own time slots.",22,GREY)]
    return diagram("Running time and cue count in eight FourCast agendas.",
                   "The plans last five, ten, eighteen, twenty, thirty-seven, thirty-nine, eighty and eighty minutes. The last two both last eighty minutes. The grouped review has eight cues and the DAF episode has eighteen.",items,708)


if __name__ == "__main__":
    for filename, draw in (("wind.svg",wind),("shows.svg",shows)):
        (FIGURES/filename).write_text(draw(),encoding="utf-8")
