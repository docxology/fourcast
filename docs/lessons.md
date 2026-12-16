# Play a lesson in a show

Use a lesson when a specific rundown row needs its own timed video. The Solar Wind example plays a three-minute explanation of phase and lock during Gateway, then returns to Discussion. The two Solar wind rows remain separate cues. The film and [example library](in-action.md) use the recorded NOAA hour.

## Rehearse with a browser

1. Unzip the lesson library and open a terminal in its root. Use a FourCast checkout containing the Media button. A Chrome installation with H.264 and AAC support works for this example.
2. Validate the pack and start a simulated show.

```sh
fourcast --example synthobs --lesson-pack lessons/synthobs --check
fourcast --example synthobs --lesson-pack lessons/synthobs
```

3. Select **Media → Select lesson**. Press **Cue** in the rundown. Verify the title, poster and duration in Preview. Select **Cut** after Preview refreshes. Watch the remaining time count down on Program. If the browser blocks autoplay, press **Play**.
4. Use **CC** for English captions, **Pause** to discuss a frame or **Restart** to try again. The Playback fader controls local lesson sound up to unity. Meters in Rehearsal are generated signals. The native OBS mixer has its own controls.
5. **Cue return** selects the next row and stages its picture. Check Preview and press **Cut** to leave the lesson. If both rows use the same scene, **Return to scene** ends the local overlay and selects the next row directly. Confirm the new slide. Finishing the film never advances the agenda automatically.

To load a pack after opening the browser, choose the original show under **Bundles**. Open **Media**, then select the six files together. The browser verifies the files locally. Keep the selected folder unchanged while the show is running. A tab reload forgets browser file handles and never starts playback. Reload the agenda and select the six files again. A hidden tab or interrupted connection stops browser playback. This is separate from any media running in OBS.

## Test a dedicated OBS Media Source

Use a separate offline collection with Studio Mode enabled, no destination, all outputs idle and an authenticated loopback connection. Keep the operator window outside every captured view. A Test session can change real scenes, playback and inputs.

1. Make one new scene for the lesson row. Add one new **Media Source** using the absolute local path to the pack's `lesson.mp4`. Enable local file and restart on activation. Disable looping. Keep that source independent of every other scene. Confirm the correct track, level and mute state. A native player may show a black or stopped Preview before activation.
2. Start `fourcast --mode monitor --bundle agendas/synthobs.json`. Bind the roles and load the rundown. If a role repeats, open **Edit rundown** and assign the new scene to the lesson row alone. Keep the original show title, row order, labels and times. Inspect every assignment against OBS.
3. In **Bundles**, choose **Export bundle**, then **Save local bindings**. Save the pair as `export.json` and `map.json`. This export assigns opaque role names and the map matches those new bytes. The original lesson still expects the unchanged agenda. Close Monitor and use the helper below to check both files and produce a new, private map. A title, label, duration or order change requires another review. Check the profile and collection before opening Test.

```sh
python -m fourcast.lesson_bindings --agenda agendas/synthobs.json --pack lessons/synthobs --export export.json --bindings map.json --out local.json
fourcast --doctor --bundle agendas/synthobs.json --bindings local.json
fourcast --mode test --bundle agendas/synthobs.json --bindings local.json --lesson-pack lessons/synthobs
```

4. Read **Preflight**. Use **Cue**, check the native scene, then **Cut**. Watch the OBS media status and real Program mixer. A verified path establishes file identity. It cannot establish audience delivery. Native dashboard pictures are periodic snapshots. Check motion on the actual Program monitor.
5. Pause, resume and restart target the verified input on Program only. Confirm its return scene in Preview before cutting. Check that the lesson has stopped contributing audio. If the response is uncertain, inspect OBS before any further change. Closing FourCast leaves OBS running.

Test keeps output commands locked. A native lesson session keeps its original agenda and bindings. Relaunch to change shows. Monitor and Control sessions do not expose lesson transport. A pack carries no permission to connect, import an OBS profile, create a source, stream or record.

## Build a compatible pack

The format is independent of LectureCreate. Generate a movie with any editor, supply matching English captions and a transcript, and prepare one flat folder per slug. The [example pack](in-action.md) is a complete reference. Keep editing projects, voice profiles and local notes outside the folder.

| File | Contract |
| --- | --- |
| `lesson.json` | UTF-8 JSON, at most 128 KiB |
| `lesson.mp4` | Fast-start 1920 × 1080, H.264 yuv420p, 30 fps, stereo AAC at 48 kHz, up to 512 MiB |
| `poster.jpg` | A readable 16:9 lesson still up to 8 MiB |
| `captions.vtt`, `captions.srt` | Matching timed English cues, each up to 2 MiB |
| `transcript.txt` | Plain UTF-8 text up to 2 MiB |

The version-1 manifest contains exactly these fields.

| Field | Value |
| --- | --- |
| `version`, `bundle`, `title` | Integer 1, slug matching the folder and agenda stem, readable lesson title |
| `agenda_sha256`, `segment` | Lowercase SHA-256 of the original agenda bytes and a one-based row number |
| `duration_ms` | Positive integer milliseconds within the row's time budget, with 100 ms tolerance for container rounding |
| `chapters` | Ordered objects containing `start_ms` and `title`. Begin at zero and stay inside the movie. |
| `credits`, `rights` | Nonempty list of attribution strings and a plain-language statement of rights |
| `sha256` | Object mapping all five payload filenames to their lowercase SHA-256 digests |

FourCast checks file identities, limits and the manifest. The player checks decoding and measured duration. Verify codec, stereo sound and subtitle timing during production with DemoCreate. A digest identifies bytes. It does not identify an author or grant reuse rights.

### Replace a lesson

Keep the unchanged files from a trusted example under version control as a reference. Make the replacement in a new folder, replace all five payloads and update the manifest. Compute the digest from each actual file, including line endings. For a different agenda, revise the segment and digest together. Recheck authorship and credits. Run the check above and rehearse the cut, return and same-scene case before using the new show.

## Repeat the playback checks

With the wheel installed alongside Playwright, Chrome and the extracted library, run the checkout's browser exercise. It operates on a temporary loopback desk with no OBS connection.

```sh
python scripts/check_lessons.py lessons synthobs review
```

This checks launch and file selection, corrupt selection recovery, Preview, real playback, mute, captions, restart, narrow layout, return and reload. The package tests cover a changed source file, invalid structure, repeated scenes, an unconfirmed request and the authenticated asset boundary.
