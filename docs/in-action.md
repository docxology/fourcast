# FourCast in Action

**[Watch the seven-minute walkthrough](https://github.com/docxology/fourcast/releases/download/demos-2026.1/synthobs.mp4)** · [Watch the full 18-minute show](https://github.com/docxology/fourcast/releases/download/demos-2026.1-full/synthobs-full.mp4) · [Download all 16 lessons](https://github.com/docxology/fourcast/releases/download/demos-2026.1/fourcast-lessons.zip) · [Get the recipes and captions](https://github.com/docxology/fourcast/releases/download/demos-2026.1/fourcast-production.zip)

How does a three-minute lesson fit into an eighteen-minute show? Follow the operator from a recorded hour of solar wind to a narrated explanation of phase and lock. Check the sound, return to Discussion, interrupt the display and verify the timestamp before showing the readings again. Both editions use the same continuous performance. Keep the film's selectable English captions on for the scientific terms.

## Within the Wind

[Watch on YouTube](https://youtu.be/8RNEMBwJDHw) · [Download the narrated film](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-Narrated.mp4) · [Rehearsal ZIP](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-FourCast.zip) · [Transcript and picture descriptions](../examples/within-the-wind/Transcript.md)

Why does the SynthOBS lock score climb as the wind slows? [Calculate the phase angle at 03:30](https://youtu.be/8RNEMBwJDHw?t=210), then [watch the desk appear inside its own Program monitor at 08:00](https://youtu.be/8RNEMBwJDHw?t=480). Download the MP4 to compare the score and isolated narration in a player with audio track selection. The [screening guide](../examples/within-the-wind) includes a separate fifteen-minute agenda. Use it for this ten-minute film. The handoff below is for the shorter Gateway lesson.

## Try the handoff

Unzip the lesson library. Run these commands from its root with FourCast installed. The browser reads the film and captions without connecting to a streaming service.

```sh
fourcast --bundle agendas/synthobs.json --lesson-pack lessons/synthobs --check
fourcast --bundle agendas/synthobs.json --lesson-pack lessons/synthobs
```

Use **Media → Select lesson** and press **Cue**. Confirm the image and duration in Preview. **Cut** brings the lesson to Program. Use **Cue return**, inspect Discussion and cut back. See the [playback guide](lessons.md) for OBS setup, captions and same-scene returns.

## Choose a format

Each 75-second companion presents one specific task. At 00:20 the operator takes a 30-second lesson, then returns to the desk. The agendas retain their original durations. Each ReviewStream example introduces the first featured publication from its own episode.

| Film | Lesson | Row | Agenda |
| --- | --- | ---: | --- |
| [SynthOBS · Solar wind](https://github.com/docxology/fourcast/releases/download/demos-2026.1/synthobs.mp4) | Solar wind through the gateway | 3 | [synthobs](../src/fourcast/static/examples/synthobs.json) |
| [Product demo](https://github.com/docxology/fourcast/releases/download/demos-2026.1-studio/demo.mp4) | Filter one task end to end | 2 | [demo](../src/fourcast/static/examples/demo.json) |
| [Guest interview](https://github.com/docxology/fourcast/releases/download/demos-2026.1-studio/interview.mp4) | A guest explains a map | 3 | [interview](../src/fourcast/static/examples/interview.json) |
| [Lightning talk](https://github.com/docxology/fourcast/releases/download/demos-2026.1-studio/lightning.mp4) | Show one result clearly | 2 | [lightning](../src/fourcast/static/examples/lightning.json) |
| [ReviewStream · Year in review](https://github.com/docxology/fourcast/releases/download/demos-2026.1-formats/review.mp4) | Make six reviews comparable | 2 | [review](../src/fourcast/static/examples/review.json) |
| [Roundtable](https://github.com/docxology/fourcast/releases/download/demos-2026.1-formats/roundtable.mp4) | Open the first round | 2 | [roundtable](../src/fourcast/static/examples/roundtable.json) |
| [Hands-on workshop](https://github.com/docxology/fourcast/releases/download/demos-2026.1-formats/workshop.mp4) | Work a scale example | 2 | [workshop](../src/fourcast/static/examples/workshop.json) |
| [DAF ReviewStream 2026 · 01 · Blake, vision and the lives of insects](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-1/daf-01.mp4) | Blakean Entomology | 2 | [daf-01](../src/fourcast/static/examples/daf-01.json) |
| [DAF ReviewStream 2026 · 02 · Active inference, learning and attention](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-1/daf-02.mp4) | Learning by looking | 2 | [daf-02](../src/fourcast/static/examples/daf-02.json) |
| [DAF ReviewStream 2026 · 03 · Games, observers and generative models](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-1/daf-03.mp4) | When policies interact | 2 | [daf-03](../src/fourcast/static/examples/daf-03.json) |
| [DAF ReviewStream 2026 · 04 · From a template to a reproducible review](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-2/daf-04.mp4) | Make a figure reproducible | 2 | [daf-04](../src/fourcast/static/examples/daf-04.json) |
| [DAF ReviewStream 2026 · 05 · Agent tools, skills and software ecologies](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-2/daf-05.mp4) | Replay a fixed classifier test | 2 | [daf-05](../src/fourcast/static/examples/daf-05.json) |
| [DAF ReviewStream 2026 · 06 · Cognitive integrity and public evidence](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-2/daf-06.mp4) | Claim, evidence, assumptions | 2 | [daf-06](../src/fourcast/static/examples/daf-06.json) |
| [DAF ReviewStream 2026 · 07 · Commitments, stewardship and recovery](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-3/daf-07.mp4) | Register two kinds of evidence | 2 | [daf-07](../src/fourcast/static/examples/daf-07.json) |
| [DAF ReviewStream 2026 · 08 · Broadcasts, books and visual storytelling](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-3/daf-08.mp4) | Find a moment in a talk | 2 | [daf-08](../src/fourcast/static/examples/daf-08.json) |
| [DAF ReviewStream 2026 · 09 · Across fields, from geometry to biology](https://github.com/docxology/fourcast/releases/download/demos-2026.1-review-3/daf-09.mp4) | Build a repeatable illusion | 2 | [daf-09](../src/fourcast/static/examples/daf-09.json) |

## Inspect your own takes

Keep the two original recordings, the recipe and the cue times for each performance. [Build a FourCast Replay page](replay.md) to compare the desk with OBS Program, loop a handoff and jump between edits at the same recorded moment. The source recordings stay local.

## How the films were made

The camera facing the operator records only the FourCast browser viewport. The audience view comes from an isolated instance of the OBS rendering engine, with Image Sources and a local Media Source. A local adapter connects FourCast Test to that engine. The desk shows periodic snapshots. The audience capture contains continuous frames from the native compositor. This exercise covers scene routing and local playback. It makes no claim about the OBS Studio desktop WebSocket transport, a live microphone, a streaming encoder or viewer delivery.

At minute five, the operator takes the Gateway lesson. The chart's axis label was revised during the session. The desk detected the changed file and displayed **Check source**. The operator could still leave the lesson. Both editions use the corrected opening chart and its narration for the first 30 seconds and continue with the captured Program feed. The companion edits cut to their corresponding original lesson masters at full resolution. The file in the public kit contains the finished chart.

The solar wind graphics show a replay of 61 archived NOAA SWPC observations from 15 December 2026. The speed is a measurement. Phase and lock are outputs of the SynthOBS model. [Inspect the data and reuse terms](../src/fourcast/solar/README.md).

## Make your own edition

1. Copy an agenda and choose the row where your video belongs. Build a [compatible lesson folder](lessons.md) or keep the provided one. The examples play without access to the authoring system.
2. Capture a clean desk and audience view in your own offline setup. Verify both recordings have the same time origin or update their offsets in the recipe.
3. Use [DemoCreate](https://github.com/docxology/democreate/blob/main/docs/fourcast.md) to edit the result. The production archive supplies cut lists, host text, subtitles, timing and credits. Replace the narration with your own delivery or use the supplied voice track. Keep host sound clear of the lesson window.
4. Compare the resulting picture, sound and chapter boundaries with your original. Keep local scene identifiers, access keys, private notes and raw captures outside anything you distribute.

The [release index](https://github.com/docxology/fourcast/releases/tag/demos-2026.1) groups the individual MP4 downloads. Each group includes checksums in its release notes.
