"""The 2026 show. Only a shipped, digest-bound edition can supply the cue cards."""
from collections import Counter
from html import escape
import json
from pathlib import Path
from urllib.parse import urlsplit

from .launch import load_plan

ROOT = Path(__file__).parent
SHOW = "review-2026"
AGENDA = ROOT / "static" / "examples" / (SHOW + ".json")
TOTAL = 7200
TITLE = "A Year in 130 Papers | DAF ReviewStream 2026 with Daniel Ari Friedman"


def stamp(second):
    return f"{second // 3600:02}:{second // 60 % 60:02}:{second % 60:02}"


def edition():
    """Resolve survey cards inside whole-minute v1 cues, without rounding drift."""
    plan = load_plan(AGENDA)
    agenda = plan["bundle"]
    book = json.loads((ROOT / "year.json").read_bytes())
    chapters = book.pop("chapters")
    if book["agenda_sha256"] != plan["sha256"] or len(chapters) != 9:
        raise ValueError("Check the ReviewStream edition and its exact agenda.")
    rows = agenda["segments"]
    cards = []
    cursor = parent = 0

    def section(role, minutes, *items):
        nonlocal cursor, parent
        row = rows[parent]
        parent += 1
        if (row["role"], row["minutes"]) != (role, minutes) or not items:
            raise ValueError("Inconsistent ReviewStream section.")
        for i, item in enumerate(items):
            # Compute both edges from the same origin, even for a 16-card survey.
            start = cursor + i * minutes * 60 // len(items)
            end = cursor + (i + 1) * minutes * 60 // len(items)
            cards.append(dict(item, start=start, end=end, cue=parent, role=role))
        cursor += minutes * 60

    section("Opening", 3, dict(
        kind="opening", chapter=0, short="Opening",
        question="When does a second look give you independent evidence?",
        hook="Welcome to ReviewStream. I’m Daniel Ari Friedman. Imagine two witnesses to a discovery. "
             "Both agree. Now imagine they read the same report. How many observations do we have?",
        demo="Take a vote. Ask for one example from the chat. Today’s December 16 catalog has 130 paper "
             "entries and 11 companions, including books, reports, series and a course. Some entries "
             "describe software or related editions. We’ll visit each record and slow down for nine.",
        bridge="Ask viewers to quote the catalog number when correcting a title or suggesting a connection. "
               "Keep a note of one example to revisit at the end. Begin with an ant in a poem."))
    for n, chapter in enumerate(chapters, 1):
        works = chapter["works"]
        section("Slides", 1, dict(kind="chapter", chapter=n, short=chapter["title"],
                                  hook=chapter["hook"], question=chapter["question"]))
        section("Slides", 9, *(dict(w, kind="survey", chapter=n) for w in works[:-1]))
        section("Slides", 2, dict(works[-1], kind="spotlight", chapter=n,
                                  demo=chapter["demo"], bridge=chapter["bridge"], figure=chapter["figure"]))
        if n == 5:
            section("Holding", 4, dict(
                kind="break", chapter=0, short="Intermission",
                question="We return at 01:07:00 on the show clock.",
                hook="Take four minutes. Leave one question about a decision you would change if your evidence changed.",
                bridge="Check the first card after the break, the audio return and the actual Program image. "
                       "Keep the standby picture up until the host is ready."))
    section("Discussion", 3, dict(
        kind="discussion", chapter=0, short="Two questions, one correction",
        question="Which two papers should trade methods?",
        hook="Take one question from either side of the break. Give each a minute. "
             "For the last minute, read one correction back with its catalog number and source.",
        bridge="If nothing is waiting, compare the bees in chapter one and the panel in chapter six. "
               "Do a hundred agreeing votes imply a hundred independent observations?"))
    section("Closing", 2, dict(
        kind="closing", chapter=0, short="What changed your mind?",
        question="Which claim would you check again tomorrow?",
        hook="Return to the two witnesses. Ask who would change their opening vote. "
             "Give one concrete reason from tonight’s review and one question that still needs testing.",
        bridge="Thank coauthors and viewers. Point to the reading list and invite corrections by number. "
               "Check for missed cards before reporting coverage. Close at 02:00:00 and verify outputs separately."))
    works = [c for c in cards if "number" in c]
    if (parent != len(rows) or cursor != TOTAL or any(c["end"] <= c["start"] for c in cards)
            or len({w["citation_key"] for w in works}) != 141
            or len({w["number"] for w in works}) != 141
            or Counter(w["type"] for w in works) != {"Paper": 130, "Book": 5, "Report": 3, "Series": 2, "Course": 1}):
        raise ValueError("Reconcile the 2026 catalog and show clock.")
    for w in works:
        for link in (w["url"], w["page"]):
            if urlsplit(link).scheme != "https" or not urlsplit(link).hostname:
                raise ValueError("Invalid catalog link.")
    return dict(book, title=agenda["title"], seconds=cursor, cards=cards)


