"""Start FourCast with a local, per-launch browser session."""
import argparse
from pathlib import Path
import webbrowser

from .console import Console
from .link import Link
from .kits import EXAMPLES, example_path, solar_kit
from .launch import load_plan
from .rehearsal import Rehearsal
from .server import Server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("rehearsal", "monitor", "test", "control"), default="rehearsal")
    parser.add_argument("--config", type=Path, help="Local authenticated OBS WebSocket JSON")
    parser.add_argument("--outputs", action="store_true", help="Enable confirmed output operations in control mode")
    parser.add_argument("--port", type=int, default=0, help="Loopback port (default: assigned automatically)")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--example", choices=EXAMPLES, help="Load a packaged agenda")
    source.add_argument("--export-synthobs", metavar="NEW_ZIP", type=Path,
                        help="Write the offline SynthOBS media kit and exit")
    source.add_argument("--bundle", type=Path, help="Load a local v1 agenda into the new tab")
    parser.add_argument("--bindings", type=Path, help="Use a local scene map paired to this bundle")
    args = parser.parse_args()
    if args.export_synthobs:
        if args.bindings or args.outputs or args.config or args.mode != "rehearsal":
            parser.error("Export the media kit separately from an operator session.")
        data = solar_kit()
        try:
            with args.export_synthobs.open("xb") as out:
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
    if args.outputs and args.mode != "control":
        parser.error("--outputs requires --mode control")
    if not 0 <= args.port <= 65535:
        parser.error("Use a port from 0 to 65535")
    link = Rehearsal() if args.mode == "rehearsal" else Link(args.config)
    console = Console(link, mode=args.mode, outputs=args.outputs, binding=launch and launch["binding"])
    try:
        with Server(console, args.port, launch=launch) as server:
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
