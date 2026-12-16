"""Exercise real MP4 playback through an isolated, installed FourCast browser desk."""
import argparse
from pathlib import Path
from threading import Thread
import time

from playwright.sync_api import expect, sync_playwright

from fourcast.console import Console
from fourcast.kits import example_path
from fourcast.launch import load_plan
from fourcast.lesson import load_lesson
from fourcast.rehearsal import Rehearsal
from fourcast.server import Server


def exercise(browser, name, path, picker=False):
    launch = load_plan(example_path(name))
    lesson = load_lesson(path, launch)
    if not picker:
        launch["lesson"] = lesson.manifest
    i = lesson.manifest["segment"] - 1
    plan = launch["bundle"]["segments"]
    if not 0 < i < len(plan) - 1:
        raise ValueError("Use an example with a lesson between two segments.")
    link = Rehearsal()
    with Server(Console(link, mode="rehearsal", lesson=None if picker else lesson), launch=launch) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        page = browser.new_page(viewport={"width": 1420, "height": 950})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(12000)
        def wait_movie(expression):
            deadline = time.monotonic() + 10
            while not movie.evaluate("v => " + expression):
                if time.monotonic() > deadline:
                    raise AssertionError(expression)
                page.wait_for_timeout(80)
        loc = page.locator
        try:
            page.goto(server.launch_url())
            expect(loc("#showTitle")).to_have_text(launch["bundle"]["title"])
            if picker:
                page.click("#mediaButton")
                files = [path / key for key in ["lesson.json", *lesson.manifest["sha256"]]]
                loc("#lessonFiles").set_input_files(files[:-1])
                expect(loc("#body [role=status]")).to_contain_text("Check all six")
                loc("#lessonFiles").set_input_files(files)
            expect(loc("#lessonStatus")).to_have_text("Ready", timeout=30000)
            movie = loc("#program video")
            page.click("#lessonJump")
            expect(movie).to_be_hidden()
            assert movie.evaluate("v => v.paused && v.currentTime === 0")
            page.click("#cueSegment")
            expect(loc(".lessonPoster")).to_be_visible()
            assert link.program == "Opening" and link.preview == plan[i]["role"]
            page.click("#cut")
            expect(movie).to_be_visible()
            wait_movie("v.currentTime > 1.1")
            page.click("#lessonPlay")
            expect(loc("#lessonStatus")).to_have_text("Paused")
            page.click("#lessonCC")
            assert movie.evaluate("v => v.textTracks[0].mode === 'hidden'")
            page.click("#lessonCC")
            page.get_by_role("button", name="Mute Playback across all scenes", exact=True).click()
            wait_movie("v.muted")
            page.get_by_role("button", name="Unmute Playback across all scenes", exact=True).click()
            wait_movie("!v.muted")
            page.click("#lessonRestart")
            wait_movie("!v.paused && v.currentTime < 1")
            wait_movie("v.currentTime > .15")
            page.set_viewport_size({"width": 380, "height": 800})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.set_viewport_size({"width": 1420, "height": 950})
            page.click("#lessonReturn")
            if plan[i+1]["role"] != plan[i]["role"]:
                expect(loc("#preview .sceneName")).to_have_text(plan[i+1]["role"])
                page.click("#cut")
            expect(movie).to_be_hidden()
            assert movie.evaluate("v => v.paused") and link.program == plan[i+1]["role"]
            page.reload()
            expect(loc("#mode")).to_have_text("Rehearsal")
            expect(loc("video")).to_have_count(0)
            assert not errors, errors
            print("PASS", name, "picker" if picker else "launch", "playback, sound, captions, return")
        finally:
            page.close()
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packs", type=Path, help="Parent of unzipped lesson directories")
    parser.add_argument("examples", nargs="+")
    parser.add_argument("--channel", default="chrome")
    args = parser.parse_args()
    with sync_playwright() as p:
        b = p.chromium.launch(channel=args.channel)
        try:
            for example in args.examples:
                exercise(b, example, args.packs / example)
                exercise(b, example, args.packs / example, picker=True)
        finally:
            b.close()
