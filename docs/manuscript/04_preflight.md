# Reading the frame and tracing the sound

An operator can select the correct scene and still show a presenter tile, hide a figure legend or capture the same remote voice twice. The following checks use the image boundary and the audio route as independent evidence. Perform them on isolated material with all real outputs idle.

## Crop coordinates and retained pixels

Use a test slide with visible corner marks, a title and a small label near the bottom edge. Choose a visible, unlocked item in Preview. Confirm that Program does not include the same scene through nesting. Check the current capture again if a meeting window changes size or adds a participant strip. An old rectangle can remain valid in pixels while cutting through the new page.

The crop editor takes four coordinates in native source pixels. The first retained pixel is at the left and top coordinates. The right and bottom coordinates point just beyond the retained region. A source of 1920 by 1080 pixels with an inset of one twelfth on each edge gives the following construction.

![The gray band is removed. The upper-left dot is included in the result. The lower-right dot marks the exclusive boundary. Subtraction within each axis gives the retained size, while subtraction from the source extent gives the margin to remove.](figures/crop.svg){#fig:crop}

Enter the edges in order as 160, 90, 1760 and 990. Subtracting the first coordinate on each axis from the last yields 1600 by 900. The picture retains its original aspect ratio. Typing 160 for the right edge would leave zero width, since that number also names the first retained column.

## Legibility at display size

Read back the crop, then inspect all four marks and the smallest label in native Preview. A correct rectangle can still occupy too little of the canvas. Adjust scale and placement separately in OBS. If the capture mixes a participant strip and slides, inspect the gap between them before removing it. A layout change during the talk can move content across that boundary.

Save the original edges and transform before experimenting. Restore them afterward and verify the result visually. A screenshot taken before the shared window settled is a poor basis for the next crop. Wait for a stable source and repeat the corner check.

## Separating the microphone and the remote voice

Ask the local speaker to say a short phrase while the remote speaker is quiet. Reverse the roles with a different phrase. Hover over the meter to compare the input peak and post-fader readings. The two bars show left and right post-fader levels. The short gray and red traces follow the input and strongest post-fader peaks respectively. Observe which other channels respond. A moving microphone meter while the guest speaks may indicate acoustic pickup. A second application channel moving in step suggests overlapping capture paths.

If input activity is present but the post-fader peak is low, inspect mute and gain. If both respond, check the track assignments and monitoring route. Shared inputs can affect Program even during a Preview edit. A missing meter sample calls for a fresh observation. Silence during a pause is inconclusive.

Restore the mixer settings and record which path was actually checked. The offline exercise can test whether the intended local channels responded independently. Determining what a listener heard requires a separate observation downstream.

## What the eight-second peaks measure

Open **Audio routing**. Ask the host to speak alone. Let the levels settle before choosing **Hold A**. Repeat with the guest and choose **Hold B**. The desk starts a new window at each hold. It keeps the largest sampled input peak and the largest sampled post-fader peak for each source over at most eight seconds. Input covers all reported channels and post-fader the first two. The two maxima can occur at different times. Subtracting them does not measure the gain at any one instant.

| Illustrative input | Host speaks, A | Guest speaks, B |
| --- | --- | --- |
| Local microphone | $-12$ / $-18$ | $-44$ / $-50$ |
| Guest application | No finite peak | $-10$ / $-16$ |
| Desktop capture | No finite peak | $-10$ / $-16$ |

Table: Constructed input and post-fader peaks in dBFS with a fixed gain of $-6$ dB and no filters. The matching rows in B suggest a routing check. Two different signals can share these maxima. To investigate duplication, inspect sources and the mix sent to the delivery track. No audio was collected for this table.

A request samples a meter cache. A short transient may fall between observations, and a cached reading may cross a pass boundary. Allow a quiet interval and repeat an ambiguous comparison. **Waiting** indicates a gap. A dash within a sampled pair means no finite peak was reported. Even with complete readings the traces cannot establish programme loudness. ITU-R BS.1770-5 specifies separate procedures for loudness and true peak [@itu1770]. EBU R 128 puts these measurements into a normalization policy for broadcast exchange [@ebu128]. A streaming destination can have a different delivery specification.

## Hearing a number through another voice

Koelewijn and colleagues adjusted competing sound to obtain comparable sentence intelligibility. A single competing talker elicited greater peak pupil dilation than the noise conditions, consistent with greater listening effort [@koelewijn2012]. A correct answer can therefore coexist with a demanding listening task. For a consented replay compare two narrations of the same measurement, with and without a competing voice. Keep the rest of the mix fixed. Ask listeners to report the value and unit, then rate the effort required. A meter cannot supply either answer.
