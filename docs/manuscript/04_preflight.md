# Inspect the picture and the sound

Before changing a real show, record enough of the initial state to restore it. Include the profile, collection, Studio Mode setting, Program and Preview scenes, transition and duration, input gains and mute states. Verify streaming, recording, replay buffer and virtual camera status in OBS. For an offline exercise, use a dedicated collection with idle outputs and a test card whose edges are easy to recognize.

## Work in source pixels

Choose an unlocked image item in Preview. Confirm its scene differs from Program and check whether Program nests that scene. A nested scene can contribute visible pixels even when its name differs from the top-level Program scene. FourCast checks the active scene, item identity, geometry and lock before applying a crop [@geometry].

Consider a source 1920 pixels wide and 1080 pixels high. Its useful picture starts at horizontal coordinate 160 and vertical coordinate 90. The first pixels outside the useful picture on the other two sides are at 1760 and 990. Enter the four edges in the order left, top, right and bottom.

| Quantity | Horizontal | Vertical |
| --- | --- | --- |
| Source extent | 1920 | 1080 |
| First retained coordinate | 160 | 90 |
| Exclusive end coordinate | 1760 | 990 |
| Retained size | 1600 | 900 |
| Far edge removed | 160 | 90 |

Subtracting the start from the exclusive end gives a 1600 by 900 picture. The retained image keeps the original sixteen-to-nine aspect ratio. The right crop is the source width minus 1760. Entering 160 as the right **edge** would leave a rectangle of zero width.

After applying the crop, compare the returned coordinates with the plan. Inspect all four corners of the native Preview after the renderer updates. Check that the smallest labels are legible and that the frame still fits the layout. Position and scale require separate attention. Restore the original coordinates before leaving the exercise.

## Trace one audio path at a time

An input can feed several scenes. Changing its mute or gain can affect Program while the operator edits a different scene in Preview. Choose an isolated test input and check its track assignments and monitoring route before touching the fader.

Observe a short phrase from the local speaker, then one from the remote speaker. Compare input peaks and post-fader peaks for each phrase. FourCast receives meter events on a separate connection and expires old samples [@meters]. An unavailable reading calls for a fresh observation. Silence during a pause gives little evidence about the signal path.

If the input peak rises while the post-fader reading stays low, inspect mute and gain. If both rise, verify the desired track assignment. If two remote channels respond to the same phrase, inspect overlapping application and desktop captures. Restore the original mixer settings. An offline check ends at the local signal path. Audience delivery requires separate verification.
