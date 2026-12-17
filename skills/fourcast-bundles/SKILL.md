---
name: fourcast-bundles
description: Design, validate, fork or audit portable FourCast show bundles and timed agendas, including DAF ReviewStream episodes, SynthOBS solar wind, interviews and workshops. Use for public example packaging and for preventing accidental disclosure of local show state.
---

# FourCast bundles

Use `fourcast --list-examples` or the MCP tool `list_examples`. Select a nearby format. `lightning`, `demo` and `workshop` occupy 5, 10 and 20 minutes. `daf-01` through `daf-09` each contain eighteen separate cues. `review` groups the same time budget into eight rows. `synthobs` includes offline replay media.

For `synthobs-current`, follow the [current wind setup](../../src/fourcast/solar/CURRENT.md). Rehearsal uses labeled replay images. Start the optional SynthOBS reader only for a requested current-data session. In Offline test check the UTC stamp, standby, the repeated wind role and local credits. Never put credentials or actual binding files in the fork ZIP.

## Check adjacent cues

Run `fourcast --example daf-01 --export-brief rehearsal.html` to print cue times and a check for each handoff. Use the read-only MCP tool `example_brief` for public plans. A repeated role is a prompt to check the actual mapping. Compare local assignments offline with `--bundle SHOW --bindings MAP --export-brief local.html`. The sheet can still reveal agenda titles. Keep it private.

## Make an editable fork

1. Export to a new destination with `fourcast --example demo --export-library demo.zip`. Keep its license. Edit the agenda JSON in the named folder. A run sheet and sources file are supporting documents.
2. Keep exactly version 1, a title and a list of 1–256 segments. Each segment has only role, label and minutes. Use 1–1440 whole minutes. Keep labels and the title within 80 UTF-16 units, roles within 40, all on one line. Repeat a role to return to the same composition.
3. Run `fourcast --check --bundle SHOW`, or send public JSON to `check_agenda`. Use `--at HH:MM:SS` with `--check` to inspect a boundary. A supplied local map changes the repeat comparison from roles to scenes. Check start times, total duration, topic order and break length. Inspect the title and labels for local names and secrets before sharing.
4. Open `fourcast --bundle SHOW` in simulation. Map any custom roles to synthetic scenes. Verify first, last and adjacent break cues. For repeated roles, describe which slide the presenter must advance. Keep device setup separate.
5. Export a new local map after any byte change. Never distribute bindings, collection exports, launch keys, raw logs, credentials or recordings with a public example.

For a single 120-minute annual show choose `review-2026`. Use the [show clock](../../docs/reviewstream.md) and check all 141 source keys against the December 16 edition. Reconcile a fresh public catalog with `uv run --locked python scripts/check_review_year.py /path/to/works.json`. Preserve the distinction between catalog entries and reviewed papers. The desk has 31 cues. A survey cue spans multiple works. At 01:53:00 the exact agenda must identify #265. Use `--export-review presenter.html` with that example for the interactive deck and `--export-library show.zip` separately for the handouts. Keep host notes out of capture. Rehearse a comparison reveal, a missed work, the break, log recovery and the two-hour stop.

For the earlier nine DAF episodes, compare each Slides row with the episode's `sources.json` or `review_bibliography` results. A unique citation key identifies a catalog record. Review editorial eligibility separately. Preserve the cutoff date. For SynthOBS keep archived measurements, calculated model values and current telemetry distinct.

## Fit a film to the rundown

Use [Within the Wind](../../examples/within-the-wind) to practice pairing an external agenda with a finished film. Keep the screening agenda separate from the show depicted on screen. Verify that the film fits row 2, that the next row uses the intended return role and that all five byte digests match. A replacement edit needs fresh durations, chapter starts, captions, poster and digests. Changing the agenda also invalidates its binding. Do not share private authoring projects.

## Pair a portable lesson

Preserve v1 agenda bytes. Keep a six-file lesson folder separate from the agenda and check its digest and one-based segment with `fourcast --check --bundle SHOW --lesson-pack DIR`. Include `--bindings MAP` to verify the dedicated lesson scene offline. Use the [lesson format](../../docs/lessons.md) and [example gallery](../../docs/in-action.md). Verify credits, permission for voice and images, subtitle timing, a single audible lesson and a clean return. Ship only reviewed assets. Keep OBS bindings and working captures out of every kit.
