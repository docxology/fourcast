"""Portable authored modules for the locally narrated Institute review."""
from hashlib import sha256
from html import escape
import json

from .institute_review import ROOT, edition as recordings, link, page

SHOW = "aii-screening"
TITLE = "Active Inference Institute · 2026 ReviewStream"
MODULES = ROOT / "institute-lecture-modules.json"
TIMING = ROOT / "institute-lecture-timing.json"
ADAPTER = ROOT / "static" / "examples" / f"{SHOW}.json"
VOICE_SOURCE = "https://huggingface.co/hexgrad/Kokoro-82M"


def text_json(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def modules():
    return json.loads(MODULES.read_bytes())


def lecture_artifact(content):
    """Build the portable LectureCreate 1.0 content without its optional runtime."""
    sections = []
    for module in content:
        beats = []
        for n, card in enumerate(module["cards"], 1):
            beats.append({
                "id": f"{module['id']}-{n:02}",
                "narration": card["narration"],
                "visual": {"kind": "bullets", "title": card["title"],
                           "subtitle": module["title"], "bullets": card["lines"]},
                "citation": {"claim_id": f"{module['id']}-{n:02}-recording",
                             "source_url": "https://www.youtube.com/watch?v=" + card["sources"][0],
                             "evidence_type": "scope"},
            })
        sections.append({"id": module["id"], "title": module["title"],
                         "objectives": [module["subtitle"]], "beats": beats})
    return {
        "title": TITLE, "subtitle": "A modular narrated review of a public recording archive",
        "width": 1920, "height": 1080, "fps": 30, "schema_version": "1.0",
        "metadata": {"license": "MIT", "author": "FourCast contributors",
                     "speech": "Local stock synthetic narration"},
        "sections": sections,
    }


def stamp(ms):
    minutes, seconds = divmod(ms // 1000, 60)
    return f"{minutes // 60:02}:{minutes % 60:02}:{seconds:02}"


def guide(content, timing, agenda):
    source = {row["id"]: row for row in recordings()["recordings"]}
    schedule = 0
    html = [page(TITLE + " · Narrated edition"),
            f'<header><p>Active Inference Institute</p><h1>2026 ReviewStream</h1>',
            '<p>Narrated edition · A guided visit to the public 2026 video archive</p>',
            f'<div class="metrics"><span><strong>{stamp(timing["duration_ms"])}</strong> continuous film</span>'
            f'<span><strong>{len(content)}</strong> standalone modules</span>'
            '<span><strong>1080p</strong> English captions</span></div>',
            '<nav><a href="aii-screening.json">Screening agenda</a><a href="lecture.json">LectureCreate source</a>'
            '<a href="modules.json">Editable module script</a><a href="watch-list.html">Full watch list</a></nav>',
            '<p>Each module pairs original narration and graphics with links to the recordings it discusses. '
            'Use the film clock to find a moment in the continuous cut. The desk uses whole-minute slots for screening, '
            'with time at the end of each module to pause or discuss.</p>',
            '</header><main>']
    for i, (module, measured, cue) in enumerate(zip(content, timing["modules"], agenda["segments"], strict=True), 1):
        html.append(f'<section class="cue" id="{module["id"]}"><time>{stamp(measured["start_ms"])}</time> · '
                    f'{stamp(measured["duration_ms"])} playback<h2>{escape(module["title"])}</h2>'
                    f'<p>{escape(module["subtitle"])}</p><p>Cue {i:02} · Desk start {stamp(schedule * 60000)} '
                    f'· {cue["minutes"]} min planned</p>')
        for card in module["cards"]:
            html.append(f'<details><summary>{escape(card["title"])}</summary>'
                        f'<p>{escape(card["narration"])}</p><ul>')
            for video in card["sources"]:
                html.append(f'<li>{link("https://www.youtube.com/watch?v=" + video, source[video]["title"])}</li>')
            html.append('</ul></details>')
        html.append("</section>")
        schedule += cue["minutes"]
    html.append(f'</main><footer><p>Local speech uses the stock af_heart voice from {link(VOICE_SOURCE, "Kokoro-82M")}. '
                'FourCast contributors supply the MIT-licensed script and original graphics. '
                'Linked videos and their media retain publisher rights.</p></footer></body></html>')
    return "\n".join(html) + "\n"


def kit_files():
    content = modules()
    timing = json.loads(TIMING.read_bytes())
    agenda_raw = ADAPTER.read_bytes()
    if sha256(agenda_raw).hexdigest() != timing["agenda_sha256"]:
        raise ValueError("The measured edition must match the screening agenda bytes.")
    agenda = json.loads(agenda_raw)
    return {
        "lecture-guide.html": guide(content, timing, agenda),
        "modules.json": text_json(content),
        "lecture.json": text_json(lecture_artifact(content)),
        "lecture-timing.json": text_json(timing),
        "lecture-chapters.txt": "\n".join(f'{stamp(m["start_ms"])} {m["title"]}'
                                         for m in timing["modules"]) + "\n",
    }
