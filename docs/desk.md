# The operator desk

Start with `fourcast` for a simulated show. Load any example under **Bundles** and rehearse the following sequence. The current mode and output state remain visible across layouts.

## Set up the workspace

Press **Ctrl K** or **⌘ K** for Quick actions. Filter by name, then press Enter to open the first available tool. Use **/** for scene search. The optional numeric shortcuts in Desk settings cue Preview in displayed scene order. They never trigger a transition.

| Preset | Starting arrangement |
| --- | --- |
| Studio | Scenes, Preview sources and Audio mixer |
| Interview | Audio mixer followed by Scenes |
| Presentation | Scenes and Preview sources |

Use the arrows to move panels and the checkboxes to change visibility. Keep at least one panel. Export the layout as a small JSON file and import it on the second desk. This file carries module order, visibility and the health strip setting. It excludes operation permissions, numeric shortcuts, snapshot preferences, notes, audio settings and scene names. The gear and main monitors stay accessible so you can return to Studio.

The current tab remembers one layout per mode, profile and scene collection. The shortcut and automatic snapshot switches apply across the tab. If storage fails, the desk warns you and keeps changes in memory. Export your work before reloading. Reopen the launch URL from the terminal if the session can no longer authenticate.

## Check readiness

Open **Preflight**. Compare observed OBS state with the native application. Add your own setup checks, such as a lower third spelling or a particular graphics route. Check each item only after observing it. The checklist can hold sixteen items. **Reset checks** clears ticks while retaining labels.

Ticks clear on a new plan, reload, disconnection or change of setup. Close and reopen Preflight to refresh its OBS observations. Operator checks are local reminders and confer no permission to control an output.

## Follow the current segment

The selected row shows the bound scene. The status above the timer identifies whether that scene is on Program, in Preview, missing or waiting for a cue. Reusing one scene across several slides can give a correct name with the wrong picture. Read the title in native Preview.

The progress bar counts decisions by row. Open **Progress** to inspect remaining scheduled minutes, undo the last status change or jump to the next pending segment. The time budget of a deferred row remains in the original schedule. Selecting another row resets the segment countdown. Selecting the same row leaves it running.

## Handle audience questions

1. Open **Q&A** alongside the monitors. Paste or type a question and press Enter. Pin a question to move it above the rest. The active segment timer and Cue remain available.
2. Optionally open **YouTube chat** and enter a video ID or HTTPS watch, live or share URL. FourCast extracts the video ID. **Open chat** and **Watch page** are external links. Only following a link contacts YouTube. If chat is unavailable, check the [YouTube chat settings](https://support.google.com/youtube/answer/2524549) and the watch page. Copy questions into the queue manually.
3. Choose **Answered** on a question to move it to the answered list. You can reopen it or remove it there. The desk accepts up to one hundred unique questions, each up to four hundred UTF-16 units.
4. Export questions before loading the next plan. The desk clears the current queue and video ID when you load a new bundle. **Export previous queue** retrieves the last nonempty queue for this setup. Later replacements can displace that copy.

Question text stays off Program. The question export contains the text and pin and answer flags. Treat the file as private. No message executes an OBS action. FourCast does not synchronize, moderate or post to a channel.

## Verify a request

Open **Action history** using the pulse icon. It holds up to forty recent requests from this desk in memory for the current setup. A request can succeed even if its reply is lost. Check native Program and Preview, then inspect the transition name and duration. A new take could switch back to the preceding picture. Another client can change OBS between observations. The history cannot reconstruct those edits.

Automatic snapshots expire if a round trip runs long. A stalled command displays a waiting notice. Meter traces cover the last eight seconds of readings. Gray shows the input peak, and red follows the strongest post-fader channel. A missing sample clears the trace. The two bars show post-fader levels. Hover for readings or use **Audio routing** for track and monitor assignments.

## Edit and hand off the log

Pause or resume the local run clock from **Log**. This does not pause OBS, recording or the segment countdown. Search entries, edit a label and its time, or undo the most recent removal before closing the log. Save or cancel an edit before exporting.

For a recording started thirteen seconds after the clock, preview chapters with an offset of `-13`. A mark at `00:02:13` becomes `00:02:00`. The preview rejects negative times and collisions. A single offset assumes continuous media. Adjust individual times after cuts or pauses. **Chapter text** uses the visible correction, excludes private notes and sorts marks. **Export log** includes all entries with their saved times, unaffected by that preview. Search filters only the display.

Loading a bundle retains the local clock and log. Export the old log and use **Reset log** when you intend to start a separate run. Keep the operator tab outside any captured display.
