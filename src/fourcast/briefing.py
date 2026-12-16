"""Private, offline handoff sheets for rehearsal and printing."""

from html import escape
import re

LABELS = {
    "start": "Check opening",
    "same_role": "Same role",
    "new_role": "Role changes",
    "same_scene": "Same scene",
    "new_scene": "Scene changes",
}
CHECKS = {
    "start": "Confirm the first picture and sound in OBS.",
    "same_role": "Check the binding and the next title before changing the source.",
    "new_role": "Identify the intended picture in Preview before taking.",
    "same_scene": "Inspect the source itself. Edits may change Program immediately.",
    "new_scene": "Read the title in Preview and verify Program after the transition.",
}


def handoffs(plan, binding=None):
    """Compare adjacent planned entries. Never copy scene identifiers into the report."""
    scenes = None if binding is None else binding["scenes"]
    rows = plan["segments"]
    if scenes is not None and len(scenes) != len(rows):
        raise ValueError("One mapping per cue is required.")
    cues = []
    for i, row in enumerate(rows):
        if not i:
            kind = "start"
        elif scenes is not None:
            kind = "same_scene" if scenes[i] == scenes[i - 1] else "new_scene"
        else:
            kind = "same_role" if row["role"] == rows[i - 1]["role"] else "new_role"
        cues.append({
            "number": i + 1, "label": row["label"], "role": row["role"],
            "startMinute": row["startMinute"], "endMinute": row["startMinute"] + row["minutes"],
            "handoff": kind, "check": CHECKS[kind],
        })
    return dict(title=plan["title"], minutes=plan["minutes"],
                basis="scene" if scenes is not None else "role",
                repeats=sum(r["handoff"].startswith("same_") for r in cues), cues=cues)


def elapsed_time(value):
    """Read a show offset, including shows longer than a day."""
    if not re.fullmatch(r"[0-9]{2,4}:[0-5][0-9]:[0-5][0-9]", value):
        raise ValueError("Use HH:MM:SS with two to four digits for hours.")
    hours, minutes, seconds = map(int, value.split(":"))
    return hours * 3600 + minutes * 60 + seconds


def inspect_plan(plan, binding=None, elapsed_seconds=None):
    """Summarize repeats and optionally locate a cue in scheduled time, offline."""
    report = handoffs(plan, binding)
    cues = report["cues"]
    summary = dict(basis=report["basis"], repeats=report["repeats"],
                   repeatCues=[c["number"] for c in cues if c["handoff"].startswith("same_")])
    result = dict(plan, handoffs=summary)
    if elapsed_seconds is None:
        return result
    if type(elapsed_seconds) is not int or not 0 <= elapsed_seconds < 36_000_000:
        raise ValueError("Expected whole seconds from 0 through 35999999.")
    cue = next((c for c in cues if elapsed_seconds < c["endMinute"] * 60), None)
    result["position"] = dict(elapsedSeconds=elapsed_seconds, complete=cue is None,
                              currentCue=cue, remainingSeconds=cue["endMinute"] * 60 - elapsed_seconds if cue else 0,
                              nextCue=cue["number"] + 1 if cue and cue["number"] < len(cues) else None)
    return result


def _clock(minutes):
    hours, remainder = divmod(minutes, 60)
    return f"{hours:02}:{remainder:02}"


def brief_page(report):
    """Self-contained, script-free HTML. All text supplied by the planner is escaped."""
    rows = []
    for cue in report["cues"]:
        name = escape(cue["label"])
        kind = cue["handoff"]
        start, end = _clock(cue["startMinute"]), _clock(cue["endMinute"])
        rows.append(
            f'<li class="{kind}"><label><input type="checkbox" autocomplete="off">'
            f'<span class="time">{cue["number"]:02} · {start}–{end}</span>'
            f'<span><strong>{name}</strong><small>{escape(cue["role"])}</small></span></label>'
            f'<p><b>{LABELS[kind]}</b> {escape(cue["check"])}</p></li>'
        )
    title = escape(report["title"])
    note = ("Based on adjacent scene bindings. The show may have changed since export."
            if report["basis"] == "scene" else
            "Based on adjacent roles. The same role can be assigned to different scenes.")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{title} · FourCast</title>
<style>
* {{ box-sizing:border-box }}
body {{ margin:auto;max-width:60rem;padding:1.5rem;color:#18191c;background:white;
       font:1rem/1.45 system-ui,sans-serif;overflow-wrap:anywhere }}
header {{ border-top:5px solid #a32d20;padding-top:1rem }}
h1 {{ margin:.3em 0;line-height:1.15;font-size:clamp(1.5rem,4vw,2.6rem) }}
header strong,b {{ color:#942b23 }} ol {{ padding:0;list-style:none }}
li {{ border-top:1px solid #bbb;break-inside:avoid;padding:.8rem 0 }}
label {{ display:grid;grid-template-columns:auto 10rem 1fr;gap:.7rem;align-items:start;cursor:pointer }}
input {{ width:1.25rem;height:1.25rem;margin:0;accent-color:#086450 }}
.time {{ font-variant-numeric:tabular-nums }}
small {{ display:block;color:#53565c }} li p {{ margin:.25rem 0 0 12rem;font-size:.88em }}
b {{ margin-right:.4rem }} .same_scene b,.same_role b {{ color:#005a46 }}
input:checked ~ span strong {{ text-decoration:line-through }}
@media(max-width:640px) {{
  body {{ padding:1rem }} label {{ grid-template-columns:auto 1fr;gap:.25rem .75rem }}
  label span:last-child {{ grid-column:2 }} li p {{ margin-left:2rem }}
}}
@media print {{
  body {{ font-size:9pt;padding:0 }} li {{ padding:.45rem 0 }}
  label {{ grid-template-columns:auto 9rem 1fr }} label span:last-child {{ grid-column:3 }}
  li p {{ margin-left:11rem }} header {{ break-after:avoid }}
}}
</style></head><body>
<header><strong>FourCast · Rehearsal sheet</strong><h1>{title}</h1>
<p>{len(rows)} cues · {_clock(report["minutes"])} total · {report["repeats"]} repeated {report["basis"]} handoffs</p>
<p>{note} Times are elapsed hours and minutes. Checkmarks are local to this page.
They do not update the desk or control OBS.</p></header>
<ol>{''.join(rows)}</ol>
<footer>After an uncertain cut, wait for the transition to settle. Check Program and Preview in OBS.
Confirm who is switching before giving another command.</footer></body></html>
"""
