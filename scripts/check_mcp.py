"""Exercise the installed optional SDK over real stdio, without a live OBS configuration."""
import asyncio
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(args):
    process = StdioServerParameters(command=sys.executable, args=["-I", "-B", "-m", "fourcast.mcp_server", *args])
    async with stdio_client(process) as streams, ClientSession(*streams) as client:
        await client.initialize()
        tools = (await client.list_tools()).tools
        assert all(t.annotations.readOnlyHint for t in tools)
        expected = {"list_examples", "example_plan", "check_agenda", "review_bibliography", "example_brief"}
        if args:
            expected.add("obs_status")
            report = await client.call_tool("obs_status", {})
            assert report.structuredContent["status"] == "unavailable"
            assert args[-1] not in str(report)
        assert {t.name for t in tools} == expected
        entries = await client.call_tool("list_examples", {})
        assert len(entries.structuredContent["examples"]) == 19
        year = await client.call_tool("review_bibliography", {"example":"review-2026"})
        assert len(year.structuredContent["entries"]) == 141
        plan = await client.call_tool("example_plan", {"example":"daf-01"})
        assert plan.structuredContent["minutes"] == 80
        brief = await client.call_tool("example_brief", {"example":"daf-01"})
        assert brief.structuredContent["repeats"] == 12
        assert brief.structuredContent["cues"][2]["handoff"] == "same_role"
        assert (await client.call_tool("example_brief", {"example":"../outside"})).isError
        sources = await client.call_tool("review_bibliography", {"example":"daf-09"})
        assert len(sources.structuredContent["entries"]) == 14
        assert (await client.call_tool("example_plan", {"example":"../outside"})).isError
        assert (await client.call_tool("check_agenda", {"agenda":{"actions":[]}})).isError
        agenda = {"version":1,"title":"Demo","segments":[{"role":"Slides","label":"Show","minutes":2}]}
        result = await client.call_tool("check_agenda", {"agenda":agenda})
        assert result.structuredContent["minutes"] == 2
        at = await client.call_tool("check_agenda", {"agenda":agenda, "elapsed_seconds":119})
        assert at.structuredContent["position"]["remainingSeconds"] == 1
        for bad in (-1, True, "60", 0.5):
            assert (await client.call_tool("check_agenda", {"agenda":agenda, "elapsed_seconds":bad})).isError
        print(f"PASS {len(tools)} read-only MCP tools, SDK handshake and tool calls")


async def main():
    await check([])
    with TemporaryDirectory() as root:
        await check(["--obs","--config",str(Path(root)/"missing.json")])


if __name__ == "__main__":
    asyncio.run(main())
