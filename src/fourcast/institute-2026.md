# Active Inference Institute 2026 ReviewStream

This two-hour FourCast example reviews 166 public recordings across 11 series from the Institute's 2026 calendar. It makes room for guided comparisons, a five-minute break and audience discussion. The watch list includes all 166 entries. The proposed show uses representative recordings for discussion.

## Rehearse the show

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
