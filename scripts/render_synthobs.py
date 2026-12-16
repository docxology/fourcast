"""Reproduce the SynthOBS media in a new directory for offline visual review.

Requires the optional SynthOBS 1.619.2 wheel, Playwright and Chromium.
"""
import argparse
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from synthobs_stream.__main__ import ASSETS, VIEWS, export

from fourcast.kits import MEDIA, SOLAR


def render(destination):
    if ASSETS.joinpath("replay.json").read_bytes() != (MEDIA / "measurements.json").read_bytes():
        raise ValueError("The selected SynthOBS recording differs from this kit.")
    views = ("lower", *(Path(name).stem for name in SOLAR.values()))
    if not set(views).issubset(VIEWS):
        raise ValueError("Check the scene list against the installed SynthOBS version.")
    destination.mkdir(parents=True, exist_ok=False)
    pages = destination / "pages"
    export(pages)
    rows = json.loads((MEDIA / "measurements.json").read_bytes())
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        try:
            page = browser.new_page(viewport={"width": 1920, "height": 1080}, offline=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for view in views:
                page.goto((pages / (view + ".html")).as_uri())
                expect(page.locator("main")).to_have_attribute(
                    "data-state", "standby" if view == "standby" else "replay"
                )
                if view == "wind":
                    expect(page.locator("#value")).to_have_text(f"{rows[-1]['proton_speed']:.1f}")
                    expect(page.locator("#plot circle")).to_have_count(len(rows))
                if errors:
                    raise RuntimeError(errors[0])
                if view == "lower":
                    page.screenshot(path=destination / "lower.png", omit_background=True)
                else:
                    page.screenshot(path=destination / (view + ".jpg"), quality=94)
        finally:
            browser.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    render(cli.parse_args().destination.resolve())