def bibliography(book):
    return {**{k: v for k, v in book.items() if k != "cards"},
            "entries": [row for row in book["cards"] if "number" in row]}


def locate(book, second):
    return next((row for row in book["cards"] if row["start"] <= second < row["end"]), None)


def description(book):
    chapters = [stamp(c["start"]) + " " + c["short"] for c in book["cards"]
                if c["kind"] not in ("survey", "spotlight")]
    return """When two witnesses agree, how many independent observations do we have?

Join Daniel Ari Friedman for a two-hour tour of the 2026 bibliography, from a lost ant in a William Blake poem to a simulated broadcast where the same error can appear before or after a cut. Along the way we’ll decide whether to spend a chess move locating a hidden king, ask how to count votes and test a recovery promise against the clock.

The December 16 snapshot includes 130 catalogued papers and 11 companion works. Some records describe software, preprints and related editions. Each gets a brief introduction. Nine get a closer look.

Bring a question or a correction. Include the number on the card so we can find the same work.

Planned chapters
""" + "\n".join(chapters) + """

Reading list and author credits
https://danielarifriedman.com/
Catalog snapshot
""" + book["source"] + """
FourCast
https://github.com/docxology/fourcast
SynthOBS
https://github.com/docxology/SynthOBS
Watch Within the Wind
https://youtu.be/8RNEMBwJDHw

The works and their accompanying materials retain their respective licenses.
"""


def reader(book):
    """A script-free, printable fallback. No operator state is serialized."""
    out = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>ReviewStream 2026 · Host script</title>',
           '<style>body{max-width:52rem;margin:2em auto;padding:0 1em;font:17px/1.45 system-ui;overflow-wrap:anywhere}'
           'section{border-top:1px solid #999;padding:1em 0;break-inside:avoid}h2{font: normal 1.55em Georgia;margin:.35em 0}'
           'a{color:#93352c;overflow-wrap:anywhere}small{color:#555}p{margin:.45em 0}'
           'section>small:first-child{color:#962f1d;font-variant-numeric:tabular-nums;font-weight:600}'
           '@media print{body{font-size:10.5pt;padding:0;margin:0}section{padding:.78em 0}nav{display:none}}</style>',
           '<h1>A year in 130 papers</h1><p>Daniel Ari Friedman · 16 December snapshot · 2026</p>',
           f'<p>141 works · <a href="{escape(book["source"])}">Source catalog</a> · '
           'Use the printed times as targets. Check off a work only after discussing it.</p>',
           '<nav>' + ' · '.join(f'<a href="#c{c["cue"]}">{escape(c["short"])}</a>'
                                for c in book["cards"] if c["kind"] == "chapter") + '</nav>']
    for c in book["cards"]:
        work = "number" in c
        prefix = f'#{c["number"]} · {c["type"]} · ' if work else ""
        out.append(f'<section id="s{c["start"]}"><small>{stamp(c["start"])} – {stamp(c["end"])}'
                   f' · Cue {c["cue"]:02} · {c["role"]} · {c["kind"].title()}</small>')
        if c["kind"] == "chapter":
            out.append(f'<a id="c{c["cue"]}"></a>')
        out.append('<h2>' + ('<input type="checkbox" aria-label="Reviewed"> ' if work else '')
                   + escape(prefix + c["short"]) + '</h2>')
        for key in ("hook", "demo", "question", "bridge"):
            if key in c:
                out.append("<p>" + escape(c[key]) + "</p>")
        if work:
            credit = " · ".join(c["authors"]) or "See catalog for credits"
            out.append(f'<p><a href="{escape(c["page"])}">{escape(c["title"])}</a></p>'
                       f'<small>{escape(credit)} · <a href="{escape(c["url"])}">'
                       f'{escape(c["doi"] or "Source")}</a></small>')
        out.append("</section>")
    return "\n".join(out) + "</html>\n"


