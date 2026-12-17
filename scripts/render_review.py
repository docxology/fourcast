"""Render a new local ReviewStream PNG pack in a browser without contacting OBS."""
import argparse
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

from fourcast import year
from fourcast.review_obs import artwork, manifest


def render(root):
    book = year.edition()
    root.mkdir(mode=0o700)
    folder = root / "cards"
    folder.mkdir()
    with sync_playwright() as tools:
        browser = tools.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        try:
            page = browser.new_page(viewport={"width": 1920, "height": 1080}, offline=True)
            page.set_content(year.deck_html(book, offline=True))
            # Show only the audience article, at the exact canvas size.
            page.add_style_tag(content="""
                #preview {position:fixed;inset:0;z-index:1000;width:1920px;height:1080px;
                          max-width:none;margin:0;border-radius:0;box-shadow:none}
            """)
            for (i, reveal), name in artwork(book):
                page.evaluate("([i, reveal])=>{present(i);if(reveal)$('reveal').click()}", [i, reveal])
                assert page.locator("#preview").bounding_box() == dict(x=0, y=0, width=1920, height=1080)
                assert page.locator("#figure").is_visible() == reveal
                page.locator("#preview").screenshot(path=folder/name)
        finally:
            browser.close()
    data = manifest(book, folder)
    (root / "artwork.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    print("Rendered", len(data["sha256"]), "cards and comparisons. Inspect before binding.")
    for i, card in enumerate(book["cards"]):
        if not i or card["cue"] != book["cards"][i-1]["cue"]:
            print(f'Review card {card["cue"]:02}  cards/{i:03}.png')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory under a trusted local parent")
    render(parser.parse_args().output)
