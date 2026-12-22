# Active Inference Institute 2026 ReviewStream

This two-hour FourCast example reviews 166 public recordings across 11 series from the Institute's 2026 calendar. It makes room for guided comparisons, a five-minute break and audience discussion. The watch list includes all 166 entries. The proposed show uses representative recordings for discussion.

## Screen the narrated edition

Choose **Bundles** and search for **aii-screening**. Open **Lecture edition** to read the module outline and sources. Use **Fork ZIP** to save the editable lecture and screening agenda. The narrated film runs 34 minutes and 57 seconds. The screening agenda reserves 45 minutes, including time for discussion. Use the separate `aii-2026` agenda for the two-hour hosted review. See the [local production recipe](https://github.com/docxology/fourcast/tree/main/examples/aii-2026) to rebuild a module.

```sh
fourcast --example aii-screening
fourcast --example aii-screening --export-library aii-screening.zip
```

| File | Use |
| --- | --- |
| `aii-screening.json` | The playback rundown. Each module has a whole-minute slot. |
| `lecture-guide.html` | Read or print the screening guide, including the recording references. |
| `lecture.json` | Edit the LectureCreate script and visual cues. |
| `modules.json` | Edit the modules independently and see which recordings support each card. |

The narrated edition uses a stock local neural voice and original visual cards. The public ZIP carries the editable source, screening instructions and the archive index. Rendered films and captioned lesson packs are produced separately. To revise a module, edit its source cards, render its narration and visual timeline, then inspect the caption timing at the new pace. The screening agenda uses whole minutes. Use the mastered chapter timings for the assembled film.

### Load a rendered module

Use the six files from the module's verified lesson pack with its exact screening agenda. The browser holds one verified lesson at a time.

1. Launch a simulation with `fourcast --example aii-screening`. Choose **Media** and select the module's six lesson files. FourCast checks the agenda, segment and file hashes locally.
2. Cue the module, inspect its poster in Preview and take it in the simulator. Try **CC**, pause and resume. For the next module, unload the current lesson and select the new pack.
3. In a dedicated OBS collection, set up one scene and one local Media Source per module. Turn off looping, enable restart on activation and assign each cue to its own scene. Verify that the scene returns to silence on exit.
4. For the bound offline playback controls, use a matching local scene map and one module pack at launch. Follow the [native lesson workflow](https://github.com/docxology/fourcast/blob/main/docs/lessons.md#test-a-dedicated-obs-media-source). The native collection can still hold every module as a separate scene.

When reordering a film or moving a pack to another cue, rebind its manifest to the new agenda bytes and segment before verification. Review sound, captions, and Preview and Program pictures offline.

## Rehearse the two-hour show

```sh
fourcast --example aii-2026
fourcast --example aii-2026 --check --at 01:13:00
fourcast --example aii-2026 --export-library aii-2026.zip
```

Choose **Bundles** and search for **aii-2026** to find the agenda, watch list and Fork ZIP. The title opens the example in the desk. Open **Watch list** for shareable links or **Host guide** for the operator prompts and clean cue slates. Use **Cue** to stage a scene in Preview, inspect the picture and then take it. The rundown clock measures planned time. Navigation in the companion pages leaves the switcher alone.

| File | How to use it |
| --- | --- |
| `aii-2026.json` | Import this v1 agenda in FourCast. Offline Rehearsal uses Opening, Slides, Holding, Discussion and Closing. |
| `host-guide.html` | Run the show from the cue timing, representative recordings and audience prompts. |
| `watch-list.html` | Share the recordings in rundown order. Find by title, series or episode using the browser's search. |
| `cue-slates.html` | Open the numbered cue link in the host guide. For OBS, use a 1920×1080 Browser Source with a local HTTP URL such as `/aii-2026/cue-slates.html#cue-09` on the FourCast origin. Use one dedicated Image or Browser Source per cue when you want each numbered slate ready in Preview. |
| `recordings.json` | The structured link index, dates, recorded series, cue assignments and editorial prompts. |
| `chapters.txt`, `stream-title.txt`, `stream-description.txt` | Draft publishing copy. Reconcile the positions against the final recording. |
| `run-sheet.txt`, `rehearsal.html` | The standard FourCast cue list and handoff drill. |

The HTML files work offline. The recording and resource links need internet access when opened. The cue slates contain only on-screen text and design. Keep the host guide and the operator desk outside capture.

## Run of show

| Start | Minutes | Block | Recordings |
| --- | ---: | --- | ---: |
| 00:00 | 4 | Opening | |
| 00:04 | 10 | Theoretical Neurobiology Group | 26 |
| 00:14 | 10 | ModelStreams | 9 |
| 00:24 | 12 | Guest conversations and talks | 12 |
| 00:36 | 12 | Fundamentals through July | 33 |
| 00:48 | 12 | Fundamentals from August | 32 |
| 01:00 | 5 | Intermission | |
| 01:05 | 8 | Community projects and learning resources | 6 |
| 01:13 | 12 | Symposium first set and Day 1 replay | 23 |
| 01:25 | 12 | Symposium second set and Day 2 replay | 21 |
| 01:37 | 8 | Quarterly roundtables | 4 |
| 01:45 | 12 | Audience questions | |
| 01:57 | 3 | Credits and next steps | |
| **02:00** | **120** | **Total** | **166** |

## Provenance and reuse

The source is the Institute's 2026 recordings register. It uses recorded or assigned stream dates in UTC. Of 167 records in the snapshot, 166 were marked Public and matched anonymous channel listings on December 22 UTC. The included stream dates range from January 13 to December 16, 2026. The remaining record was scheduled. Preserve the video ID when reconciling later snapshots. New uploads may appear outside this register snapshot. Symposium replays and individual talks can cover the same material.

- [Institute streams](https://www.youtube.com/@ActiveInference/streams) and [uploads](https://www.youtube.com/@ActiveInference/videos)
- [Theoretical Neurobiology channel uploads](https://www.youtube.com/@theoreticalneurobiology/videos)
- [Institute resources](https://activeinference.institute/resources/) and the [2026 applied symposium program](https://activeinference.org/pages/symposium.html)

FourCast's MIT license applies to its own code and original show materials. The catalog links to recordings. Media, captions, slides and logos retain their respective rights. Use links by default and clear permissions for any proposed rebroadcast.

Fork a fresh copy to change the timings or editorial prompts. Keep the agenda JSON limited to roles, labels and durations. Keep host configuration and scene bindings private. Recheck guide times and cue numbers after reordering or changing the agenda. For OBS Test, start with the five logical roles in a dedicated collection. Several consecutive cues share Slides. With a shared Slides scene, update the slide locally at each topic change. To give each cue its own slate, create distinct OBS scenes with the matching fragment, then use FourCast's rundown editor to assign each row to its scene. Save the revised agenda and its companion local binding together. Check the Program picture, Preview and idle outputs before a rehearsal.
