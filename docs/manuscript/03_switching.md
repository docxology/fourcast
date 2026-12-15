# Experiment 3. Another operator changes Preview

In all six recovery reads in Experiment 2, finding Opening on Program implied that Holding was still queued. We broke that relationship by inserting a cue from outside the bridge. This lets us ask whether a current observation can authorize the wrong action.

## A cue on either side of the recovery read

Each trial starts with Opening on Program and Holding in Preview. The first attempt to take Holding encounters one of the previous two faults. A direct call to the simulated switcher models another operator queueing Slides independently of the bridge’s ticket store. We place that cue immediately before or immediately after the recovery read. No clock or random delay determines the order.

The **Program rule** requests a fresh Cut whenever Holding is absent from Program. The **pair rule** also requires Holding to be in Preview. Each rule gets a new show for each combination of cue timing and fault. Both rules retain the original goal of Holding throughout.

## An up-to-date observation can support the wrong cut

| First fault | Cue relative to read | Program rule | Pair rule |
| --- | --- | --- | --- |
| Dispatch | Before | Slides (200) | Opening (hold) |
| Dispatch | After | Opening (409) | Opening (409) |
| Refresh | Before | Holding (hold) | Holding (hold) |
| Refresh | After | Holding (hold) | Holding (hold) |

Table: Each result gives final Program and the reply to the retry. A hold means the rule issued no second action. Each of the eight trials began with HTTP 503. Holding is the target scene. Opening leaves the original goal unresolved.

After a dispatch failure and an early cue, the bridge correctly reported Opening and Slides. A fresh ticket covered exactly that scene pair. The Program rule took Slides. The pair rule left Opening current. The bridge had no reason to refuse the first decision because the observed context was still current. Only the client knew that the intended destination was Holding.

Moving the competing cue to the other side of the read changed the result. Both rules now saw Holding queued and attempted a cut. The test confirmed that each request passed ticket admission and reached the dispatcher. The changed context produced 409 before either retry changed Program. In all four refresh trials the first cut had already reached Holding, and both rules left it there.

## Refusing an action and completing a task

A guard can detect a change since the last observation. It cannot recover an intention that predates the observation. The pair rule avoided a wrong cut in the first row, yet the producer still needed to coordinate with the other operator and cue Holding again. The next step was a conversation.

These trials model a competing cue at two specified times. They leave open the interval between the final check inside the dispatcher and the write in OBS. They also assume that the source behind a scene identifier remains unchanged.

\clearpage
