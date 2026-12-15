# Switching between titles and recovering a command

## Move through a show without touching OBS

Open **Rundown** and Tab into the selected row. The red edge marks the selected segment. A green outline marks the row under keyboard focus. They can be different.

| Control | Effect on the rundown |
| --- | --- |
| Up or Down arrow inside the list | Browse pending items in either direction. Skip completed and deferred rows. Wrap at each end. |
| Home or End | Focus the first or last row, including completed items. |
| Enter or Space on a row | Select that segment. A change of selection resets the segment timer. |
| **Next** | Select the following row, whatever its status. Stop at the end. |
| **Next pending** | Select the next pending row and wrap to the start when needed. The button is unavailable when no other item is pending. |

Browsing preserves both clocks. Choosing another segment resets the countdown and leaves the run clock alone. All five operations stay local. **Cue** sends a scene request to Preview. **Cut** and **Fade** act on the queued scene.

## Read the title, even when the scene matches

Load the first DAF ReviewStream example in Rehearsal. Select *Blakean Entomology*, cue Slides and take it. Select *Fourfold Vision*. The two rows share the same scene, and the desk still reports Slides on Program. A reminder appears when the selected scene is current and the preceding row uses that same identifier. It compares adjacent rows even if you jumped over one.

The simulator displays a generic Presentation card. With a real document source, read the title inside the frame. Changing a shared source can immediately change Program. If navigation needs to stay private, first take a verified holding card or prepare the new page in a separate source.

## Resolve a command that may have succeeded

If a command is unconfirmed, the desk pauses OBS writes and keeps the reviewed scene pair above the monitors. **Before** is what the desk observed before sending the command. **Now** follows fresh state reads. If no fresh reading is available, the acknowledgment stays disabled.

1. Wait for any active transition to settle. In OBS check the Program picture, Preview, and the affected mixer or output controls. Use OBS directly for any urgent change.
2. If Program already shows the intended picture, leave it there. A second take could put the old scene back. If another controller changed the show, agree who is switching before continuing.
3. Select **I checked OBS**, or **I checked the simulator** in Rehearsal. This local acknowledgment clears the review. It sends no OBS command. Make a separate decision about any further action.

With tab storage available, the command label and previous scene names survive a same-tab reload until the command is confirmed or the review is acknowledged. Starting a different launcher on the same port clears the previous review and its launch flags. The review stores no request body, ticket or guard. Keep private scene names off captured displays. If storage is unavailable, a reload can lose this warning.

A 409 refusal or a 429 busy reply follows the usual **Check OBS** dialog. The desk never retries an action automatically. A later state read can tell you what is current, but it cannot reconstruct all intervening changes.

See the [six rehearsal trials](manuscript/03_recovery.md) and [browser checks](testing.md).
