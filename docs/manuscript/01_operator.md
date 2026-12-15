# One desk, three independent decisions

The most useful question to ask before a transition is “What will change if I press this button?” FourCast separates the decision to discuss a topic from the decisions to prepare a picture and put it on Program. A single operator can move ahead in the plan while leaving the current picture in place.

| Action | Expected change | Check before proceeding |
| --- | --- | --- |
| Select a segment | The agenda highlights a topic. | Read the title and planned duration. |
| Cue a scene | Studio Mode queues a composition. | Inspect the actual Preview in OBS. |
| Cut or Fade | The queued scene becomes Program. | Confirm the picture and sound in OBS. |

The three decisions can fall out of step for good reasons. A guest may still be answering while the operator searches for the next paper. Two papers may share one slide scene. A guest may also skip a topic. Mark the skipped item as deferred so it remains available for a later discussion. Check the actual slide even when the scene name looks right.

## Choose an operating mode

Start with `fourcast` for a self-contained practice show. The rehearsal adapter generates pictures and meter readings and keeps simulated output activity in memory [@simulation]. Use this mode to practice a recording confirmation or a transition without involving a device.

Use `fourcast --mode monitor` to inspect a real OBS session. Confirm the profile, scene collection and output indicators in both applications. Monitoring can reveal private source names and pictures. Keep the operator tab outside every captured display.

Use `fourcast --mode test` for a hands-on check with real OBS and idle outputs. Scene changes, item edits and mixer moves affect OBS. The test mode blocks output commands and inhibits changes when it detects active outputs. Check OBS directly if an output is unavailable or its state is unclear. Other applications, hotkeys and the OBS interface can still change the same session.

Use Control only when the operator intends to change a real production. A transition can immediately reach an audience if streaming is already active. The separate output permission is unnecessary for every exercise in this guide.
