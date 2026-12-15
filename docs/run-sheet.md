# Single-operator run sheet

The agenda selects the topic. Preview selects the picture. Program shows the current composition. Read all three before a take.

## Before opening the desk

- [ ] Check the OBS profile, collection, canvas and output destinations. Confirm streaming, recording, replay and the virtual camera are off for an offline test.
- [ ] Enable Studio Mode. Identify the outgoing transition, Program and next Preview. Write down the original mute and gain settings for any input you will change.
- [ ] Use purpose-built test cards or a known capture. Inspect all four edges. A desktop capture can expose the dashboard itself.
- [ ] Open a single launcher. Confirm **Offline test**, **Stream offline** and **Record idle**. Open **Preflight** to compare the profile, collection, queue, available outputs, mixer tracks and segment count with OBS.
- [ ] Check the local microphone and remote feed separately. Keep the monitor path out of the call return. Meters can show room noise or application audio. Ask each person to speak before treating a route as verified.
- [ ] Inspect the opening, first work, segments around a break and final card. Check the displayed titles against the plan.

## During each segment

| Step | Control | Expected observation |
| --- | --- | --- |
| Select the topic | Click its row, or **Next** | The highlighted row and countdown change. Program stays put. |
| Stage the picture | **Cue** | The scene title and image change in Preview. For a repeated scene, check the content directly. |
| Inspect | Expand Preview or refresh the stills | The intended image is visible and private material is absent. |
| Take | **Cut** or **Fade** | OBS Program shows the intended picture. Verify what is now queued. |
| Time it | **Start clock** once, then **Start** on each segment | The run clock continues across segments. The segment timer can pause, reset and run over. |
| Log | **Mark**, **Log**, **Mark done** or **Defer** | Chapters use the selected label. A progress decision stays separate from the log. |

Selecting another segment resets its countdown. A decision never takes a scene or automatically advances the list. Use **Progress** to jump to a deferred item, locate the next pending one or export the decision list.

## Recover deliberately

| Symptom | First response |
| --- | --- |
| An output starts while testing | Leave the desk alone. Check the native output, Program and transition. Resolve the change with the operator responsible for that output. |
| A click timed out | Inspect native OBS. Repeating a take can reverse it. |
| Pictures disagree | Inspect the native panes. Refresh desk snapshots, identify the source, and re-cue only when the target is clear. |
| Preview editing is blocked | Confirm Studio Mode, a distinct Preview, an unlocked source and no nested use on Program. |
| A binding fails | Restore the expected profile, collection and scene identities, or launch with the agenda alone and remap. A renamed scene and a recreated scene have different implications. |
| Bar graph is blank | Check input activity, the meter subscription, mute, gain and routing. A missing sample and a quiet signal can look similar. |
| The desk disconnects | Use OBS directly. Existing local notes remain exportable in the tab. Check the bridge terminal and authenticated WebSocket service. |

## Before handing off

Export chapter text, the private log and progress separately. Preserve the binding file locally. Confirm the intended output states, transition, queue, mixer and capture target in OBS. Stop the bridge with Control-C when finished. Closing a tab leaves the bridge process running.
