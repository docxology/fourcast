# From an operator’s intent to an OBS request

Cue names the scene the operator wants. Take acts on whatever is queued when the switcher processes the transition. The difference is easy to miss because both commands can produce exactly the picture the operator expects. It becomes consequential the first time a reply arrives late or a second operator intervenes.

## The path from the browser to OBS

The browser sends JSON to a Python server on the loopback interface. This bridge checks the host, origin and session key. It keeps the OBS credential on the server. The launch link, bindings and screenshots can reveal local details, so the operator keeps them private.

The browser reads the show plan through `/launch`. Three other routes share a lock. The `/state` route reads the switcher, `/snapshot` retrieves a monitor image and `/action` submits a command. The bridge allows 550 milliseconds to acquire the lock. If a screenshot occupies it for longer than the waiting request can tolerate, the bridge returns HTTP 429 before it looks up an action ticket. The bound applies to waiting for entry. A request that has entered can take longer to finish.

Meter events arrive on a separate connection. The browser can read recent samples from `/meters` while the command path is busy. A moving meter beside a stalled picture therefore tells the producer little about the last transition.

## The state a ticket authorizes

A **guard** is a fingerprint of selected observations. These include the connection generation, profile, collection, scene identities and order, Preview items and monitored output state. The bridge obtains Program and Preview identities from one scene list. It tracks output restarts through changes in activity and decreases in elapsed duration. Advancing clocks and pixels within a shared window fall outside the fingerprint.

A **ticket** allows one attempt with a particular guard. At the ticket check the bridge removes the supplied ticket and checks its pairing and age. Tickets older than five seconds fail this check. Acceptance clears the remaining tickets. Polling replenishes them, so a producer may spend longer than five seconds examining a slide.

The dispatcher checks the current context again before acting. A second controller can still intervene after the last check. The guard also remains unchanged when a guest advances a page inside an otherwise unchanged capture. The operator must read the actual slide.

## A cue has an explicit destination

The first request below asks the simulator to queue Slides. In a real collection the scene field carries the scene’s unique identifier. G and T stand for values returned together by the bridge. Both examples omit the session header.

~~~json
{"action": "cue", "scene": "Slides", "guard": "G", "ticket": "T"}
~~~

The bridge calls `SetCurrentPreviewScene`, then checks Preview. After inspecting the result, the operator can request a cut with a fresh pair of values.

~~~json
{"action": "take", "style": "cut", "guard": "G2", "ticket": "T2"}
~~~

The second body contains no destination. The bridge checks the transition, considers scene overrides where supported and temporarily changes settings if needed. The OBS request `TriggerStudioModeTransition` acts on the queued scene [@obsprotocol]. The bridge waits for Program to match the reviewed Preview and allows the swap to settle. An intervening settings change can prevent restoration of a temporary transition. Inspect the current picture and the selected transition separately.

## Why a request identifier cannot prove completion

An OBS WebSocket `requestId` matches a response to a particular call. A FourCast ticket indicates eligibility to attempt a command. A durable operation identifier could let a caller ask for the outcome of an earlier attempt. Only the first two appear on this path.

The distinction matters even across processes on one machine. In Birrell and Nelson’s remote procedure call system, an exception could leave a caller uncertain whether the callee ran once or never ran [@birrell1984]. Their guarantee applies to that protocol. A FourCast action can issue several OBS requests, including a transition change, the cut itself and an attempt to restore prior settings.

HTTP defines idempotence in terms of the intended effect of repetition. Its guidance on retrying a request depends on that effect and on evidence about the original attempt [@http2022]. A second Cut after a scene swap can restore the old picture. A third composition cued in the meantime can produce a third outcome.

Google’s request identification guidance recommends returning a previous successful result for a recognized duplicate where possible [@aip155]. RIFL pairs a stable identifier with a completion record stored atomically with the mutation and locates that record on retry [@lee2015]. FourCast cannot commit a local record atomically with an OBS transition. A consumed ticket can prevent replay while leaving the original outcome unknown.

## What a read-only assistant can verify

A separate Model Context Protocol service exposes tools for inspecting public examples, computing timings, finding bibliographic records and checking an inline agenda [@mcptools]. It uses standard input and output. By default it has no OBS connection.

An optional read-only tool compares two switcher observations. It reports scene counts, output flags and whether Preview matches Program. It omits names, images and local identifiers. Agreement at two times is compatible with a change and a reversal between them. The tool cannot identify the paper on screen or initiate a transition.
