"""Optional end-to-end check of an installed FourCast package with Chromium."""

from pathlib import Path
import argparse
from hashlib import sha256
import json
import os
import threading

from playwright.sync_api import sync_playwright, expect

from fourcast.server import Server
from fourcast.console import Console
from fourcast.rehearsal import Rehearsal


def exercise(b, url, screenshot=None):
    page = b.new_page(viewport={"width": 1480, "height": 1060}, accept_downloads=True)
    errors = []
    page_errors = []
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on(
        "console", lambda msg: errors.append(msg.text) if msg.type == "error" else None
    )
    page.set_default_timeout(4500)
    page.goto(url)
    expect(page).to_have_title("FourCast · OBS")
    locate = page.locator

    def click(selector):
        locate(selector).click()

    def button(label):
        page.get_by_role("button", name=label, exact=True).click()

    def download(label):
        with page.expect_download() as info:
            button(label)
        return Path(info.value.path()).read_bytes()

    expect(locate("#program img")).to_be_visible()
    assert "#" not in page.url
    click("#bundles")
    button("ReviewStream · Year in review")
    button("Load rundown")
    expect(locate("#showTitle")).to_have_text("ReviewStream · Year in review")
    locate(".cueRow").nth(1).click()
    click("#cueSegment")
    expect(locate("#preview .sceneName")).to_have_text("Slides")
    click("#startClock")
    click("#goTimer")
    page.mouse.move(0, 0)
    expect(locate("#toast")).to_be_hidden(timeout=6500)
    expect(locate("#preview img")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    if screenshot:
        page.screenshot(path=screenshot, full_page=True)
    click("#checkShow")
    expect(locate("#body")).to_contain_text("8 segments bound")
    click("#close")
    click("#defer")
    expect(locate("#summary")).to_have_text("0/8 done · 1 deferred")
    click("#done")
    click("#report")
    progress = json.loads(download("Export progress"))
    assert progress["segments"][1]["status"] == "done"
    click("#close")
    click("#mark")
    click("#notes")
    locate("#body input[type=text]").fill("Confidential test note")
    button("Add note")
    chapter = download("Chapter text").decode()
    log = json.loads(download("Export log"))
    assert (
        "Confidential" not in chapter
        and "Short reviews" in chapter
        and len(log["entries"]) == 2
        and log["entries"][1]["text"].startswith("Confidential")
    )
    click("#close")
    click("#cut")
    expect(locate("#program .sceneName")).to_have_text("Slides")
    click("#fade")
    expect(locate("#program .sceneName")).to_have_text("Opening")
    print("PASS clock, log, chapter text, cue, cut, fade")
    click(".channel:first-child button")
    expect(locate(".channel:first-child button.muted")).to_be_visible()
    locate(".source button[aria-label^='Crop ']:enabled").first.click()
    locate(".coords input").first.fill("12")
    button("Apply to Preview")
    page.wait_for_timeout(950)
    locate(".source button[aria-label^='Crop ']:enabled").first.click()
    expect(locate(".coords input").first).to_have_value("12")
    click("#close")
    click("#settings")
    page.get_by_text("Automatic scene snapshots", exact=True).click()
    click("#close")
    expect(locate("#preview img")).to_be_hidden()
    click("#framesInfo")
    expect(locate("#preview img")).to_be_visible()
    page.wait_for_timeout(1500)
    expect(locate("#preview img")).to_be_visible()
    click("#settings")
    page.get_by_text("Automatic scene snapshots", exact=True).click()
    click("#close")
    page.reload()
    expect(locate(".cueRow").nth(1)).to_have_attribute("aria-current", "true")
    expect(locate("#summary")).to_have_text("1/8 done · 0 deferred")
    click("#bundles")
    data = download("Export bundle")
    result = json.loads(data)
    binding = json.loads(download("Save local bindings"))
    assert binding["sha256"] == sha256(data).hexdigest()
    assert binding["scenes"][1] == "Slides" and "scenes" not in result
    assert result["segments"][0]["role"] == "Shot 1" and b"Confidential" not in data
    locate("#body input[type=file]").set_input_files(
        {"name": "test.json", "mimeType": "application/json", "buffer": data}
    )
    expect(locate("#body .binding select").first).to_be_visible()
    for i, sel in enumerate(locate("#body .binding select").all()):
        sel.select_option(index=i + 1)
    button("Load rundown")
    expect(locate("#dialog")).to_be_hidden()
    page.reload()
    expect(locate("#notes")).to_have_text("Log (2)")
    expect(locate("#showTitle")).to_have_text("ReviewStream · Year in review")
    # Output confirmations here run against the in-memory adapter.
    click("#outputs")
    button("Start recording")
    button("Cancel")
    expect(locate("#record")).to_have_text("Record idle")
    click("#outputs")
    button("Start recording")
    button("Start recording")
    expect(locate("#record.active")).to_be_visible()
    click("#outputs")
    button("Stop recording")
    button("Stop recording")
    expect(locate("#record")).to_have_text("Record idle")
    print("PASS simulated recording cancel, start and stop")
    for width in [1100, 790, 390, 350]:
        page.set_viewport_size({"width": width, "height": 844})
        page.wait_for_timeout(250)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
            width,
            page.evaluate("document.documentElement.scrollWidth"),
        )
    assert not errors, errors[:3]
    # Keep local notes available across repeated bridge failures.
    page.route("**/state", lambda route: route.abort())
    expect(locate("#mode")).to_have_text("Disconnected")
    click("#notes")
    page.wait_for_timeout(2600)
    expect(locate("#dialog")).to_be_visible()
    assert json.loads(download("Export log")) == log
    assert not page_errors, page_errors[:3]
    print(
        "PASS mixer, crop readback, portable bundle round trip, same-tab reload, narrow widths, offline log access"
    )
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--screenshot", type=Path, help="Save a simulated dashboard screenshot"
    )
    args = parser.parse_args()
    with (
        Server(Console(Rehearsal(), mode="rehearsal")) as server,
        sync_playwright() as p,
    ):
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
            try:
                exercise(browser, server.launch_url(), args.screenshot)
            finally:
                browser.close()
        finally:
            server.shutdown()
            t.join(2)


if __name__ == "__main__":
    main()
