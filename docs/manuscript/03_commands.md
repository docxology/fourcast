# What a Take request commits to

A cue names a target. A take acts on whatever is queued when OBS processes the transition. That difference matters if another operator, a hotkey or a second client can change Preview. It also explains why repeating the last request can produce an entirely different picture.

## Two interfaces and one controlling tab

The browser sends JSON to a Python server on the loopback interface. The bridge checks the host, origin and session key. The OBS credential stays with the bridge. Keep the launch link, local bindings and operator tab private. A screenshot can expose a meeting even in a read-only session.

A client reads the launch plan through `/launch` and the current desk through `/state`. A monitor image comes from `/snapshot`. The state, image and action routes compete for a shared lock. If the bridge cannot acquire it within the wait interval it reports that the desk is busy. This limits the risk that an operator action will sit behind a slow image request until the show has moved on.

A separate connection receives meter events. The `/meters` route reads the latest samples independently of the command lock. A responsive meter beside a stalled picture is therefore a plausible observation. It says little about whether the last scene command reached OBS.

## The reviewed state and the ticket

A state response includes a **guard**, a fingerprint of selected observations. Among them are the connection generation, profile, collection, scene identities and order, Preview item descriptions and monitored output state. The bridge tracks output restarts through changes in activity and decreases in elapsed duration. The guard excludes the continuously advancing clock. It also excludes the pixels inside a shared window.

A **ticket** associates that guard with a short-lived permission to try an action. In this implementation the bridge rejects a ticket older than five seconds. Polling supplies new tickets while the operator inspects the picture. The operator can take time to decide. Expiry limits the lifetime of an individual request.

When a request reaches the ticket check, the bridge removes its ticket, verifies the pairing and age, and clears other outstanding tickets on acceptance. The dispatcher checks the current context again. A change after the last check can still race with the write. No transaction spans the browser, the bridge, OBS and the presenter’s application.

## How a cue differs from a cut

For a cue, the bridge requests `SetCurrentPreviewScene` with a scene UUID, then queries Preview for that identity. For a cut or fade it chooses the requested transition kind, checks for an override where supported and temporarily adjusts the transition if necessary. The OBS request `TriggerStudioModeTransition` invokes the current transition in Studio Mode [@obsprotocol]. Its target is implicit.

The bridge waits for Program to match the reviewed Preview. It allows time for the swap to settle before attempting to restore temporary settings. A changed context, a newly active output or an intervening transition edit can make restoration inappropriate. Check the current picture and the selected transition separately. The intended picture can be correct while a temporary fade remains selected.

## Read the request as a decision

In the simulator the following body asks the bridge to cue Slides. The symbols G and T stand for the guard and ticket obtained together in one state response. In OBS the scene field carries the identifier returned in the scene list.

~~~json
{"action": "cue", "scene": "Slides", "guard": "G", "ticket": "T"}
~~~

After the cue succeeds, the operator inspects Preview. The next request uses a fresh pair from the updated desk. Both examples represent the body of a local action request. The browser supplies the session header separately.

~~~json
{"action": "take", "style": "cut", "guard": "G2", "ticket": "T2"}
~~~

The second body has no scene field. A programmer inspecting the request in isolation cannot reconstruct the intended title. To explain a disputed take, retain the operator’s intended title and observed scene identities alongside the outcome. Keep the credentials and actual tickets out of that record.

## Why an automatic retry is unsafe

Birrell and Nelson describe a persistent difficulty of remote procedure calls. A caller can learn that communication failed while remaining uncertain whether the operation executed [@birrell1984]. The distinction also applies across a local process boundary. The HTTP specification ties safe automatic retries to the intended effect of repetition and the evidence available about the first attempt [@http2022].

A second take may put the old Program back on screen if the first transition swapped the scenes. If someone cued a third composition in the interim, it could show that instead. A fresh ticket makes another attempt possible. It cannot establish what the prior attempt did.

One stronger design couples an operation with a durable completion record that a retry can locate [@lee2015]. FourCast keeps tickets in memory and cannot commit such a record atomically with an OBS transition. The distinction sets the scope of the claim tested below. A replay with the same consumed ticket should fail. Whether a prior take occurred is a separate empirical question.
