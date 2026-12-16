# Operator guide

## Launch and orient

The default `fourcast` command starts a new simulation, with Holding in Preview and Opening on Program. A simulated output creates no media or network stream. The rehearsal tests the interface and command flow. Its meters and transitions do not predict a real encoder's behavior.

### Locate a scheduled cue offline

```sh
fourcast --check --example daf-01 --at 00:08:00
fourcast --check --bundle show.json --bindings local.json --at 00:08:00
```

Use two to four hour digits and exactly two digits each for minutes and seconds. Offsets are elapsed show time. The existing `segments` stay intact. The new `handoffs` summary lists one-based `repeatCues` and a `basis` of role or scene. Local bindings compare exact adjacent identifiers after the digest check, without adding those identifiers to the report. Treat any report or print sheet with private labels as private.

Only `--at` adds `position`. Read `currentCue.check`, `remainingSeconds` and `nextCue` together. At and after the planned end, `complete` is true, both cues are null and zero seconds remain. The checker never queries OBS or infers what has aired. Add `--lesson-pack DIR` with a binding to reject a shared lesson scene before Test. Without bindings the lesson check covers the pack and its agenda only.

### Observe before launching

Run `fourcast --doctor` for a redacted connection report. With a stored map use `fourcast --doctor --bundle show.json --bindings local.json`. An observed result checks the reported state at two instants. The field `outputListChecked` requires two successful reads of the optional output list. An earlier lock can prevent those reads. A null output field remains unknown. Read the [status definitions](mcp.md) and confirm data in OBS before operating.

If a new collection has no Program identity, stop scene operations and wait for a complete list. In an idle session, save and reopen the intended collection if Program stays empty. Verify both buses and all outputs again. FourCast reads the two identities together from GetSceneList and rejects incomplete observations. A missing image during a switch calls for a fresh inspection. Treat a failed readback after a write as unconfirmed.

