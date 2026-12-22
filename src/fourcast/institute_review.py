"""The public video catalog and static production kit for the Institute's year."""
from collections import Counter
from functools import lru_cache
from html import escape
import json
from pathlib import Path

SHOW = "aii-2026"
GROUP = "Active Inference Institute"
ROOT = Path(__file__).parent
RESOURCES = "https://activeinference.institute/resources/"
PROGRAM = "https://activeinference.org/pages/symposium.html"

STYLE = """
:root {color-scheme:dark;--accent:#ff927f;--line:#575556}
* {box-sizing:border-box}
body {margin:0 auto;max-width:76rem;padding:clamp(16px,4vw,64px);background:#111213;
      color:#f9f3eb;font:16px/1.55 system-ui,sans-serif;overflow-wrap:anywhere}
a {color:var(--accent);text-underline-offset:.2em}
a:focus-visible, summary:focus-visible {outline:2px solid var(--accent);outline-offset:4px}
h1,h2 {font-family:Georgia,serif;font-weight:400;line-height:1.12}
h1 {font-size:clamp(2.6rem,7vw,5.8rem);margin:.2em 0}
h2 {font-size:clamp(1.6rem,3vw,2.45rem);margin:.35em 0}
h3 {font-size:1.03rem;margin:1em 0 .3em}
p {max-width:72ch}
nav {display:flex;flex-wrap:wrap;gap:.65rem 1.3rem;margin:1.1rem 0}
.metrics {display:flex;gap:1rem 2.75rem;flex-wrap:wrap;padding:.8em 0;border-block:1px solid var(--line)}
.metrics span {white-space:nowrap}.metrics strong {color:var(--accent);font-size:1.45em}
.cue {border-top:1px solid var(--line);padding:1.35em 0;scroll-margin:1rem}
.cue p {margin:.4em 0 .7em}
time {font-variant-numeric:tabular-nums;color:var(--accent)}
.recording {margin:.55em 0}.recording small {color:#ccc1b7}
summary {cursor:pointer;color:var(--accent)}li {margin:.25em 0}
footer {margin-top:2rem;padding-top:1rem;border-top:1px solid var(--line)}
@media print {
 :root {color-scheme:light;--line:#aaa;--accent:#762617}
 body {padding:0;background:white;color:#151515;font-size:10.5pt}
 nav {display:none}.recording small {color:#333}.cue {padding:.7em 0}
 .recording,h2,h3 {break-inside:avoid}h2,h3 {break-after:avoid}
}
"""

SLATE_STYLE = """
* {box-sizing:border-box}
body {margin:0;background:#090909;color:#fff7ed;font-family:system-ui,sans-serif;
      display:grid;place-items:center;min-height:100vh}
article {display:none;position:relative;width:min(100vw,177.7778vh);aspect-ratio:16/9;
         padding:6% 7%;container-type:inline-size;isolation:isolate;overflow:hidden;
         background:radial-gradient(ellipse at 88% 8%,#35201e,transparent 57%),#121314}
article:target,body:not(:has(article:target)) article:first-of-type {display:block}
article::after {content:"";position:absolute;z-index:-1;right:0;top:0;height:100%;width:1.1%;background:#d85843}
header {font-size:2.15cqw;font-weight:650;color:#ffa18c;letter-spacing:.12em;text-transform:uppercase}
h1 {font:400 7.3cqw/1.02 Georgia,serif;letter-spacing:-.037em;text-wrap:balance;margin:3.5cqw 0 1.4cqw;max-width:92%}
p {font-size:2.8cqw;max-width:85%;margin:1.5cqw 0;line-height:1.28;text-wrap:pretty}
footer {position:absolute;bottom:7%;left:8%;color:#cfbeb3;font-size:1.9cqw}
"""


@lru_cache(maxsize=1)
def edition():
    return json.loads((ROOT / "institute-2026.json").read_bytes())


def timestamp(minutes):
    return f"{minutes // 60:02}:{minutes % 60:02}:00"


def watch(recording):
    return "https://www.youtube.com/watch?v=" + recording["id"]


def link(url, title):
    return (f'<a href="{escape(url, quote=True)}" target="_blank" '
            f'rel="noopener noreferrer">{escape(title)}</a>')


def page(title, style=STYLE):
    return (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="referrer" content="no-referrer">'
            f'<title>{escape(title)}</title><style>{style}</style><body>')


def rows_for(book, number):
    return [row for row in book["recordings"] if row["cue"] == number]


