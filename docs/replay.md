# Review a recorded show in FourCast Replay

A cut can look perfectly timed in the finished film even when it took a minute to prepare. Replay puts the recorded FourCast desk next to the recorded OBS Program picture. You can inspect the cue, watch the take and switch to the edited film at that instant. It runs offline with no server, OBS session or streaming credentials.

## Review a take

1. Open the generated HTML in a desktop browser that plays local H.264 and AAC. Keep the folder structure intact. Start with **Compare**. Use **Desk** or **Program** to enlarge either picture.
2. Select a Preview row in **Scene changes**. Check what remained on Program. Select the following Program row and press **R** to loop two seconds before through three seconds after the change. Press **R** again to leave the loop.
3. Choose **Edit** to see what the audience of the film saw. **Lesson** jumps to the insert if needed, plays the original pack picture and returns to Edit when the lesson ends. Audio and captions always follow the finished edit. After a jump, Replay briefly adjusts the speed of the silent feeds to catch up with the edit. Pause for a frame inspection. Read any edition note under the transcript before interpreting differences.
4. Select **Chapters** for the narrative or **Edit cuts** for individual picture sources. A solid diamond marks a Program change. A hollow diamond means the edit jumped to a different source time. An **Edit join** row restores the incoming bus state without counting it as a take.
5. Search the transcript, jump to a phrase and use **Notes** to record a decision. Export the notes before closing the tab. The JSON includes the film ID, video SHA-256, edit and source milliseconds, view and text. It can contain private material.

When two editions use the same pair of recordings, **T** jumps to the corresponding source moment in the other edition. The option appears only where the footage overlaps. For repeated excerpts the first match wins. You can also select a matching title at the top of **All films**. A link such as `replay.html#demo@19500` opens the demo at 19.5 seconds of **edit** time.

| Key | Action |
| --- | --- |
| Space, ←, → | Play or pause, back or forward five seconds |
| J, L | Previous or next row in the selected cue list |
| Comma, period | Step back or forward one 30 fps frame |
| 1 through 5 | Compare, Desk, Program, Edit, Lesson |
| R, T | Loop the selected moment, match a different edition |
| C, M, F | Captions, mute, fullscreen |
| /, N, ? | Search, take a note, see shortcuts |

## Build a local review

The [public film gallery](in-action.md) contains finished films. A synchronized review also needs the **private recordings**, source event timings and the editor's recipe. Work in a dedicated local directory with your own matching media. Keep raw logs, native scene names, OBS bindings, screen captures and review notes out of public repositories.

Use a FourCast checkout or install its wheel. Save the following as `review.json` beside the folders it references. This illustrative project uses the built-in Product demo agenda. Replace the sample times with measured events from your own take.

```json
{
  "version": 1,
  "films": [
    {
      "id": "demo",
      "title": "A product demonstration",
      "example": "demo",
      "delivery": "films/demo",
      "recipe": "recipes/demo.json",
      "lesson": "lessons/demo",
      "desk": "feeds/demo/desk.mp4",
      "program": "feeds/demo/program.mp4",
      "lesson_at_ms": 20000,
      "initial_preview": 2,
      "events": [
        {"at_ms": 0, "kind": "program", "row": 1},
        {"at_ms": 14348, "kind": "preview", "row": 2},
        {"at_ms": 19927, "kind": "program", "row": 2},
        {"at_ms": 51164, "kind": "preview", "row": 3},
        {"at_ms": 52345, "kind": "program", "row": 3}
      ]
    }
  ]
}
```

```sh
fourcast-replay review.json --check
fourcast-replay review.json --out replay.html --waveform
```

The second command writes a new file beside the project. Omit `--waveform` to build without FFmpeg. With that option, FFmpeg extracts a mono 1 kHz review signal for a compact overview of the edit audio. Use the original audio for metering. The HTML embeds titles, public role and agenda labels, cue times, transcript text and relative media filenames. It references the MP4s in place. Rebuild to a fresh filename after changing media.

## Timing and input contract

- Use 1–64 films with unique lowercase IDs. Paths use local components made of ASCII letters, digits, underscores, periods and hyphens, with no leading or trailing periods. Symlinks, absolute paths and URLs are refused. Use `"agenda": "agendas/my-show.json"` in place of `example` for a local agenda. An optional `note` describes a factual difference between recordings and the edit.
- Supply silent, seekable MP4 copies of the desk and Program, already trimmed to a common zero. Recordings must cover the longest referenced interval. A short source or browser decoding failure prompts the viewer to use Edit. The CLI checks MP4 signatures. It cannot infer that two cameras show the same take.
- Give events in increasing **source milliseconds**. Start with Program at zero. Each row is a one-based agenda position. Two rows can share a role. Set `initial_preview` only when known. The default is unknown. A Program change moves the prior Program to Preview, as in a Studio Mode swap. Use explicit Preview events for further cues.
- `lesson_at_ms` locates frame zero of the [verified lesson pack](lessons.md) on the shared source clock. A clip starting 500 ms into the lesson maps to this anchor plus 500 ms. Check the anchor against playback in the recording.
- Use a matching DemoCreate v1 recipe and delivery with `report.json`, `video.mp4` and plain `captions.vtt`. The recipe has `offsets_ms` for desk and program and a sequence of `clips` with `source`, `start_ms` and `end_ms`. Supported sources are desk, program and lesson. Source times in the recipe exclude the nonnegative lead-in. Report cuts include it. Replay checks the reported source range, first frame and frame count for every clip.
- Version 1 supports one-hour timelines at 30 fps, up to 1,024 cuts per film with whole-frame durations in integer milliseconds, and continuous speed within each cut. A 100 ms cut is three frames. Adjacent ranges with the same source clock merge even when the editor changes camera. Skips, repeats and rewinds form new intervals. WebVTT must have plain, non-overlapping `HH:MM:SS.mmm` cues.
- Validation checks film and caption hashes against the report, verifies the lesson assets against their manifest, and compares the agenda digest, segment, bundle and credits with the film's declared lesson. If the editor supplies `input_sha256`, Replay also checks the exact recipe, lesson manifest and lesson MP4 digests. Older reports cannot establish those three byte identities. This establishes consistency with the supplied metadata. A trustworthy review still requires inspecting the pictures, the original source clock and the handoff.

## Composite walkthroughs

For a composite edit, replace `recipe` with `"shot_map": "edits/walkthrough/edit-map.json"`. The editor must supply the film's `verification.lesson_sha256` in its delivery report. It must match the verified pack’s video. This check binds the actual lesson file, while the recipe workflow checks the declared lesson identity and credits.

Provide `fps` (30), `duration_ms`, `anchors_ms` (chapter start and title objects), and `shots`. Each shot has a zero-based `index`, first output frame `start`, positive frame count `frames`, a `kind`, and a `source` time **in seconds**, aligned to a source frame. The film must be covered in order with no gaps. Use `pair` for a side-by-side comparison, `native-audio` for a recorded sound excerpt, and `replay` for a repeated source interval. These share the trimmed recording clock. A `lesson` uses the pack clock. A `card` has no recording and switches to Edit. Notes for that interval have a null source time. Choose Compare again on a recorded interval.

## Check browser playback

With Playwright and Chromium installed, run `python scripts/check_replay.py replay.html` on a trusted local project. Set `CHROMIUM_PATH` to use an existing Chromium executable. The check runs offline, opens every edition, seeks through all source intervals, plays through eligible jumps at double speed, checks the lesson, transcript, download and transport, and measures five viewport widths. The generated page has no connection to the live FourCast desk.