Open OBS, enable the [password-protected WebSocket server](https://obsproject.com/kb/remote-control-guide) and launch `fourcast --mode monitor` for inspection. This app uses OBS WebSocket v5 requests with scene, input and source UUIDs. Use a current OBS build that supports those identifiers.

| Host | Default OBS WebSocket configuration |
| --- | --- |
| macOS | `~/Library/Application Support/obs-studio/plugin_config/obs-websocket/config.json` |
| Windows | `%APPDATA%/obs-studio/plugin_config/obs-websocket/config.json` |
| Linux | `$XDG_CONFIG_HOME/obs-studio/plugin_config/obs-websocket/config.json`, falling back to `~/.config` as the base |

Supply `--config PATH` for a custom installation. The file must be a UTF-8 JSON object with a nonempty `server_password` and an optional integer `server_port` from 1 to 65535. The default is 4455. Keep this file outside the checkout. The service connects only to local OBS.

Compare the footer's profile and collection against native OBS. Verify the canvas, destinations, track assignments, devices and captured displays before controlling a show. Use one operator and one controlling bridge. Relaunch to change mode.

## Test a real show offline

Choose a separate OBS scene collection with known test images, an idle destination and no captured operator windows. Confirm all output states in OBS before starting. Use `fourcast --mode test` or pass [a prepared bundle and local bindings](bundles.md#launch-directly-into-a-show). The mode label should read **Offline test**.

Open **Preflight** for a read-only snapshot. Check the session, unresolved scene IDs, active outputs, queue and mixer tracks. Compare the selected agenda row with the actual picture in Preview. A repeated scene can represent multiple topics. Press **Cue** only when ready to change Preview. See the [one-page run sheet](run-sheet.md) for the full drill.

Test denies FourCast output commands. Writes are also inhibited if stream or recording status is active, a reconnect is observed, the camera or replay buffer reports active, an additional listed output is active, or the show changes. Replay status can be unavailable. The Studio Mode switch requires four explicit idle readings, no reconnection and no additional active output reported by OBS. Check unknown states and enable Studio Mode in OBS itself if appropriate.

An external controller can start an output between checks. If this happens, inspect Program, the output and the current transition. Test may leave a temporary transition in place to avoid further writes. The bridge never stops an output automatically.

## Prepare and take

Use the [desk guide](desk.md) for panel layouts, shortcuts, preflight checks and the Q&A queue. Preflight refreshes its observation rows without replacing the manual checklist. A stale sample loses its readings until a fresh reply arrives. Reconnecting and paused outputs have their own labels. Automatic monitor images expire after 5.5 seconds measured from request start. With automatic images enabled, the desk waits for a fresh Preview before taking. State older than 4.5 seconds inhibits writes. Delays, disconnected state or another controller can invalidate a decision earlier.

1. Enable Studio Mode in OBS. The dashboard can change it only when all four output states are known and inactive. Some hosts report replay status as unavailable.
2. Select a scene to cue it. Green indicates Preview. Red indicates Program, even if streaming is offline. Press **/** to search. Enable optional keys 1-9 under the gear to cue by current order. No number key triggers a take.
3. Check the native Preview. The browser requests scene snapshots roughly every two seconds. When OBS misses two or more frames within ten seconds, the desk pauses background thumbnails and spaces automatic snapshots about four seconds apart. The button reads **Render lag · 4 s** until the recent increase clears. Manual refresh and scene changes still request pictures immediately. The age limit on each picture stays the same. A saved scene and the copy held by Studio Mode can look different. Expand a still to inspect it. Select the snapshot control to refresh both stills. With automatic snapshots off, the last manual image may be old. Check the native Preview before confirming a take.
4. **Cut** or **Fade** takes the queued scene immediately. Verify Program pixels, the mixer and next Preview. The bridge checks the expected scene UUID and attempts to restore a temporary transition when context still matches. Handle scene overrides and same-scene changes in OBS.
5. Use the gear to hide or restore modules. Press **Rundown** to collapse or reopen the agenda and segment timer. See [bundles and clocks](bundles.md) for planning and exports.

## Preview sources

Use a Preview scene separate from Program. A scene nested on Program is also protected. The eye controls item visibility, which can affect sound if the same item carries audio. Inspect the raw source before changing a crop. Use a visible, unlocked item with positive source dimensions.

Drag to keep an area or enter the left, top, right and bottom **edge coordinates** in native source pixels. The right and bottom are exclusive. On a 1920 × 1080 source, the rectangle 100, 50, 1820, 1030 removes 100 pixels per side and 50 at top and bottom. Save previous values if you may want to restore them. **Original** restores the editor's opening values while it is open. **Full frame** clears the crop on application. **Square** and **Center 16∶9** propose centered crops in native pixels. Review the retained size and area before applying.

Applying writes just the four crop fields and verifies readback. Set position and aspect-preserving fit in OBS. Reinspect all edges after a screen share or layout change. A different picture can have exactly the same dimensions. Reselect an empty or stale meeting window through the native source picker.

## Sound and health

Open **Audio routing** from the mixer information button. Ask the host to speak alone. Wait for the levels to settle before choosing **Hold A**. Repeat with the guest alone and choose **Hold B**. Input covers all reported channels and post-fader covers the first two. Each column shows the highest sampled input / post-fader readings in dBFS over at most the preceding eight seconds, starting at dialog open or the previous hold. Each hold starts a new window. **Waiting** means a sample is missing. A dash in a measured pair means no finite value. A muted channel can still have an input peak.

The comparison uses the existing meter feed. No audio is recorded. Closing, resetting, changing input settings or losing current routing clears the comparison. A mixer change between polls can escape detection. Similar maxima alone cannot identify a duplicate. Check the actual track by listening. See the [measurement limits](manuscript/04_preflight.md).

The mixer shows up to 32 active inputs with readable controls. An active audio device may stay visible while its meter feed recovers. Hover the dimmed meter to check whether data is pending. Hover the bars to compare input peak with sampled post-fader peaks. Gain ranges from -60 to +6 dB with half-decibel steps. Use mute for silence. The information panel lists monitoring and track assignments. Assign tracks in OBS. Check each speaker alone and together against the intended output track. Avoid capturing the same call twice.

The health strip reports FPS, measured stream throughput and cumulative network drops, render lag and encoder skips. Select it to inspect recent changes. Bitrate needs two valid samples and resets across interruptions. A dash means unavailable. Background tabs pause polling. Check sustained counter increases in native OBS and verify platform ingest separately.

## Output operations and recovery

Use `--mode control --outputs` only when intending to operate real outputs. Choose the stream or recording indicator or the controls button beside Rundown. Review the profile, destination, automatic publishing behavior, Program and recording path. Confirm the exact operation. Streaming can publish immediately. Recording pause and resume, replay save and virtual camera control depend on OBS availability and state.

A replay save acknowledges a request. Check for the resulting file. A recording needs advancing time when unpaused and a playback check after stopping. A stream needs destination verification.

| Problem | Response |
| --- | --- |
| Disconnected or rejected tab | Inspect the OBS process and authentication. Use the browser tab the launcher opened. Check outputs in OBS. |
| Busy, expired or unconfirmed change | Inspect OBS before retrying. Look at Program, Preview, transition and output states. A successful write may have lost its reply. |
| Missing capture or silent meter | Check source activation, native dimensions, permissions, mute, input peaks and track assignments. |
| Snapshot unavailable | Inspect the native pane. Switch off snapshot polling if needed. |
| Show finished | Export logs before closing the tab. Check intended outputs, then stop the bridge with Control-C. |
