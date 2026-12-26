# FourCast operator library

If you are sitting at OBS, start with [the short run sheet](run-sheet.md). Keep the operator tab and these notes outside any captured display. The default command opens a simulated show.

| What you need | Guide |
| --- | --- |
| Watch the films or use a prepared lesson | [FourCast in Action](in-action.md) · [Media workflow](lessons.md) |
| Compare a recording with the edit and lesson | [Offline review in FourCast Replay](replay.md) |
| Navigate by keyboard and recover a command | [Desk ergonomics](desk-ergonomics.md) |
| Cite the study and repeat its three experiments | [Zenodo paper](https://doi.org/10.5281/zenodo.25303666) and [reproduction guide](manuscript/README.md) |
| Run the two-hour review or fork one of nine longer episodes | [ReviewStream 2026](reviewstream.md) |
| Connect a read-only assistant | [MCP setup and verification](mcp.md) |
| Follow an operator or authoring skill | [Operator](../skills/fourcast-operator/SKILL.md) and [bundle author](../skills/fourcast-bundles/SKILL.md) |
| Compare cue counts and wind samples | [Quantitative examples](manuscript/02_shows.md) |
| Run a solar-wind show with recorded or current observations | [SynthOBS host guide](../src/fourcast/solar/README.md) |
| Arrange the workspace, run Q&A and edit timestamps | [Desk guide](desk.md) |
| Reproduce property tests and browser interruptions | [Offline audit](testing.md) |
| Test the dashboard with a real, idle OBS session | [Setup and recovery](operations.md) |
| Run a timed show or pick up deferred items | [Run sheet](run-sheet.md) |
| Prepare an agenda with a different card for each work | [Bundles and machine-local bindings](bundles.md) |
| Practice transitions and check what changed | [Rehearsal experiment](manuscript/05_exercise.md) |
| Calculate an exact crop and trace input vs output audio | [Picture and sound](manuscript/04_preflight.md) |
| Inspect the local API and OBS channels | [Interface index](api/README.md) · [Illustrated interface](manuscript/00_c_interfaces.md) |
| Reproduce a command with uncertain completion | [Controlled experiment](manuscript/03_experiment.md) and [recovery policies](manuscript/03_recovery.md) |
| Investigate stale commands or an uncertain take | [Command lifecycle](manuscript/03_commands.md) |
| Build the PDF, site and standalone manuscript | [Manuscript sources and render instructions](manuscript/README.md) |
| Extend the dashboard | [Architecture and roadmap](architecture.md) |
| Verify a code change | [Contributing](../CONTRIBUTING.md) |
| Work with sensitive material | [Security and operator privacy](../SECURITY.md) |

## Choose the smallest useful scope

| Session | Real OBS reads | Real scene and mixer writes | Real output commands |
| --- | --- | --- | --- |
| Default rehearsal | No | No | No |
| Monitor | Yes | No | No |
| Test | Yes | Only while monitored outputs appear idle | No |
| Control | Yes | Yes, including during a broadcast | No |
| Control with `--outputs` | Yes | Yes | Yes, with confirmation |

**Test operates real OBS.** Its interlock applies to requests through this bridge. Native OBS, hotkeys and other clients retain their own authority. Use a dedicated scene collection, leave external controls unattended only when safe and check output indicators in OBS itself.

## Repository-standard documentation

- [Documentation index](documentation-index.md) — complete index of documents under `docs/`.
- [Repository standard](repository-standard.md) — the docxology public-repository standard followed here.
- [Verification](verification.md) — exact reproducible verification commands and what they prove.
- Guides: [getting started](guides/getting-started.md), [testing](guides/testing.md), [manuscript rendering](guides/manuscript-rendering.md), [versioning and releases](guides/versioning-and-releases.md).
- [Manuscript](manuscript/README.md) · [API reference](api/README.md) · [Release notes v0.7.1](releases/v0.7.1.md)
