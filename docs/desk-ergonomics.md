# Switching between titles and recovering a command

## Move through a show without touching OBS

Open **Rundown** and Tab into the selected row. The red edge marks the selected segment. A green outline marks the row under keyboard focus. They can be different.

| Control | Effect on the rundown |
| --- | --- |
| Up or Down arrow inside the list | Browse pending items in either direction. Skip completed and deferred rows. Wrap at each end. |
| Home or End | Focus the first or last row, including completed items. |
| Enter or Space on a row | Select that segment. A new selection starts with a fresh timer except when returning to a pinned row. |
| **Next** | Select the following row, whatever its status. Stop at the end. |
| **Next pending** | Select the next pending row and wrap to the start when needed. The button is unavailable when no other item is pending. |

Browsing preserves both clocks. Choosing another segment leaves the run clock alone. All five operations stay local. **Cue** sends a scene request to Preview. **Cut** and **Fade** act on the queued scene.

## Keep one cue in view through a question

Start `fourcast --example synthobs` in Rehearsal. Select **03 · From speed to phase and lock**. The strip shows the planned interval 00:05:00–00:08:00, where that scene appears and the next pending item. At the last row, **Earlier pending** marks a wrap to the unfinished part of the show.

1. Start the segment timer, wait a few seconds and choose **Pin cue**. Select **04 · Questions for the host**. The timer on 03 pauses when you leave. The strip retains 03 on the left and identifies the row you selected separately. **Cue** still targets the selection.
2. Open **Q&A**. Simply opening that tab leaves the timer running if you stayed on 03. Answer the question. If the host changed the assignment, **Unpin** the old intention. Pin a new pending item if useful.
3. If the original plan stands, choose **Return to 03**. The list opens on 03 with the saved timer paused. Inspect both pictures and the title. **Resume** continues the countdown. When another operator has already shown the right item, you may have nothing to switch.
4. Mark the pinned row done or defer it to remove the reminder. Undoing the status leaves it unpinned. Editing or replacing the plan clears the pin as well. Each pin belongs to one launcher, tab and show context. Reload requires working tab storage.

Pin and return are also in **Quick actions**. They send no OBS requests to change state and cannot acknowledge an unconfirmed command. A scene match is a comparison of identifiers. It cannot verify a slide, a guest, a caption track or a receiving player.

## Locate a cue by the show clock

Start the run clock, then open **Progress**. The scheduled cue uses the elapsed time when the dialog opened. Reopen for a new reading. Selecting it leaves the run clock and all statuses alone. **Next pending** instead follows the unfinished rows. A late show can put these controls on different cues.

The planned end belongs to the next segment. At the end of the final segment the schedule is complete. The production can still have unfinished work. For the same calculation without a dashboard see [offline inspection](operations.md).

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
