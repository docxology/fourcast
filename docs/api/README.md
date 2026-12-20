# FourCast interfaces

## Installed commands and external interfaces

| Entry point | Contract |
| --- | --- |
| `fourcast` | Starts a local browser desk, defaults to rehearsal, and also exports or inspects packaged shows. See the [CLI implementation](../../src/fourcast/__main__.py) and [operator guide](../operations.md). |
| `fourcast-replay` | Builds an offline review for a locally selected recording. See the [timing and input contract](../replay.md#timing-and-input-contract). |
| `fourcast-mcp` | Offers public example listings, plans, handoff briefings, bibliography and inline agenda checking over stdio. The optional OBS status tool returns a redacted read-only observation. See [MCP setup and verification](../mcp.md). |
| OBS WebSocket | The [OBS adapter](../../src/fourcast/obs.py) uses loopback. The selected desk mode governs the command and monitoring requests described in the [operator guide](../operations.md). |

## Application interfaces

The [browser HTTP contract](http.md) maps the desk, presentation and packaged
asset routes to their owning code. The [command lifecycle](../manuscript/03_commands.md)
explains outcome uncertainty and the state checks around a Take.

The [public agenda and local binding guides](../bundles.md) cover version 1
agenda JSON, the original-byte binding digest, and the launch and run-log
boundary. [Lesson playback](../architecture.md#lesson-playback) describes how a
lesson manifest binds to one agenda segment. The [replay contract](../replay.md)
covers the offline reader and its local assets. The [study's render guide](../manuscript/README.md#build-the-paper)
describes the PDF, site and standalone HTML outputs.

Within the application, [console.py](../../src/fourcast/console.py) owns desk
state and accepts guarded commands. [obs.py](../../src/fourcast/obs.py) and
[rehearsal.py](../../src/fourcast/rehearsal.py) provide the real and simulated
switcher adapters. [kits.py](../../src/fourcast/kits.py) supplies the packaged example catalog to
browser downloads, CLI choices, ZIP exports, and the MCP service.
