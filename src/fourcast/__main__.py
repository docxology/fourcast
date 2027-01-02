"""Start FourCast with a local, per-launch browser session."""
import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import webbrowser

from .briefing import brief_page, elapsed_time, handoffs, inspect_plan
from .console import Console
from .link import Link
from .lesson import load_lesson
from .diagnostics import doctor
from .kits import EXAMPLES, catalog, example_path, library_zip, solar_kit, timeline
from .launch import load_plan
from .rehearsal import Rehearsal
from .server import Server
from . import year


def _write_brief(path: Path, html: str) -> None:
    """Create a private brief and remove an incomplete output on write failure."""
    created = None
    try:
        with open(path, "x", encoding="utf-8",
                  opener=lambda name, flags: os.open(name, flags, 0o600)) as out:
            created = os.fstat(out.fileno())
            out.write(html)
    except (OSError, UnicodeError):
        if created is not None:
            try:
                if os.path.samestat(created, path.lstat()):
                    path.unlink()
            except OSError:
                pass
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("rehearsal", "monitor", "test", "control"), default="rehearsal")
    parser.add_argument("--solar-reader", action="store_true",
                        help="Poll NOAA for synthobs-current or a paired local bundle in Monitor, Test or Control")
    parser.add_argument("--config", type=Path, help="Local authenticated OBS WebSocket JSON")
    parser.add_argument("--outputs", action="store_true", help="Enable confirmed output operations in control mode")
    parser.add_argument("--port", type=int, default=0, help="Loopback port (default: assigned automatically)")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--example", choices=EXAMPLES, help="Load a packaged agenda")
    source.add_argument("--export-synthobs", metavar="NEW_ZIP", type=Path,
                        help="Write the offline SynthOBS media kit and exit")
    source.add_argument("--bundle", type=Path, help="Load a local v1 agenda into the new tab")
    parser.add_argument("--bindings", type=Path, help="Use a local scene map paired to this bundle")
    parser.add_argument("--review-art", type=Path, metavar="DIR",
                        help="Enable bound ReviewStream paper switching in Offline test only")
    parser.add_argument("--lesson-pack", type=Path, metavar="DIR",
                        help="Verify a lesson against this agenda for --check, rehearsal or bound Test")
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--list-examples", action="store_true", help="Print the packaged catalog as JSON")
    operation.add_argument("--export-review", metavar="NEW_HTML", type=Path,
                           help="Write the standalone 2026 presenter and audience deck without OBS")
    operation.add_argument("--export-brief", metavar="NEW_HTML", type=Path,
                           help="Write a printable rehearsal sheet without connecting to OBS")
    operation.add_argument("--check", action="store_true", help="Validate and time an agenda without OBS")
    operation.add_argument("--doctor", action="store_true", help="Read redacted OBS diagnostics and exit")
    operation.add_argument("--export-library", type=Path, metavar="NEW_ZIP",
                           help="Write forkable kits for all examples or the selected --example")
    parser.add_argument("--at", metavar="HH:MM:SS", type=elapsed_time,
                        help="Locate a scheduled cue at an elapsed show time with --check")
    args = parser.parse_args()
    if args.at is not None and not args.check:
        parser.error("--at requires --check")
    offline = args.export_review or args.export_brief or args.list_examples or args.check or args.export_library or args.export_synthobs
    paired = args.bundle is not None and args.bindings is not None
    if args.review_art and (offline or args.doctor or args.mode != "test" or args.outputs
                            or not args.bindings or args.solar_reader or args.lesson_pack):
        parser.error("Use --review-art only with the bound ReviewStream agenda in --mode test.")
    if args.solar_reader and (offline or args.doctor or args.mode == "rehearsal" or
                              (args.example != "synthobs-current" and not paired) or args.port == 8766):
        parser.error("Use --solar-reader with --example synthobs-current or --bundle and --bindings "
                     "in a real OBS mode. Reserve 8766 for wind.")
    if (offline or args.doctor) and (args.mode != "rehearsal" or args.outputs or args.port or
                                     (offline and args.config)):
        parser.error("Run inspection and export commands separately from an operator session.")
    if args.export_synthobs and (args.export_review or args.list_examples or args.export_library or args.export_brief or args.check or args.doctor):
        parser.error("Choose a single operation.")
    if args.lesson_pack and ((offline and not args.check) or args.doctor or args.mode not in ("rehearsal", "test")):
        parser.error("Use a lesson pack with --check, Rehearsal or Offline test.")
    if args.list_examples:
        if args.bindings or args.example or args.bundle:
            parser.error("List the catalog without selecting an agenda.")
        print(json.dumps(catalog(), ensure_ascii=False, indent=2))
        return
    if args.export_synthobs or args.export_library:
        if args.bindings or args.bundle:
            parser.error("Export the media kit separately from an operator session.")
        data = solar_kit() if args.export_synthobs else library_zip(args.example)
        try:
            with (args.export_synthobs or args.export_library).open("xb") as out:
                out.write(data)
        except OSError:
            parser.error("Choose a new, writable ZIP file.")
        return
    if args.example:
        args.bundle = example_path(args.example)
    try:
        launch = load_plan(args.bundle, args.bindings)
    except (ValueError, OSError, RecursionError):
        parser.error("Cannot load the agenda. Check files, sizes, schema and binding digest.")
    lesson = None
    if args.lesson_pack:
        try:
            lesson = load_lesson(args.lesson_pack, launch)
            if args.mode == "test" or (args.check and launch["binding"] is not None):
                lesson.native_scene(launch["binding"])
            launch["lesson"] = lesson.manifest
        except (ValueError, OSError, RecursionError):
            parser.error("Check the lesson files, exact agenda, segment and dedicated OBS scene binding.")
    if args.export_review:
        if (args.example != year.SHOW or args.bindings or args.export_review.suffix.lower() != ".html"):
            parser.error("Use --example review-2026 and a new .html file for --export-review.")
        html = year.deck_html(year.edition(), offline=True)
        try:
            with args.export_review.open("x", encoding="utf-8") as out:
                out.write(html)
        except OSError:
            parser.error("Choose a new, writable review HTML file.")
        return
    if args.export_brief:
        if not launch or args.export_brief.suffix.lower() != ".html":
            parser.error("Choose --example or --bundle and a new .html file for --export-brief.")
        report = handoffs(timeline(launch["bundle"]), launch["binding"])
        try:
            _write_brief(args.export_brief, brief_page(report))
        except (OSError, UnicodeError):
            parser.error("Choose a new, writable HTML file.")
        return
    if args.check:
        if launch is None:
            parser.error("Choose --example or --bundle for --check.")
        report = inspect_plan(timeline(launch["bundle"]), launch["binding"], args.at)
        if args.at is not None and launch["sha256"] == load_plan(year.AGENDA)["sha256"]:
            report["position"]["reviewCard"] = year.locate(year.edition(), args.at)
        if lesson:
            report["lesson"] = lesson.manifest
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    if args.doctor:
        if launch and not launch["binding"]:
            parser.error("Provide --bindings with an agenda or run --doctor alone.")
        result = doctor(args.config, launch and launch["binding"])
        print(json.dumps(result, indent=2))
        if result["status"] != "observed":
            raise SystemExit(1)
        return
    if args.outputs and args.mode != "control":
        parser.error("--outputs requires --mode control")
    if not 0 <= args.port <= 65535:
        parser.error("Use a port from 0 to 65535")
    review = None
    if args.review_art:
        from .review_obs import Review
        try:
            review = Review(launch, args.review_art)
        except (ValueError, OSError, RecursionError):
            parser.error("Check the exact ReviewStream binding and local artwork pack.")
    link = Rehearsal() if args.mode == "rehearsal" else Link(args.config)
    console = Console(link, mode=args.mode, outputs=args.outputs, binding=launch and launch["binding"], lesson=lesson)
    try:
        with ExitStack() as stack:
            server = stack.enter_context(Server(console, args.port, launch=launch, review=review))
            if args.solar_reader:
                try:
                    from synthobs_stream import reader
                    server.solar = stack.enter_context(reader(8766))
                except ImportError:
                    parser.error("Install SynthOBS 1.619.2 or newer in the FourCast environment.")
                except OSError:
                    parser.error("Cannot bind 127.0.0.1:8766. Check for a running reader.")
                print("NOAA wind reader · http://127.0.0.1:8766/health.json")
            print(f"FourCast · {args.mode} · {server.origin} (use the window opened by this command)")
            print("Press Ctrl-C to close the bridge.")
            if not webbrowser.open(server.launch_url(), new=2):
                parser.error("Select a default browser and relaunch FourCast.")
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        link.close()


if __name__ == "__main__":
    main()
