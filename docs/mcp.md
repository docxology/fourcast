# FourCast for MCP clients

Use the optional [Model Context Protocol tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) to answer questions about public shows. The service runs over [standard input and output](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports). It opens no dashboard and has no OBS connection by default.

## Connect a local client

From a trusted checkout, run `uv sync --locked --extra mcp`. The client starts **fourcast-mcp** as a child process. In a client that accepts JSON server definitions, replace the absolute directory in this example with your own. On Windows you can point the command directly to the installed executable in the environment's Scripts directory.

```json
{
  "mcpServers": {
    "fourcast": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/fourcast", "run", "--locked", "--offline", "--extra", "mcp", "fourcast-mcp"]
    }
  }
}
```

The offline flag assumes installation already populated the cache. For a wheel installation, install the wheel with its `mcp` extra and supply its absolute `fourcast-mcp` path as the command with an empty argument list. A terminal waiting silently for a request is expected. The client negotiates the session and lists tools. No credentials or browser URL belong in the client configuration.

| Tool | Input | Useful answer |
| --- | --- | --- |
| `list_examples` | `{}` | Public IDs, titles, durations, counts and roles |
| `example_plan` | `{"example":"daf-01"}` | Eighteen cues with minute offsets and repeated roles |
| `example_brief` | `{"example":"daf-01"}` | Cue-by-cue checks, planned start and end minutes, twelve repeated roles. Local bindings stay private. |
| `review_bibliography` | `{"example":"review-2026"}` | 141 timed works in [show order](reviewstream.md), with credits, original links and audience prompts |
| `review_bibliography` | `{"example":"daf-01"}` | Fourteen source records, snapshot time and original catalog link |
| `check_agenda` | `{"agenda":{"version":1,"title":"Welcome","segments":[{"role":"Opening","label":"Start","minutes":1}]},"elapsed_seconds":45}` | Normalized timing, adjacent role repeats and 15 seconds left in cue 1 |
| `obs_status` | `{}` | Optional redacted switcher observations, available only with `--obs` |

For example, ask which paper follows catalog item 233, what minute it starts, and whether the scene changes. The first episode moves to item 196 at minute eight. Both rows use Slides. The tool can identify the intended change. The presenter must still advance the deck.

For `review-2026`, `example_plan` reports whole minutes for the 31 desk cues. `review_bibliography` gives each work its own `start` and exclusive `end` in elapsed seconds and its one-based `cue`. The intervals between works include introductions, discussion and the break. Use `fourcast --example review-2026 --check --at 01:53:00` to see a single card. The public records cannot tell you what actually aired.

## Allow a local observation

Append `--obs` to the server arguments on the OBS host and restart the client session. Use the optional `--config` path only at process launch. The tool accepts no host, file, credential or WebSocket method from the caller. It opens one short-lived authenticated loopback connection per observation.

For `check_agenda`, omit `elapsed_seconds` for the full schedule and repeat summary alone. An optional integer from 0 through 35999999 adds `position` with the current cue, remaining time and next cue number. The exact end belongs to the following cue. At the show end both cue fields are null. Keep private maps on the local CLI. The [operations guide](operations.md) describes field names and mapping checks.

The same diagnostics are available without an MCP client through `fourcast --doctor`. Two samples check scene identities and observed output flags. A changing context reports **unstable**. **Locked** means a monitored condition inhibits Test. **Studio_off** means the desk cannot cue. **Unavailable** indicates a connection or configuration problem. **Observed** means the two samples agreed on the checked context. A null camera or replay flag is unknown. Confirm native controls before action. Command-line diagnostics return 0 for observed, 1 for other reports and 2 for invalid arguments.

Diagnostics omit names, UUIDs, credentials, paths and images. Even aggregate status can disclose activity. Enable it only with a trusted client. Public tools return the agenda text you supply. Keep bindings and private show notes out of prompts. The service has no path for Cue, Take, output changes, shell execution, downloads or arbitrary RPC. Use the [operator workflow](operations.md) for changes.

## Verify the transport

Build a wheel and install it with the optional extra in a fresh environment. Run `python scripts/check_mcp.py` with that environment's Python. The script starts two stdio sessions using the SDK. It verifies the tool list, timing, references, invalid payloads and an unavailable configuration. The second session uses a temporary missing file so the check needs no OBS host.
