# Run a repeatable rehearsal

Use the following exercise to compare two installations or to check a change to the dashboard. Record the software revision, operating mode, bundle version and initial state. Keep operator notes local. The steps below specify expected behavior so a different operator can repeat the exercise.

## Pass one with simulated scenes

1. Launch the default rehearsal. Load the annual review bundle. Identify Opening on Program and Holding in Preview before cueing anything.
2. Select the first short-review block. Check that the agenda selection changes while both scene identities remain stable. Cue the selected block and verify Slides in Preview.
3. Start the run clock and mark the segment. Take Slides with Cut. Check Program and identify the newly queued scene. Cue Holding explicitly and use Fade to take the break.
4. Add a private note containing an invented phrase. Export chapter text and the run log. Locate the phrase in the log and check that the chapter text omits it. Review chapter labels separately for sensitive text.
5. Use the simulated recording controls to cancel a pending start, then confirm a start and a stop. Record the displayed states after each action. These operations exercise the interface without producing a media file.

## Pass two with an idle OBS collection

Open **Preflight** and compare each row to the native application. A bound segment points to a scene that exists. It cannot establish that the scene contains the right picture. Check the content separately.

Confirm the preflight conditions. Start Test mode with an agenda and bindings prepared for this collection. Use two visibly different cards. Cue the second card and compare the native picture with the selected title. Apply and restore a small crop on an isolated item. Take the second card, check Program, then deliberately cue and restore the first card. Recheck the transition, input settings and all output indicators.

For a controlled mismatch, select a segment and cue its card. Change Preview in OBS before the next take. Observe the dashboard update and compare the new scene with the selected segment. **Leave Cut untouched until the intended card is queued again.** This drill checks whether the operator can recognize disagreement. The automated command tests separately exercise expired tickets, changed targets and failed replies [@tests].

## Close the run

For each step, keep the intended target, observed result and any discrepancy together. Classify a step as verified only when its check was observed. Record skipped checks and unresolved discrepancies separately. A successful rehearsal can coexist with unverified remote speech or an unknown destination state.

Export the log before closing the operator tab. Save the deferred list with the next episode plan and reconcile chapter times during editing. Verify that the original output states still hold in OBS. Stop the local bridge when the operator session ends.