def reading_list(book):
    """A public companion with full credits and links, separate from production notes."""
    out = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<meta name="referrer" content="no-referrer">',
           '<title>ReviewStream 2026 · Reading list</title>',
           '<style>body{margin:auto;padding:3vw 5vw;max-width:56rem;background:#fffcf7;color:#191a1b;'
           'font:17px/1.5 system-ui;overflow-wrap:anywhere}a{color:#982c20;text-underline-offset:.2em}'
           'h1,h2,h3{font:normal 2.5em/1.1 Georgia,serif;letter-spacing:-.025em;margin:.35em 0}'
           'h2{font-size:2em;margin-top:1.4em;border-top:4px solid #bd301d;padding-top:.5em}'
           'h3{font-size:1.3em}p{margin:.45em 0}article{border-top:1px solid #aaa;padding:1em 0;break-inside:avoid}'
           'small,time{color:#6c483e;font-variant-numeric:tabular-nums}nav{padding:.5em 0}'
           '@media print{body{font-size:10pt;padding:0}nav{display:none}h2,h2+p{break-after:avoid}article{padding:.7em 0}}</style>',
           '<header id="top"><small>DAF &nbsp; / &nbsp; REVIEWSTREAM 2026 &nbsp; / &nbsp; DANIEL ARI FRIEDMAN</small>',
           '<h1>A year in 130 papers</h1><p>Reading list in planned show order. Times refer to the rehearsal clock. '
           'Use the catalog number to send a correction or find a work again.</p>',
           f'<p><a href="{escape(book["source"])}">December 16 catalog</a> · 130 papers and 11 companion works. '
           'Entries include software, preprints and related versions. Each work retains its own license.</p></header>',
           '<nav>' + ' · '.join(f'<a href="#ch{c["chapter"]}">{escape(c["short"])}</a>'
                                for c in book["cards"] if c["kind"] == "chapter") + '</nav>']
    for c in book["cards"]:
        if c["kind"] == "chapter":
            out.append(f'<h2 id="ch{c["chapter"]}">{c["chapter"]:02} &nbsp; {escape(c["short"])}</h2>'
                       f'<p>{escape(c["question"])}</p>')
        if "number" not in c:
            continue
        authors = " · ".join(c["authors"]) or "See catalog for credits"
        label = " · Spotlight" if c["kind"] == "spotlight" else ""
        out.append(f'<article id="work-{c["number"]}"><small><time>{stamp(c["start"])}</time> · '
                   f'#{c["number"]} · {c["type"]}{label}</small>'
                   f'<h3>{escape(c["title"])}</h3><p>{escape(authors)}</p>'
                   f'<a href="{escape(c["page"])}">Catalog entry</a> · '
                   f'<a href="{escape(c["url"])}">{escape(c["doi"] or "Original source")}</a></article>')
        if label:
            out.append('<nav><a href="#top">All chapters ↑</a></nav>')
    return "\n".join(out) + "</html>\n"


def deck_html(book, *, offline=False):
    """Use external assets on loopback, inline them only for explicit standalone export."""
    static = ROOT / "static"
    page = (ROOT / "year.html").read_text(encoding="utf-8")
    if offline:
        css = (static / "year.css").read_text(encoding="utf-8")
        js = (static / "year.js").read_text(encoding="utf-8")
        page = page.replace('<link rel="stylesheet" href="/year.css">', f"<style>{css}</style>")
        page = page.replace('<script src="/year.js"></script>', f"<script>{js}</script>")
    data = json.dumps(book, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return page.replace("<!--EDITION-->", data)
