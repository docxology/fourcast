---
name: fourcast-operator
description: Rehearse a FourCast agenda, inspect the real OBS connection or operate an authorized Preview and Program workflow. Use for a stale desk, a missing scene, a stuck transition, a telemetry outage or a request to test without broadcasting.
---

# FourCast operator

Determine whether the user wants a simulated show, observations of real OBS, an idle test or a specific production change. Keep the browser and terminal outside capture.

## Recover after an interruption

Pin the intended pending cue before changing rows. Compare the pin with the current assignment on return. A collaborator may already have finished the item. Return restores selection with the segment timer paused. Check the actual picture before acting. Use the arrow keys inside Rundown to browse pending rows. Enter selects a row locally. A shared-scene reminder means the current picture might need a page advance. Compare the title with the host's intention. An unconfirmed command pauses further writes in this tab. Compare Before and Now with native OBS. Acknowledge only after checking the affected controls. Acknowledgment never retries. Other clients remain independent.

## Establish the session

- Run `fourcast --example lightning` for an isolated rehearsal or substitute a known example ID. Rehearsal has simulated audio and output controls.
- For a real desk, use `fourcast --doctor` or the opt-in `obs_status` MCP tool first. Null flags are unknown. Confirm native output state and Studio Mode. Use `fourcast --mode monitor` to inspect without writing.
- A bound show needs one scene UUID per segment and an exact digest of the original agenda bytes. Run `fourcast --doctor --bundle SHOW --bindings MAP` to check the pair. If a collection was just created and Program is empty, wait for a complete scene list. Reopen the saved collection in OBS if idle and the identity remains absent. Avoid individual current-scene queries while the buses are missing.
- For an authorized idle test, select a dedicated collection with known pictures, verify outputs idle and launch `fourcast --mode test --bundle SHOW --bindings MAP`. This changes real scenes. Native OBS buttons remain active. Never add output permission for an offline test.

## Compare the two speaking paths

Use Audio routing to hold one sampled pass with the host alone and a second with the guest alone. Wait for levels to settle before each hold. Inspect mute and delivery tracks. Equal peak values do not establish duplicate audio. Confirm by listening before adjusting any shared input.

## Operate and recover

1. Read the selected rundown row. Cue it, check the actual Preview picture and verify Program remained in place. Repeated Slides cues require an independent slide change.
2. For a requested take, recheck the target, mode and output state. Cut or Fade once. Verify Program in OBS. A local snapshot cannot establish audience delivery.
3. If a request is refused, reread the current state. After a timeout, disconnect or unconfirmed reply, inspect both buses and the transition before deciding whether any action remains. Never repeat a take automatically.
4. A solar-wind replay stays labeled as a replay. Compare observation UTC against the reader health and the native HUD separately. Fall back to Solar standby if current data is needed and unavailable.
5. Preserve the operator's pending work and log. Report actual changes, current Preview and Program, output state, and checks that remain unknown. Protect the local mapping, session URL, keys, notes, captures and device identities.

The optional MCP service can inspect a plan or return a redacted observation. It has no scene, output or filesystem-writing tools.

## Run a prepared lesson

Use the [lesson guide](../../docs/lessons.md). Pair the original agenda with the pack and run `fourcast --check --bundle SHOW --lesson-pack DIR`. A timestamp or scene name alone cannot identify a planned lesson. Check the exact row, poster, duration and target. In Rehearsal use Cue then Cut and verify the Playback fader locally. Browser meters remain simulated. On repeated scenes use Return to scene.

For a full [Within the Wind screening](../../examples/within-the-wind), select row 2 of the supplied four-row agenda. The opening takes a minute. Use film time when following chapters and show time for the return to Discussion at 11:00. Listen for one mix, check CC, pause and resume, then cue the return and check for silence after the cut. Do not try to fit the full screening into the original three-minute Gateway slot.

For an authorized offline Test, use a dedicated local Media Source in a unique bound scene. Verify playback, speaker activity and return on native Program. Do not retry a command with uncertain outcome. Keep credentials, bindings, local paths and raw logs private.