def catalog_page(plan, *, host=False):
    """Print and share the watch list. The host view adds cues and discussion prompts."""
    book = edition()
    entries = book["recordings"]
    series = Counter(row["series"] for row in entries)
    serialized = [page(plan["title"] + (" · Host guide" if host else " · Watch list")),
                  f'<header><p>{GROUP}</p><h1>2026 ReviewStream</h1>',
                  "<p>Host guide and rehearsal rundown</p>" if host else "<p>Watch list in show order</p>",
                  f'<div class="metrics"><span><strong>{len(entries)}</strong> recordings</span>'
                  f'<span><strong>{len(series)}</strong> series</span>'
                  f'<span><strong>{plan["minutes"]}</strong> minutes in the review</span></div>',
                  f'<p>Register dates run from {entries[0]["date"]} through {entries[-1]["date"]}. '
                  f'Public channel listings checked {book["observed_utc"][:10]} UTC. The register is a snapshot and later uploads may appear on the channels.</p>',
                  '<nav aria-label="Bundle companions">',
                  '<a href="cue-slates.html">Cue slates</a>',
                  '<a href="watch-list.html">Audience watch list</a>' if host else link(RESOURCES, "Institute resources"),
                  "</nav></header>",
                  '<nav aria-label="Jump to a cue">' + " ".join(
                      f'<a href="#cue-{n:02}">{n:02} {escape(segment["label"])}</a>'
                      for n, segment in enumerate(plan["segments"], 1)
                      if host or rows_for(book, n)
                  ) + "</nav><main>"]
    if host:
        serialized.append("<p>Use the selected recordings to guide the conversation. Read each title, frame a question and use the catalog as a follow-up. "
                          "Keep a slate ready when playback or rights are uncertain. The timings budget a review with discussion and breaks.</p>")
    for n, (segment, cue) in enumerate(zip(plan["segments"], book["cues"], strict=True), 1):
        rows = rows_for(book, n)
        if not host and not rows:
            continue
        time = timestamp(segment["startMinute"])
        count = f' · {len(rows)} recordings' if rows else ""
        serialized.append(f'<section class="cue" id="cue-{n:02}"><time>{time}</time> · Cue {n:02}{count}'
                          f'<h2>{escape(segment["label"])}</h2>')
        if host:
            serialized.append(f'<p><strong>{escape(cue["goal"])}</strong> · '
                              f'{segment["minutes"]} min · {escape(segment["role"])}</p>'
                              f'<p>{escape(cue["host"])}</p><p><strong>Ask</strong> '
                              f'{escape(cue["prompt"])}</p><p><a href="cue-slates.html#cue-{n:02}">Open slate {n:02}</a></p>')
        highlights = cue["highlights"]
        if highlights:
            by_id = {row["id"]: row for row in rows}
            serialized.append('<h3>Suggested starting points</h3><ul>')
            for identity in highlights:
                row = by_id[identity]
                # Use the index anchors so external links appear once per video.
                serialized.append(f'<li><a href="#v-{identity}">{escape(row["title"])}</a></li>')
            serialized.append("</ul>")
        if rows:
            serialized.append('<h3>Recordings in this block</h3><ol>')
        for row in rows:
            episode = f' · {escape(row["episode"])}' if row["episode"] else ""
            serialized.append(f'<li class="recording" id="v-{row["id"]}">{link(watch(row), row["title"])} '
                              f'<small>{row["date"]} · {escape(row["series"])}{episode}</small></li>')
        if rows:
            serialized.append("</ol>")
        serialized.append("</section>")
    serialized.append("</main><footer><p>The recordings remain with their publishers. "
                      "Contact the rights holder before rebroadcasting footage. "
                      f'{link(PROGRAM, "Symposium program")} · {link(RESOURCES, "Institute resources")}.</p>'
                      "<p>Public listings checked</p><ul>")
    serialized.extend(f"<li>{link(url, url.removeprefix('https://www.youtube.com/'))}</li>" for url in book["listings"])
    serialized.append("</ul></footer></body></html>")
    return "\n".join(serialized) + "\n"


def slate_page(plan):
    book = edition()
    output = [page(plan["title"] + " · Cue slates", SLATE_STYLE)]
    for n, (segment, cue) in enumerate(zip(plan["segments"], book["cues"], strict=True), 1):
        output.append(f'<article id="cue-{n:02}"><header>{GROUP} · 2026 ReviewStream</header>'
                      f'<h1>{escape(segment["label"])}</h1><p>{escape(cue["prompt"])}</p>'
                      f'<footer>Cue {n:02} · {timestamp(segment["startMinute"])}</footer></article>')
    return "\n".join(output) + "\n</body></html>\n"


def kit_files(plan):
    book = edition()
    chapters = "\n".join(f'{timestamp(row["startMinute"])} {row["label"]}' for row in plan["segments"])
    description = (f'A guided review of the Active Inference Institute’s 2026 video archive. '
                   f'This two-hour show draws on {len(book["recordings"])} public recording links across '
                   'research conversations, models, textbook sessions, the Applied Active Inference Symposium '
                   'and the quarterly roundtables. Bring a recording and a question.\n\n'
                   'Planned chapters\n' + chapters + f'\n\nInstitute resources\n{RESOURCES}\n')
    return {
        "watch-list.html": catalog_page(plan),
        "host-guide.html": catalog_page(plan, host=True),
        "cue-slates.html": slate_page(plan),
        "recordings.json": json.dumps(book, ensure_ascii=False, indent=2) + "\n",
        "chapters.txt": chapters + "\n",
        "stream-description.txt": description,
        "stream-title.txt": plan["title"] + "\n",
    }
