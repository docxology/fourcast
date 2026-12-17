# Within the Wind

**A FourCast × SynthOBS film by Daniel Ari Friedman** · 10 minutes · 16 December 2026

[![Watch Within the Wind on YouTube](lessons/within-the-wind/poster.jpg)](https://youtu.be/8RNEMBwJDHw)

[Watch on YouTube](https://youtu.be/8RNEMBwJDHw) · [Download the film](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-Narrated.mp4) · [Get the FourCast rehearsal kit](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-FourCast.zip) · [Listen to the audio edition](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-Audio.m4a) · [Read the descriptive transcript](Transcript.md)

In two minutes the solar wind slows from 396.6 to 395.5 km/s. On the other side of the screen, a dial climbs from 0.994 to 0.998. Which number did an instrument measure? Follow the reading through a switcher, an echo and a film playing inside its own program monitor.

## Run a fifteen-minute screening

Unpack the **rehearsal kit** and open a terminal in the folder with `within-the-wind.json`. The kit includes the film. If you cloned the repository instead, save the [original MP4](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Within-the-Wind-Narrated.mp4) as `lessons/within-the-wind/lesson.mp4` beside the manifest. Keep the other filenames unchanged.

```sh
fourcast --bundle within-the-wind.json --lesson-pack lessons/within-the-wind --check
fourcast --bundle within-the-wind.json --lesson-pack lessons/within-the-wind
```

If you use [uv](https://docs.astral.sh/uv/) without a standalone FourCast installation, replace the first word in both commands with `uvx --from git+https://github.com/docxology/fourcast.git@demos-2026.1-within-the-wind fourcast`. The first run needs a network connection to install the software. For an offline show, [install FourCast](https://github.com/docxology/fourcast#start-a-rehearsal) in advance and run the checks on the screening machine.

The first command verifies the agenda and all five media files. The second opens a local rehearsal. No OBS connection or solar wind reader is required. The film has its own ten-minute slot. The three-minute Gateway slot in the [original Solar Wind show](https://github.com/docxology/fourcast/blob/main/src/fourcast/solar/README.md) still holds the lesson seen inside the film.

| Show clock | Role | Operator cue |
| --- | --- | --- |
| 00:00 | Opening | Invite a prediction about the dial. Select the film in row 2 and press **Cue**. Inspect the poster and duration in Preview. |
| 01:00 | Slides | Press **Cut**. Confirm a single audible mix. If playback is blocked, press **Play**. Use **CC** to check the captions. |
| 11:00 | Discussion | Use **Cue return**, verify Discussion in Preview, then **Cut**. Confirm that playback stops. Ask which display could change if the model changed. |
| 14:00 | Closing | Cue the final row, check Preview and cut to credits. Allow one minute. |

The clock never cuts for you. If you pause for discussion, allow extra time. See the [lesson guide](https://github.com/docxology/fourcast/blob/main/docs/lessons.md) before using a dedicated OBS Media Source.

## Follow one observation

Times below start with the film. Add a minute for the show clock if the screening starts on cue.

| Film time | What to try |
| --- | --- |
| [01:00](https://youtu.be/8RNEMBwJDHw?t=60) | Follow the title from Program back to Preview. Which image could a viewer see? |
| [02:00](https://youtu.be/8RNEMBwJDHw?t=120) | Listen for four echoes. Each minute of observations occupies four bars at 96 BPM, or ten seconds. |
| [03:30](https://youtu.be/8RNEMBwJDHw?t=210) | Divide 396.6 by 400 and multiply by 2.53942678188. Keep the fractional turn, convert to radians, then take the absolute cosine. |
| [04:30](https://youtu.be/8RNEMBwJDHw?t=270) | Trace the folded cosine. As the angle approaches π the score rises, even though the speed fell. |
| [06:00](https://youtu.be/8RNEMBwJDHw?t=360) | Compare a held reading with a first connection. Look for the observation time before treating a value as current. |
| [08:00](https://youtu.be/8RNEMBwJDHw?t=480) | Count the nested monitors. Separate the recorded switch from the added editorial movement. |
| [09:00](https://youtu.be/8RNEMBwJDHw?t=540) | Compare the local render tests. Duration and system load varied, and the session restarted. These trials cannot isolate a single cause. |

[All 20 chapters](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/chapters.txt) · [Frame gallery](https://github.com/docxology/fourcast/releases/download/demos-2026.1-within-the-wind/Filmstrip.jpg) · [WebVTT](lessons/within-the-wind/captions.vtt) · [SubRip](lessons/within-the-wind/captions.srt) · [Plain transcript with picture descriptions](lessons/within-the-wind/transcript.txt)

## What you hear and see

The 1080p MP4 runs at 30 fps. In a player with audio track selection, compare narration with music, the original score alone and the isolated voice. The default mix measures −16 LUFS integrated. The M4A carries that same mix with chapters. Aiden, a synthetic English voice from Qwen3-TTS, reads the narration.

The desk footage revisits an offline rehearsal on 15 December. The music uses 61 one-minute [NOAA SWPC observations](https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json) from 21:49 through 22:49 UTC on 16 December. A later pair at 23:04 and 23:06 UTC drives the worked example. The feed changes over time. [SynthOBS](https://github.com/docxology/SynthOBS) 1.619.2 calculates phase and lock from speed. Lock measures a property of this mapping and says nothing about instrument accuracy.

[Download checksums and media](https://github.com/docxology/fourcast/releases/tag/demos-2026.1-within-the-wind) · [Inspect the lesson manifest](lessons/within-the-wind/lesson.json) · [Fork the agenda](within-the-wind.json)

The [YouTube edition](https://youtu.be/8RNEMBwJDHw) of *Within the Wind* is available under Creative Commons Attribution (CC BY). Credit Daniel Ari Friedman, link to the film and note any changes. The FourCast code and agenda use the [MIT license](https://github.com/docxology/fourcast/blob/main/LICENSE). Third-party materials retain their own terms. Keep local scene bindings and captures out of a shared fork.
