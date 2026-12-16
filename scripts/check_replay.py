"""Exercise a trusted, locally generated FourCast Replay library with Chromium."""
import argparse
import json
import os
from time import monotonic
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def review(page, address):
    page.goto(address)
    page.locator("h1").wait_for()
    films = json.loads(page.locator("#data").text_content())
    checks = 0
    joins = 0

    # Playwright's wait_for_function evaluates a string inside the page, which
    # this document refuses. Poll from the test process without relaxing CSP.
    def wait(predicate, arg=None, timeout=12000):
        until = monotonic() + timeout / 1000
        while not page.evaluate(predicate, arg):
            if monotonic() >= until:
                raise AssertionError((predicate, arg))
            page.wait_for_timeout(60)

    def seek(ms):
        page.locator("#seek").evaluate("""(slider, ms) => {
            slider.value = ms;
            slider.dispatchEvent(new Event('input'));
        }""", ms)

    def aligned(ms):
        wait("""ms => ['desk','program'].every(id => {
            const el = document.getElementById(id).querySelector("video");
            return el.readyState >= 2 && !el.seeking && Math.abs(el.currentTime * 1000 - ms) < 10;
        })""", arg=ms, timeout=12000)
        expect(page.locator("#status")).to_be_hidden()

    for i, film in enumerate(films):
        if i:
            page.locator("#library").click()
            page.locator("#contents .edition").nth(i).click()
        expect(page.locator("h1")).to_have_text(film["title"])
        expect(page.locator("#events .row")).to_have_count(len(film["changes"]))
        expect(page.locator("#transcript .row")).to_have_count(len(film["cues"]))
        wait('() => document.querySelector("#edit video").readyState >= 2')
        for j, (first, end, source) in enumerate(film["spans"]):
            if source is None:
                seek(first)
                expect(page.locator("#edit video")).to_be_visible()
                continue
            seek(first)
            page.locator('[data-view="compare"]').click()
            previous = film["spans"][j - 1]
            if (j and previous[2] is not None and first - previous[0] > 400
                    and end - first >= 2000):
                seek(first - 350)
                aligned(previous[2] + first - 350 - previous[0])
                page.locator("#speed").select_option(label="2×")
                if not page.locator("#edit video").evaluate("v => v.muted"):
                    page.locator("#mute").click()
                page.locator("#play").click()
                wait("""([first, end, source]) => {
                    const v = document.querySelector('#edit video');
                    const t = v.currentTime * 1000;
                    return t > first + 850 && t < end && !v.paused &&
                      ['desk','program'].every(id => {
                        const f = document.getElementById(id).querySelector('video');
                        return !f.seeking && !f.paused &&
                          Math.abs(f.currentTime * 1000 - t + first - source) < 65;
                      });
                }""", arg=[first, end, source])
                page.locator("#play").click()
                joins += 1
            for position in {first, (end + first) // 2, max(first, end - 50)}:
                seek(position)
                aligned(source + position - first)
                checks += 1
        page.locator('[data-view="edit"]').click()
        expect(page.locator("#edit video")).to_be_visible()
        if page.locator('[data-view="lesson"]').is_enabled():
            page.locator('[data-view="lesson"]').click()
            expect(page.locator("#lesson video")).to_be_visible()
            wait('() => document.querySelector("#lesson video").readyState >= 2')
        seek(next(a for a, _, start in film["spans"] if start is not None))
        page.locator('[data-view="compare"]').click()
        expect(page.locator("#status")).to_be_hidden()

    page.locator("#library").click()
    page.locator("#contents .edition").first.click()
    seek(0)
    if films[0]["duration"] > 20200:
        seek(19927)
        wait('() => !document.querySelector("#edit video").seeking')
        page.keyboard.press(",")
        assert abs(float(page.locator("#seek").input_value()) - 19883) < 2
        seek(19927)
        page.keyboard.press(".")
        assert abs(float(page.locator("#seek").input_value()) - 19950) < 2
        seek(0)
    start = next(a for a, _, source in films[0]["spans"] if source is not None)
    seek(start)
    page.locator('[data-view="compare"]').click()
    page.locator("#speed").select_option(label="1.5×")
    if not page.locator("#edit video").evaluate("v => v.muted"):
        page.locator("#mute").click()
    page.locator("#play").click()
    wait("""() => ['#desk', '#program', '#edit'].every(id => {
        const v = document.querySelector(id + ' video');
        return v.muted && !v.paused && v.currentTime > 0 && (id === '#edit' ? v.playbackRate === 1.5 :
            Math.abs(v.playbackRate - 1.5) <= .301);
    })""")
    page.locator("#play").click()
    page.locator("#cc").click()
    text = films[0]["cues"][0][2]
    page.locator("#search").fill(text[:18])
    page.locator("#transcript button").first.click()
    expect(page.locator("#caption")).to_have_text(text)
    page.locator("#search").fill("")
    page.locator("#notes").click()
    page.locator("textarea").fill("Review this handoff")
    if len(films) > 1:
        page.evaluate("film => location.hash = film", films[1]["id"])
        expect(page.locator("h1")).to_have_text(films[1]["title"])
    page.locator(".primary").click()
    with page.expect_download() as download:
        page.locator(".actions button").last.click()
    data = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert data["notes"][0]["sha256"] == films[0]["digest"]
    assert data["notes"][0]["edit_ms"] == films[0]["cues"][0][0]
    page.keyboard.press("Escape")
    if len(films) > 1:
        page.locator("#library").click()
        page.locator("#contents .edition").first.click()
    page.locator('[data-tab="chapters"]').click()
    expect(page.locator("#events .row")).to_have_count(len(films[0]["chapters"]))
    page.locator('[data-tab="cuts"]').click()
    expect(page.locator("#events .row")).to_have_count(len(films[0]["cuts"]))
    page.locator('[data-tab="changes"]').click()
    seek(0)
    for width in [320, 390, 768, 1024, 1440]:
        page.set_viewport_size({"width": width, "height": 930})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
    return {"films": len(films), "seek_checks": checks, "playing_joins": joins, "widths": 5}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path)
    args = parser.parse_args()
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        page = browser.new_page(offline=True)
        page.on("pageerror", lambda _: errors.append("script error"))
        page.on("request", lambda r: errors.append("unexpected request") if not
                r.url.startswith(("file:", "blob:")) else None)
        result = review(page, args.page.resolve(strict=True).as_uri())
        browser.close()
    assert not errors, errors[:3]
    print(json.dumps(result))


if __name__ == "__main__":
    main()
