# Experiment 1. Two causes of HTTP 503

Can an operator infer from an error response whether Program changed? A single pair of episodes with identical response codes and different final scene identities would rule out that inference. We constructed such a pair and added six comparison conditions to identify where the bridge refuses work.

## Apparatus and outcome measures

Each episode starts a fresh loopback server attached to the in-memory rehearsal adapter. The ordinary HTTP handler, ticket store, dispatcher and transition code execute in the test process. The adapter supplies Opening on Program and Holding in Preview. A counter advances only after the adapter completes a transition request. No connection to an OBS instance or streaming service is made.

The client requests state and sends a Cut with the returned guard and ticket. In the replay condition it sends the identical command twice. For each episode we retain the HTTP status sequence, the completed transition count and both scene identities from a separate state request after the intervention ends. The counter distinguishes a completed transition from a final scene that might also have been reached by other means.

## Fault injection and comparison conditions

The baseline leaves the show unchanged before the request. For a stale observation we replace Preview with Slides after the initial read. For expiry we subtract six seconds from the ticket’s stored issue time. To induce contention we hold the shared lock across the action request. In the output condition the simulated recording is already active when the desk first reads state in Test mode. All other episodes use Rehearsal mode.

The paired faults raise the same runtime exception at two different boundaries. The early fault raises the exception as dispatch begins. The late fault replaces the state refresh performed by the HTTP handler after dispatch returns. The fault is removed before the separate state request. Both faults are deterministic interventions. Neither depends on the timing of a network outage.

## Nine action requests in eight rehearsals

| Intervention | HTTP status | Cuts | Program | Preview |
| --- | --- | ---: | --- | --- |
| Baseline | 200 | 1 | Holding | Opening |
| Preview changed | 409 | 0 | Opening | Slides |
| Ticket replayed | 200 then 409 | 1 | Holding | Opening |
| Ticket expired | 409 | 0 | Opening | Holding |
| Lock held | 429 | 0 | Opening | Holding |
| Recording active | 409 | 0 | Opening | Holding |
| Dispatch failed | 503 | 0 | Opening | Holding |
| Refresh failed | 503 | 1 | Holding | Opening |

Table: Each row starts with a fresh show. The Cuts column totals completed simulated transitions across the row. Program and Preview come from the final state read.

Each episode also included two state reads. The first action in the replay episode completed a cut. The subsequent refusal left the count at one. That result alone cannot isolate ticket enforcement because the first cut also changed the guard. The handler checks the consumed ticket first. The two fault episodes produced the same status and different transition counts. Reading Program distinguished the outcomes because the initial scenes differed and the simulation excluded competing writers.

## The limits of a status code

In this handler a refusal before an attempted write produces 409. Once a write has been attempted, a refusal during verification or restoration produces 503. The 409 in the replay row belongs to the second request. The first had already returned 200. A 503 here is FourCast’s way of reporting uncertainty. HTTP alone supplies no execution history. If the show changes, the bridge can also skip restoring transition settings and attach an advisory to a 200 response. Read the advisory even after a successful cut. These selected cases cannot estimate a production failure rate.

On a real desk, another client could change Program between a take and the check. Two changes could even restore the original picture. A fresh observation supports the next decision about what is needed now. Reconstructing the exact history would require additional evidence, such as a time-aligned event trace and a recording of the rendered output.

\clearpage
