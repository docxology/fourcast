# FourCast architecture

FourCast runs on the operator's computer. A browser tab contains one workspace. A local Python service translates a limited set of operations into either changes to a simulated show or authenticated OBS requests.

## Four parts of a show

| Stage | Operator's job | Owning modules |
| --- | --- | --- |
| Plan | Inspect a bundle, bind scene roles and edit the rundown. | `bundles.mjs`, `workspace.js`, `rundown.js` |
| Rehearse | Try transitions, mixer moves and timing on a generated set. | `rehearsal.py`, `desk.js` |
| Operate | Check Preview, take a scene, adjust audio and monitor delivery. | `desk.js`, `mixer.js`, `crop.js`, `console.py`, `crop.py` |
| Review | Save chapter marks and operator notes for the edit. | `workspace.js`, `bundles.mjs` |

Python sources live in [src/fourcast](../src/fourcast). The browser uses native modules in [static](../src/fourcast/static). No Node build, CDN or remote service is required to run the installed application.

## One command through the system

1. The launcher selects a mode and constructs a link. Rehearsal uses generated imagery and an in-memory model. Monitor, Test and Control use `link.py` and `obs.py` to connect locally.
2. The bridge in `server.py` serves an explicit asset list. The authenticated tab reads state, fetches snapshots and samples meter levels. The same authenticated origin can retrieve an optional launch plan through a dedicated POST. Local files never enter the asset list. A separate OBS event connection keeps meter traffic away from the command channel.
3. `Console` computes a fingerprint of the observed show, including its connection generation, scene order, names and Preview items. Test checks the current output and show context again before a mutation. The bridge issues expiring, single-use tickets. A button submits an action with its ticket and the state the operator saw.
4. The server serializes changes and checks the ticket. The console checks mode, expected context and the operation's preconditions. A crop also checks scene and source identity, lock, visibility and geometry before writing.
5. The response refreshes the workspace. If a command loses its reply, check OBS manually. There is no automatic replay. OBS can change between independent requests, so a successful check cannot guarantee that an external operator left the scene untouched.

## Public data and the local switcher

The catalog in `kits.py` is the source of allowed examples for browser downloads, CLI choices, deterministic ZIP exports and the [MCP service](mcp.md). A kit is built from packaged files. Its contents never depend on local scene state. The browser uses `GET /catalog.json`, `GET /fork/ID.zip` and `GET /kits/library.zip` with an exact ID allowlist. Imported files cannot extend it.

The optional stdio service is a separate process. Its only OBS integration is an explicit read-only status projection. The one-shot reader and dashboard share scene validation. Commands use a single scene-list response for both identities. A snapshot compares guards across capture. The desk counts attempted writes before transport so a later refusal can be classified as unconfirmed. A failed state observation revokes outstanding action tickets. These checks cannot detect every intervening change inside a shared source.

## Extending the app

A panel should have a clear owner, an accessible name, a disconnected state and a rehearsal example. Register its assets in the server allowlist. Keep show data and operator preferences separate. Add a new command only through a small, typed set of arguments checked on the server. Cover both permission denials and state changes while the operator is deciding. See [Contributing](../CONTRIBUTING.md).

A production can keep its own launcher, real agendas, device choices, artwork, collection exports and integrations in a separate deployment. Install a reviewed revision of FourCast as a dependency. Import a local plan and bind it to the current collection at show time. The public example plans work independently of any deployment.

## Workspace state

The tab store in `session.js` falls back to memory on storage failure. `panels.mjs` validates layouts, queue data and restored selections. `tools.js` manages operator checks, questions and local navigation. `logbook.mjs` handles clock arithmetic and export validation. These local features never issue an OBS action. The optional YouTube links open externally on request.

## Roadmap

| Next capability | First useful increment | Acceptance check |
| --- | --- | --- |
| Custom layouts | Add named variations to the existing presets and portable layouts. | Import a layout on a second machine without device identifiers. The operator can always see Program and output state. |
| Show preparation | Extend the operator checklist with source-specific observations. | An incomplete checklist remains actionable with no OBS writes. |
| Audience questions | Explore an optional read-only chat adapter for the existing manual queue. | Disconnecting chat leaves controls responsive. No message can execute a command or appear on Program automatically. |
| Annual reviews | Import a bibliography and group works into short reviews and deep dives. | Check duplicates, unresolved identifiers and total time before replacing a plan. Keep citations with the export. |
| Post-show handoff | Extend manual timestamp corrections and constant offsets to multiple edit intervals. | The operator can correct offsets and exclude private notes before sharing. |
| Collaboration | Design a limited, read-only companion view with separate authorization. | A viewer receives only approved fields and can never send operator commands. |

These are design targets. The current release runs locally for one operator. It includes the bundled rehearsal, OBS controls, editable agenda, timer and exports described in the [operator guide](operations.md).

## Lesson playback

A lesson binds one manifest to the exact agenda digest and one segment index. Rehearsal uses tab-local Blob URLs from the file picker or an authenticated POST for three fixed assets. Each command-line asset is rehashed before delivery. No file route accepts a pathname. The browser revokes object URLs on replacement. Playback follows a confirmed rundown cue and take. Tab interruption invalidates the armed cue.

Offline Test resolves a single enabled Media Source in an independently bound scene. The operator prepares its file in OBS. FourCast checks its local path against the verified pack, watches file identity and samples the media state. Moving cursor values stay outside the normal scene guard. A media command needs the existing guard, one-use ticket, active Program identity and matching input. The bridge checks the requested state after the write. The same recovery panel covers lost media acknowledgments and uncertain cuts. See the [operator procedure](lessons.md).
