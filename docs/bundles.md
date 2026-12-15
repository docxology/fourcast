# Stream Bundles

A version 1 bundle is a portable JSON agenda. It carries a show title, segment labels, logical scene roles and durations. There are no fields for credentials or commands. Loading a bundle cannot change OBS settings, install files, run scripts or enable outputs.

## Load an example

Choose **Bundles** to load a built-in plan or inspect a local JSON file.

| Example | Format |
| --- | --- |
| [Guest interview](../src/fourcast/static/examples/interview.json) | Opening, two speakers, a presentation and questions. |
| [Roundtable](../src/fourcast/static/examples/roundtable.json) | Repeated visits to a discussion with a holding break. |
| [ReviewStream](../src/fourcast/static/examples/review.json) | An 80-minute annual review with twelve short reviews and two deep dives. |

Inspect the agenda and assign each role to a scene. Rehearsal recognizes matching sample roles. Real shows require manual selection. Loading replaces the local rundown and resets the segment clock. It preserves any current run log and leaves OBS unchanged. A missing scene must be rebound before use.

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

Save UTF-8 JSON up to 128 KiB. Use 1 to 256 segments. Durations are whole minutes from 1 to 1440. Roles are case-sensitive, single-line text up to 40 UTF-16 code units. Titles and labels allow up to 80. Additional fields are rejected. The parser treats text as data.

In **Rundown**, the list icon opens the editor. Rename, reorder, add or remove segments and select scenes. Saving resets the timer and selects the first item. **Next** selects a segment. **Cue** sends it to Preview. The countdown shows overtime with a plus sign. The timer never takes a scene or stops an output.

**Export bundle** generates reusable Shot 1, Shot 2 and similar aliases for distinct scene IDs. Repeated uses retain the same alias. Only the title, segment labels, aliases and durations leave the tab. Review free text for personal details before sharing.

## Keep a run log

**Start clock** starts a local wall clock. **Mark** records the currently selected segment as a draft chapter, independently of the scene on Program. Open **Log** for custom chapters and private notes. Export text for chapters alone or JSON for all entries. Verify the offsets against the final recording, especially after pauses, edits or a clock change.

The plan, bindings and log are scoped to the current tab, mode, collection and profile. Reloading retains the saved plan and log in the same tab. The segment timer resets. Save exports before closing the tab, restarting the service or switching to a new show. Log files may include private notes and cannot be imported as bundles.
