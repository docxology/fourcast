# Abstract

When a video switcher reports an error, the operator must decide whether another cut would complete the intended change or reverse it. We used FourCast, a browser interface for OBS Studio, to examine what an operator can infer from the command response, the current scene on Program and the scene queued in Preview.

We ran three deterministic experiments against the HTTP bridge with a simulated switcher. In eight initial rehearsals, a fault before dispatch and a fault during the final state refresh each returned HTTP 503. Only the latter followed a completed cut. In six recovery trials, an unconditional retry with a fresh ticket reversed that cut. Checking the scene pair first reached the target in both fault conditions with one transition each.

Eight further trials introduced a competing cue. When it preceded the recovery read, checking Program alone permitted a cut to the wrong scene. Checking Preview as well prevented that cut but left the original goal unresolved. When the cue followed the read, the bridge rejected both stale retries.

A scene check also has a content limit. In nine example schedules, 108 of 126 paper starts reuse the preceding scene role. The experiments establish how the bridge handles selected command sequences. A proposed operator study tests whether preserving the intended title alongside the observed scenes helps people detect the wrong material.
