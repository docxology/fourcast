# Stream Bundles

A version 1 bundle is a portable JSON agenda. It carries a show title, segment labels, logical scene roles and durations. There are no fields for credentials or commands. Loading a bundle cannot change OBS settings, install files, run scripts or enable outputs.

## Load an example

Choose **Bundles** to load a built-in plan or inspect a local JSON file.

| Example | Format |
| --- | --- |
| [Lightning talk](../src/fourcast/static/examples/lightning.json) | Five minutes. Opening, result and one takeaway. |
| [Product demo](../src/fourcast/static/examples/demo.json) | Ten minutes. Demonstration, objection and next step. |
| [Hands-on workshop](../src/fourcast/static/examples/workshop.json) | Twenty minutes including a five-minute independent exercise. |
| [Institute video archive review](../src/fourcast/institute-2026.md) | `aii-2026` runs 120 minutes. Use **Watch list** for 166 public recording links and **Host guide** for discussion prompts and cue slates. |
| [A year in 130 papers](reviewstream.md) | `review-2026` runs 120 minutes. Open the presenter from Bundles for a clean audience window and 141 timed works. |
| [DAF ReviewStream episodes](reviewstream.md#nine-forkable-agendas) | `daf-01` through `daf-09` preserve nine 80-minute agendas from December 15. |
| [Guest interview](../src/fourcast/static/examples/interview.json) | Opening, two speakers, a presentation and questions. |
| [Roundtable](../src/fourcast/static/examples/roundtable.json) | Repeated visits to a discussion with a holding break. |
| [SynthOBS](../src/fourcast/static/examples/synthobs.json) | A seven-part, 18-minute solar-wind show with [audience graphics and host cues](../src/fourcast/solar/README.md). |
| [Current solar wind](../src/fourcast/static/examples/synthobs-current.json) | [Managed SynthOBS reader](../src/fourcast/solar/CURRENT.md), rehearsal images and a timed return from local standby. |
| [ReviewStream](../src/fourcast/static/examples/review.json) | An 80-minute annual review with twelve short reviews and two deep dives. |

Inspect the agenda and assign each role to a scene. Rehearsal recognizes matching sample roles. Real shows require manual selection. Loading replaces the local rundown and resets the segment clock. It preserves any current run log and leaves OBS unchanged. A missing scene must be rebound before use.

For `review-2026`, **Fork ZIP** includes host and audience reading copies, source records and draft stream copy. The interactive presenter is available separately via `fourcast --example review-2026 --export-review presenter.html`. Its cards belong to the December 16 edition. Editing an agenda leaves the deck untouched.

## Author a plan

```json
{
  "version": 1,
  "title": "Studio visit",
  "segments": [
    {"role": "Host", "label": "Welcome", "minutes": 2},
    {"role": "Demo", "label": "Walkthrough", "minutes": 10},
    {"role": "Host", "label": "Questions", "minutes": 5}
  ]
}
```

Save UTF-8 JSON up to 128 KiB. Use 1 to 256 segments. Durations are whole minutes from 1 to 1440. Roles are case-sensitive, single-line text up to 40 UTF-16 code units. Titles and labels allow up to 80. Additional fields are rejected. Both readers trim outer whitespace and reject control characters, line separators and unpaired surrogates. They accept an optional UTF-8 byte order mark. The binding digest includes the original bytes, even the mark and whitespace.

In **Rundown**, the pencil icon opens the editor. Rename, reorder, add or remove segments and select scenes. Saving resets the timer and selects the first item. **Next** selects a segment. **Cue** sends it to Preview. The countdown shows overtime with a plus sign. The timer never takes a scene or stops an output.

**Export bundle** generates reusable Shot 1, Shot 2 and similar aliases for distinct scene IDs. Repeated uses retain the same alias. Only the title, segment labels, aliases and durations leave the tab. Review free text for personal details before sharing.

## Keep a run log

**Start clock** starts a local wall clock. **Mark** records the currently selected segment as a draft chapter, independently of the scene on Program. Open **Log** for custom chapters and private notes. Export text for chapters alone or JSON for all entries. Verify the offsets against the final recording, especially after pauses, edits or a clock change.

The plan, bindings and log are scoped to the current tab, mode, collection and profile. Reloading retains the saved plan and log in the same tab. The segment countdown resumes its saved running or paused state. A clock change during a reload can affect elapsed time. Save exports before closing the tab, restarting the service or switching to a new show. Log files may include private notes and cannot be imported as bundles.

## Launch directly into a show

```sh
fourcast --bundle src/fourcast/static/examples/review.json
fourcast --mode test --bundle show.fourcast.json
fourcast --mode test --bundle show.fourcast.json --bindings local.fourcast-bindings.json
```

The first example assumes a source checkout. In simulation, matching role names can resolve immediately. With real OBS and an agenda alone, review each mapping in the binding dialog. If you dismiss the dialog or start working before the plan arrives, **Bundles → Resume launch bundle** reopens it. Use the editor to assign individual scenes to repeated roles, then save a new portable file and its local binding together.

### Prepare a pair

1. Open the target OBS collection in **Monitor** or **Test**. Load an agenda and assign the roles. In the editor, give each row its own scene as needed.
2. Choose **Bundles → Export bundle**. Preserve the downloaded JSON exactly as written.
3. In the same dialog choose **Save local bindings**. Save it beside the bundle outside the checkout. This second file contains the current profile, collection and scene UUIDs. Treat it as private.
4. Use both paths on the command line. A successful launch restores the agenda. It never selects a scene in OBS. Inspect **Preflight** and compare the actual pictures before cueing.

| Binding field | Contract |
| --- | --- |
| `profile` | Exact OBS profile name |
| `collection` | Exact OBS scene collection name |
| `scenes` | One scene UUID per segment in agenda order. Repeats are permitted. |
| `sha256` | Lowercase SHA-256 of the original bundle bytes, including any whitespace |

A mismatch in file bytes stops launch. This digest detects accidental pairing errors. It does not authenticate an author or verify a picture. A missing scene or wrong OBS context locks writes. Launching with a binding orders the scene panel by the first occurrence of each bound scene, then lists the others in their OBS order. Optional numeric cue keys follow the displayed order.

## Check progress without changing OBS

Each row shows planned start time from the beginning of the plan and its duration. These values stay fixed when a discussion runs over. Use **Mark done** or **Defer**, click again to undo, and open **Progress** to revisit an item. **Next pending** wraps to the first unmarked row after the last one.

Progress export contains the segment number, title, duration and decision. Treat titles as potentially sensitive. Portable bundles omit decisions. A new bundle replaces the current plan and its decisions, but keeps the separate run clock and log. Export before replacing an agenda. A reload in the same tab preserves the selected row, decisions, layout and run clock, and the segment countdown when tab storage is available. A replacement plan clears the current question queue, chat link and manual check marks. Use **Export previous queue** in Q&A to retrieve the last nonempty queue.

## Built-in media kits

Use `fourcast --list-examples` to find IDs and `fourcast --example NAME` to rehearse. **Fork ZIP** downloads an original agenda and plain-text run sheet. **Download library** provides the same assets for every show. The Solar Wind card also has a standalone media archive. To export one kit at the command line, run `fourcast --example workshop --export-library workshop.zip`. Choose a new destination. To verify timings after editing run `fourcast --check --bundle edited.json`.

Choose either an example or a bundle file. A saved binding still has to match the exact agenda bytes. A downloaded archive includes the original agenda. An exported portable copy from the running desk may use different role names and needs its own binding.

The SynthOBS kit contains four replay stills and one transparent overlay. FourCast adds four matching Image Sources in Rehearsal. Each supports visibility, crop and snapshot readback. In OBS, map roles to your own scenes and keep the operator window outside capture. Loading the JSON never loads a plugin, runs code, follows an external link or imports scene settings.
