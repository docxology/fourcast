# Experiment 2. The cost of a second cut

The paired faults distinguish two switcher states. To find out whether that distinction changes the decision, we held the goal fixed at Holding and varied what the client did after the error. Figure 3 presents the six resulting trials.

## Three responses to an unconfirmed cut

Each combination of fault and policy starts a fresh show. We inject the fault only during the first action, remove it, then request state in every trial. All three policies see the same scene pair for a given fault. The policies differ in how they use that observation.

1. **Replay** sends the original action unchanged, including the consumed ticket.
2. **Cut again** sends a Cut with the fresh guard and ticket regardless of which scene is current.
3. **Check first** sends a fresh Cut only if Holding is absent from Program and present in Preview. Otherwise it issues no action.

A separate final state request determines whether Program matches the target. The adapter counts transitions across the entire trial. We require both the intended final scene and exactly one completed transition. An even number of swaps could conceal an excursion through another scene.

## A successful second request can undo the first

After the dispatch fault, Program still showed Opening. Replay returned 409 and left it there. Both policies that used a fresh ticket sent a Cut, received 200 and reached Holding in one transition.

After the refresh fault, Holding was already current. Replay again returned 409. The unconditional second Cut returned 200 and put Opening back on Program. The client that checked the target issued no second action. It finished on Holding with one transition.

Across the six trials the client made eighteen state requests and eleven action requests. The unconditional retries both returned HTTP 200. Their response bodies reported different Program scenes. The same status accompanied a necessary change in one case and an unwanted reversal in the other.

## Why either monitor sufficed in these trials

In these two complementary scene pairs, either monitor alone would support the same choice. The trials cannot isolate the benefit of checking both. The simulation gives the operator a stable scene pair, working follow-up reads, an immediate swap and exclusive control. A real producer cannot assume any of these conditions. If both monitors lack the intended picture, the rule withholds a cut and leaves the problem unresolved. If a shared source changes while its identity stays fixed, the rule cannot detect it.

Use the observation to decide what is needed now. Wait for the transition to settle in OBS. Inspect the content on both monitors. If another person has intervened, establish who is switching before proceeding. A later observation of the right picture cannot tell a producer how long a wrong one might have been visible.

## Recording gaps in an incident log

In the two unconditional retries, the sequence of status codes was identical. An incident log containing only those codes would make a successful recovery indistinguishable from a reversal. Record the intended title before the first attempt. For each action, retain the observation time, scene pair before the command, status code and scene pair observed afterward. Keep tickets and session credentials out of the log.

A gap in the observation record carries information of its own. If the refresh fails, leave that observation missing and record the later reading at its actual time. Copying the later result back into the gap would make a possible intervening change invisible.

\clearpage
