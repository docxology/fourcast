# Rehearsing a handoff without broadcasting

The procedure has two passes. The first teaches the sequence with generated material. The second checks a real installation while its outputs are idle. For each step record the intended result, the observation and the action taken if they disagree. Leave a check open when its evidence is unavailable.

## What each mode can change

| Session | Source of observations | Changes available through the desk |
| --- | --- | --- |
| Rehearsal | Simulated show | In-memory scenes, mixer and outputs |
| Monitor | Real OBS | Observation only |
| Test | Real OBS | Scene and mixer edits subject to output checks |
| Control | Real OBS | Production changes, including during an active show |

Table: FourCast permissions apply to one bridge. OBS and other controllers retain their own authority. Real output commands additionally require the explicit output option in Control.

Start with `fourcast` for Rehearsal. Use `fourcast --mode monitor` to inspect an installation before considering writes. For the second pass, `fourcast --mode test` can change real scenes, sources and audio. Leave Control and its optional output controls out of this exercise.

## A simulated review with reversible decisions

1. Load the annual review. Read Opening on Program and Holding in Preview. Select the first review block. Check that the two scene identities remain unchanged.
2. Cue Slides. Inspect the new picture. Start the run clock and mark the segment. Press Cut once, read Program and identify the scene now in Preview.
3. Cue Holding explicitly and use Fade to take the break. Verify Holding on Program and Slides in Preview. The simulator swaps scene identities immediately. Mark one topic complete and defer another. Confirm the two decisions in **Progress**.
4. Add a private note with an invented phrase. Export the run log and chapter text. Check that the phrase appears only in the log. Review chapter labels for sensitive details before sharing them.
5. In the simulator only, cancel a pending recording start. Then confirm a simulated start and stop. Observe each state change. The adapter creates no media file.

## An offline check with isolated OBS scenes

Use a dedicated collection with unmistakably different cards. Record the profile, collection, Studio Mode setting, both scene identities, transition and duration, input gains and mutes. Check streaming, recording, replay buffer, virtual camera and any additional outputs in OBS. If an output is active or its state is unclear, stay in Monitor.

Compare every **Preflight** row against OBS. Once the checks are complete, open Test with the prepared bundle and bindings. Cue the second card. Compare the title in native Preview with the selected agenda entry. Apply and restore a small crop on an isolated item. Take the second card and verify Program. Recheck the transition and all output indicators.

To practice recovery from an interruption, select a topic and cue its card. Change Preview directly in OBS. Return to the desk and name the newly queued picture before touching Cut. Wait for the dashboard to update. Reconcile the mismatch, then deliberately cue the intended card again. Record whether the discrepancy was noticed before any action.

## Deciding whether to issue another command

Pause additional commands and look at native Program. If the intended card is already current, leave it there. Check the newly queued picture and the transition settings. If the old picture remains, wait for any transition in progress to finish. Read the title in Preview, check the collection and confirm who controls the switcher. A fresh take is appropriate only if the change is still needed and the intended picture is queued.

If Program shows an unexpected third picture, identify who currently controls the show. Check the profile, collection, output activity and source contents with that person before resuming. Preserve the observed discrepancy in the run log. At closeout restore the baseline, inspect each output and export the deferred list before closing the tab.

## A paper copy for the person advancing the slides

The printable rehearsal sheet gives each cue a start time, an end time and a check. A portable plan compares adjacent roles. With a matching local map, the sheet can instead compare assigned scene identities without printing them. Mark a cue only after inspecting its contents. Marks on the sheet do not change the desk.

~~~sh
fourcast --example daf-01 --export-brief episode.html
~~~

Use the sheet to rehearse the change at minute eight. Let the person at the desk choose *Fourfold Vision* while the presenter waits on *Blakean Entomology*. Have each person state the title they can see. If those titles differ, agree who will change the document and whether that change can be shown. Repeat the exercise with a holding card in place. The sheet records which check to make. The operator still has to look at the picture.

## Return to the planned time or to the unfinished work?

Rehearse the same interruption with Solar Wind. Start the local run clock. In the first minute, select the third item and pin it. Start its three-minute countdown, then select the fourth item and open Q&A. Ask the producer where a return would lead. The answer depends on which question the producer is trying to resolve.

- **Return to 03** selects the saved item with its countdown paused. The planned start of this item is minute five. Returning early leaves the run clock unchanged.
- **Progress** reads the schedule at the run-clock time when the dialog opens. In the first minute it locates the opening item even if someone already marked it done.
- **Next pending** searches from the selection, skipping completed and deferred items. If necessary, it goes back to the beginning.

Now compare these choices with an offline reading at the first second of the host’s question period.

~~~sh
fourcast --example synthobs --check --at 00:08:00
~~~

The third cue ends at that instant. The fourth has 240 seconds remaining. Marking the third cue done changes the list of pending work and clears its pin. It cannot move the scheduled boundary. A correct answer about the plan can still be wrong about the picture. Ask a second person to read the label and timestamp on Program before deciding whether the host needs a transition.
