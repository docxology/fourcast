# Follow one command from request to readback

FourCast serves the operator tab from a Python bridge on the same computer. The bridge holds the OBS credentials. The browser receives a separate key for the local session. Treat the launch link and browser session as sensitive. Use a single controlling tab and keep meeting invitations, service credentials and private capture details out of shareable examples.

## Observe and guard

Before a take, read the profile and collection, identify both scenes and inspect the source content. A change elsewhere in OBS can make an earlier decision obsolete. For example, an operator might cue a holding card in OBS while the browser still displays slides.

The bridge issues a short-lived ticket with an observation of the show. In the reference implementation a ticket expires after five seconds and can authorize at most one dispatch [@bridge]. Normal polling renews the available ticket. The expiry limits how long an individual request remains usable. Take as long as needed to inspect Preview.

A separate check compares a fingerprint of the reviewed state with a fresh observation. The connection generation, output state and Preview items contribute to that comparison [@commands]. A reconnect can invalidate a decision even when every visible label looks the same. The fingerprint covers selected properties. It cannot detect a presenter advancing a slide inside an unchanged window.

## Act and reconcile

Choose a Cut for an immediate change or a Fade for a timed one. FourCast checks the target and transition settings, requests the take and reads back the Program identity. A temporary transition may need restoration. When other controls change the transition or the show context during the operation, inspect the current settings before making another take.

A scene can be reported as current before the switch has settled. FourCast allows the swap to settle, rechecks the transition and verifies the restored name. An output that starts during a Test session can prevent restoration. Check the native transition control after any interruption. A new request must be based on the picture you now see.

OBS processes several requests during this sequence. A second controller can change state between requests. The operator closes that gap by inspecting the native Program picture, identifying the next Preview scene and checking the intended audio channels.

If the browser loses a reply, **stop before repeating the action**. A second Cut could put the previous scene back on Program. Read Program and Preview in OBS first. If Program already contains the intended picture, reconcile the rundown and continue. If the old scene remains, establish the current queue and review it again before requesting a new take. Leave an unresolved case to the native controls.
