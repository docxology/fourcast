# Local browser HTTP contract

The [HTTP handler](../../src/fourcast/server.py) binds the browser desk to the
launcher-provided origin. Reads of packaged assets use a fixed allowlist.
Desk and presentation POST requests require the launch origin and their
respective session key. POST requests require a JSON object, `Content-Type: application/json`, and a positive `Content-Length` of at most 8,192 bytes. Invalid request bodies return 400.

| Route | Purpose |
| --- | --- |
| `GET /catalog.json` | Return the public packaged agenda catalog. |
| `GET /fork/{id}.zip`, `GET /kits/library.zip` | Export a fixed example or the packaged library. |
| `GET /kits/synthobs.zip`, `GET /kits/synthobs.jpg` | Serve the prepared SynthOBS package and its opening image. |
| `GET /aii-2026/watch-list.html`, `GET /aii-2026/host-guide.html`, `GET /aii-2026/cue-slates.html` | Serve the Institute recording index, host guide and audience slates. |
| `GET /aii-2026/lecture-guide.html` | Serve the narrated edition's reading copy, module notes and recording references. |
| `GET /aii-2026/lecture.json`, `GET /aii-2026/modules.json`, `GET /aii-2026/aii-screening.json` | Serve the editable lecture, module data and exact screening agenda. |
| `GET /review-2026`, `GET /review-stage` | Return the public reading copy and, for a configured review session, the presenter view. |
| `POST /state`, `POST /meters`, `POST /snapshot` | Read desk state, separately sampled meter data, and a requested preview image. |
| `POST /launch`, `POST /lesson` | Fetch the launcher-selected plan or a named, verified lesson asset for a rehearsal. |
| `POST /action` | Attempt a guarded desk command in the selected mode and read back the resulting state. |
| `POST /review-probe`, `POST /review-step` | Check or present a prepared ReviewStream card in a configured review session. |

The action route accepts a ticket issued with the observed state and the
matching guard. A ticket is single-use and expires after five seconds.
The desk and presenter share a bounded admission window, returning 429 when
the console stays busy. A refusal may return 409. A 503 after a command can
mean the outcome is unconfirmed, so inspect the current OBS state before
trying again. The [recovery guide](../operations.md#output-operations-and-recovery)
and [command lifecycle](../manuscript/03_commands.md) describe that readback.
