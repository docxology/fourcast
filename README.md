# FourCast

A local streaming workspace for **OBS Studio**. Plan a show, rehearse it in a browser, cue the next scene and keep a chapter log as you go.

[Read the paper (PDF)](https://zenodo.org/records/25303666/files/FourCast.pdf) · [Zenodo DOI 10.5281/zenodo.25303666](https://doi.org/10.5281/zenodo.25303666) · [Cite FourCast](CITATION.cff) · [Reproduce the experiments](docs/manuscript/README.md)

![FourCast in rehearsal with the ReviewStream rundown and simulated audio meters](docs/fourcast.png)

The name plays on *forecast*. The tetrahedron mark nods to William Blake's fourfold vision. Its four faces stand for planning, rehearsal, operation and review.

[Operator library](docs/README.md) · [ReviewStream 2026](docs/reviewstream.md) · [MCP](docs/mcp.md) · [Run sheet](docs/run-sheet.md) · [Field guide and rendering](docs/manuscript/README.md)

## Start a rehearsal

Use Python 3.11 or newer. With [uv](https://docs.astral.sh/uv/), run this directly from the repository.

```sh
uvx --from git+https://github.com/docxology/fourcast.git fourcast
```

Or clone the source and use the included lockfile.

```sh
git clone https://github.com/docxology/fourcast.git
cd fourcast
uv sync --locked
uv run --locked fourcast
```

Standard Python installations can also run `python -m pip install .` in a virtual environment, then `python -m fourcast`.

A local bridge opens a tab in your default browser. Keep the terminal open. The default show uses generated artwork, simulated sound levels and in-memory outputs. It works without an OBS installation, a channel account or a streaming destination.

1. Choose **Bundles** to search 20 shows by title, episode or scene role. Select a title to load it or **Fork ZIP** to edit a copy.
2. Select a row in **Rundown** and press **Cue**. Check Preview, then try **Cut** or **Fade**.
3. Start the local clock, mark a chapter and add a note. Export the log or chapter text.
4. Press Control-C in the launcher terminal to close the bridge. Closing a browser tab alone leaves the bridge running.

## Rehearse the two-hour ReviewStream

**[A year in 130 papers](docs/reviewstream.md)** pairs a 31-cue rundown with a separate presenter and audience view. The December 16 edition covers 130 catalogued papers and 11 companion works. Nine two-minute spotlights let you ask for a prediction before showing the comparison.

```sh
uv run --locked fourcast --example review-2026
uv run --locked fourcast --example review-2026 --export-review presenter.html
uv run --locked fourcast --example review-2026 --export-library production.zip
```

The first command opens rehearsal. Go to **Bundles**, search `review-2026`, then **Open presenter deck**. The second writes a standalone page that works without the desk. The third packages the agenda, printable host script, reading list, source records and draft stream copy. Each export needs a new path.

Open **Audience window** and search for `#249` in the presenter. Select the hidden-king endgame, ask which move the viewer would play, then **Reveal comparison**. A card selection changes the audience picture immediately, including when its window is captured on Program. The deck clock is independent of the desk and OBS. See the [show clock and recovery drill](docs/reviewstream.md#show-clock).

Use **J** and **K** to step through papers, companion works or the full timed show. In a bound Offline test, [Paper desk](docs/reviewstream.md#follow-the-presenter-in-offline-obs) can follow each selection in OBS, check scene artwork and stop on an unexpected change.

## Try an interrupted handoff

Run `fourcast --example synthobs` from an installed checkout. Select cue 03, start its timer and choose **Pin cue**. Browse cue 04 or open Q&A. **Return to 03** restores the paused segment timer. Read the actual title before cueing. The pin, return and clock controls stay local.

For a paper change inside the same scene, run `fourcast --check --example daf-01 --at 00:08:00`. The report identifies cue 03, the remaining time and the repeated Slides role. See the [operator exercise](docs/desk-ergonomics.md) and [research on reminders and timing](docs/manuscript/README.md).

Run `fourcast --example daf-01 --export-brief rehearsal.html` and open the new file in a browser. Print it or check off the cues offline. At minute eight the title changes while the Slides role stays the same. Read the title inside the picture before taking another scene. Every exported show ZIP includes its own `rehearsal.html`.

When you supply a local map alongside a bundle, the sheet compares actual assignments instead of roles. It leaves out the scene identifiers, profile and collection. Treat agenda titles and notes as private until reviewed. The export refuses to overwrite an existing file.

In the dashboard, use the arrow keys in **Rundown** to browse pending cues. Enter selects a row. If a command is unconfirmed, FourCast pauses writes in this tab. Check both pictures before acknowledging. [Keyboard and recovery guide](docs/desk-ergonomics.md)

## Review a recorded show

[FourCast Replay](docs/replay.md) synchronizes recordings of the desk and OBS Program with a finished DemoCreate film and its lesson. Compare the same moment in two edits, loop a handoff and export timestamped notes. Build the offline page with `fourcast-replay review.json --out replay.html`.

## Fork a show

| Try this | What you get |
| --- | --- |
| `fourcast --example lightning` | A five-minute talk with three cues |
| `fourcast --example demo` | A ten-minute walkthrough with a question break |
| `fourcast --example workshop` | A twenty-minute lesson with a timed exercise |
| `fourcast --example aii-2026` | Two-hour [Institute video archive review](src/fourcast/institute-2026.md) with a public watch list and cue slates |
| `fourcast --example aii-screening` | [Narrated Institute ReviewStream](src/fourcast/institute-2026.md#screen-the-narrated-edition) with a modular LectureCreate script and timed screening agenda |
| `fourcast --example review-2026` | A two-hour [annual broadcast with individual cards](docs/reviewstream.md) |
| `fourcast --example daf-01` | The first of [nine DAF ReviewStream 2026 episodes](docs/reviewstream.md) |
| `fourcast --example synthobs` | A solar-wind replay with an interruption drill |

Use `fourcast --list-examples` to see all formats. Run `fourcast --export-library Shows.zip` for agendas, run sheets, source records, licenses and the Solar Wind kit. Add `--example demo` to export one folder. Check a fork with `fourcast --check --bundle my-show.json`. These commands run without OBS.

## Work with an assistant

The optional [stdio MCP server](docs/mcp.md) supports public example discovery, timing, source lookup and inline validation. Run `uv run --extra mcp fourcast-mcp` from a checkout. A host can opt in to a redacted OBS check. Two portable skills cover [show preparation](skills/fourcast-bundles/SKILL.md) and [OBS operation](skills/fourcast-operator/SKILL.md).

## FourCast in Action

**[Watch Within the Wind on YouTube](https://youtu.be/8RNEMBwJDHw)** · 10 minutes · English captions · CC BY

Why does the SynthOBS lock score rise as the solar wind slows? Follow a reading from the phase dial to a film playing inside its own Program monitor. [Open the screening guide](examples/within-the-wind), [download the narrated MP4](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-Narrated.mp4) or [rehearse the screening](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-FourCast.zip) with captions, a four-row agenda and a timed return to Discussion.

[Watch the operator walkthrough and full show](docs/in-action.md) or rehearse any of the sixteen original examples with its own narrated video. Each lesson comes with captions, a transcript, a poster and an exact agenda match. The player runs locally. Download the lesson library first and run these commands from its root.

```sh
fourcast --example synthobs --lesson-pack lessons/synthobs --check
fourcast --example synthobs --lesson-pack lessons/synthobs
```

Choose **Media → Select lesson**, cue the third row and check Preview. Cut to the lesson, then cue the return to Discussion. See [Play a lesson](docs/lessons.md) for local files, speaker checks, repeated scenes and native OBS setup.

## Host a solar-wind show with SynthOBS

```sh
fourcast --example synthobs
fourcast --export-synthobs Solar.zip
```

The first command opens an 18-minute rehearsal. The second command writes the public offline kit without connecting to OBS. Or choose **Bundles → SynthOBS · Solar wind** and download the media kit directly in the desk.

![SynthOBS replay showing measured speed, model values and the previous hour of wind readings](src/fourcast/solar/wind.jpg)

[Follow the host cues](src/fourcast/solar/README.md) · [View the agenda](src/fourcast/static/examples/synthobs.json) · [Use SynthOBS for current readings](https://github.com/docxology/SynthOBS)

### Current NOAA observations

The separate [current solar wind bundle](src/fourcast/solar/CURRENT.md) uses four dedicated Browser Sources, local standby and credits. With SynthOBS 1.619.2 installed in the same environment and OBS idle in Studio Mode, run

```sh
fourcast --mode test --example synthobs-current --solar-reader
```

This starts a single local reader for the graphics and the desk. Check speed and UTC before taking a scene. Test locks output commands. Run `fourcast --example synthobs-current` for a network-free rehearsal with clearly marked replay images. Download the show and setup guide with `fourcast --example synthobs-current --export-library Current.zip`.

## Customize the desk

Press **⌘ K** or **Ctrl K** to search the local tools. Use **Desk settings** for Studio, Interview or Presentation layouts. Reorder or hide modules, then export a layout to reuse on another computer.

- **Preflight** combines observed show state with your own resettable checks.
- **Rundown** shows whether the selected scene is queued, current or still waiting. Timers and progress survive a same-tab reload when storage is available.
- **Q&A** holds a private question queue with pin, answer, reopen and export controls. You can open YouTube separately and copy a question into the queue.
- **Log** supports pause and resume, search, edits, removal undo and a recording offset preview. Only chapter entries go into chapter text.
- **Action history** distinguishes accepted requests from busy, refused or unconfirmed changes. Read native Program before repeating a transition.

See the [desk guide](docs/desk.md) for a walkthrough and the [offline audit](docs/testing.md) for reproducible checks.

## Connect to OBS

Enable the authenticated OBS WebSocket server and keep the dashboard off captured displays. Begin with Monitor. These commands assume the installed `fourcast` executable. Prefix them with `uv run --locked` in a source checkout.

| Command | Scope |
| --- | --- |
| `fourcast` | Rehearse with synthetic scenes and a simulated mixer. |
| `fourcast --doctor` | Compare two read-only OBS observations and exit without opening a browser. |
| `fourcast --mode monitor` | Read OBS and work on a local agenda. OBS mutations are refused. |
| `fourcast --mode test` | Operate an idle OBS session. Output commands stay locked. Detected output activity inhibits further writes. |
| `fourcast --mode control` | Control real scenes, Preview items and shared audio. Output commands are locked. |
| `fourcast --mode control --outputs` | Also allow individual confirmed output operations including streaming. |

**Control changes real OBS.** A take changes Program. Mute and gain affect every use of that input. The images are periodic scene snapshots. Check the native Program pane and actual delivery independently. Stopping FourCast leaves OBS outputs alone.

## Run a prepared show

Open a dedicated collection with idle outputs. Launch with an agenda and choose its scene bindings in the browser.

```sh
fourcast --mode test --bundle show.fourcast.json
```

Open **Preflight** to check the session and cue list. Each row in **Rundown** shows its planned start and duration. **Next** advances the agenda. Only **Cue** sends that segment to Preview. Confirm the picture, then take. Mark items done or deferred and export a progress file. For future sessions, [save a local binding](docs/bundles.md#prepare-a-pair) with the exported plan.

**Test mode changes real scenes and shared inputs.** FourCast cannot disable native OBS controls, hotkeys or other clients.

## Explore

- [Operator guide](docs/operations.md) covers setup, source cropping, audio, outputs and recovery.
- [Stream Bundles](docs/bundles.md) describes the portable agenda format, local bindings and log exports.
- [Architecture and roadmap](docs/architecture.md) describes the modules, boundaries and future work.
- [Contributing](CONTRIBUTING.md) explains the test and packaging checks.
- [Security](SECURITY.md) describes the local trust model and responsible reporting.

FourCast is an independent project. The first version provides a single-operator workspace. YouTube chat, multi-user control, automatic publication imports and hosted archives are future work.

## Citation and licensing

Daniel Ari Friedman (2026). *FourCast — What a cut can tell us about a live stream*. Zenodo. [10.5281/zenodo.25303666](https://doi.org/10.5281/zenodo.25303666).

The [expanded manuscript](docs/manuscript/README.md) asks when a cut becomes a new event for a viewer. Follow the [source notes](docs/manuscript/sources.md) or run the [worked models](scripts/observables.py) to compare what a status code, a scene pair and a reported judgment establish. The [first edition](https://doi.org/10.5281/zenodo.25259003) remains available.

[Source used for the paper](https://github.com/docxology/fourcast/tree/751ada8082453221d0820b5e5aef50e8cf41ef75) · [All editions on Zenodo](https://doi.org/10.5281/zenodo.25259002) · [Publication metadata and PDF checksum](docs/manuscript/publication.json)

The [software](LICENSE) is licensed under MIT. The [paper](https://zenodo.org/records/25303666) is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The DOI identifies the paper. For a reproducible software citation include the exact Git commit. The example catalog identifies external works and confers no rights to their full text.
