"""FourCast's optional read-only stdio MCP interface."""
import argparse
import json
from pathlib import Path

from .briefing import handoffs, inspect_plan
from .diagnostics import doctor
from .kits import catalog, review_sources, show_plan, timeline
from .launch import MAX_BYTES, validate_bundle


def build_server(*, obs=False, config=None):
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations
    from pydantic import StrictInt

    server = FastMCP("FourCast", log_level="WARNING")
    hints = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True,
                            openWorldHint=False)

    @server.tool(annotations=hints)
    def list_examples() -> dict[str, object]:
        """List public agenda IDs, titles, total minutes, cue counts and roles."""
        return {"examples": catalog()}

    @server.tool(annotations=hints)
    def example_plan(example: str) -> dict[str, object]:
        """Return a packaged show's timed rundown, including repeated scene roles."""
        return show_plan(example)

    @server.tool(annotations=hints)
    def example_brief(example: str) -> dict[str, object]:
        """Compare adjacent roles and return rehearsal checks. No local scene identities."""
        return handoffs(show_plan(example))

    @server.tool(annotations=hints)
    def review_bibliography(example: str) -> dict[str, object]:
        """Look up public catalog records for review-2026 (timed 2026 edition) or daf-01 through daf-09."""
        return review_sources(example)

    @server.tool(annotations=hints)
    def check_agenda(agenda: dict, elapsed_seconds: StrictInt | None = None) -> dict[str, object]:
        """Validate an inline public v1 agenda. Find repeats and optionally the scheduled cue at an elapsed second. Omit local bindings."""
        try:
            if len(json.dumps(agenda, ensure_ascii=False, allow_nan=False).encode()) > MAX_BYTES:
                raise ValueError
            return inspect_plan(timeline(validate_bundle(agenda)), elapsed_seconds=elapsed_seconds)
        except (TypeError, ValueError, RecursionError):
            raise ValueError("Expected a v1 agenda up to 128 KiB and optional whole seconds from 0 through 35999999.") from None

    if obs:
        @server.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                                  idempotentHint=True, openWorldHint=True))
        def obs_status() -> dict[str, object]:
            """Sample local OBS twice. No scene names or images. Null output flags mean unknown."""
            return doctor(config)

    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--obs", action="store_true", help="Offer one redacted read-only OBS status tool")
    parser.add_argument("--config", type=Path, help="Operator-selected local OBS configuration for --obs")
    args = parser.parse_args()
    if args.config and not args.obs:
        parser.error("--config requires --obs")
    try:
        server = build_server(obs=args.obs, config=args.config)
    except ModuleNotFoundError as exc:
        if exc.name != "mcp":
            raise
        parser.error("Install the optional FourCast mcp extra or run uv run --extra mcp fourcast-mcp")
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
