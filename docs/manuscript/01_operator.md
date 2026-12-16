# The right scene can show the wrong paper

Consider a rehearsal. At minute eight, the host introduces *Fourfold Vision*. The running order highlights the right title. OBS Studio reports that Slides is on Program. A viewer looking at the picture can still read *Blakean Entomology*. To discover the error, someone must read inside the frame.

A delayed confirmation creates a second risk. An operator may repeat a transition that already succeeded. In one case the picture should change while its scene identifier stays fixed. In the other, changing the identifier again would discard the intended picture. This paper uses FourCast, a browser interface for OBS Studio, to study how a producer can tell those situations apart.

We follow a cue through three changes of scale. A crew times a shot against the speaker’s turn. A control bridge reports what it could verify. A person interprets the resulting evidence. The same method recurs at each scale. Hold one observation fixed, vary the history behind it and ask whether the answer to the producer’s question changes.

## Four places to look after a handoff

The **rundown** is the ordered list of topics, durations and intended scene roles. The operator can select the closing card during a rehearsal or skip ahead during a discussion. That choice records intent. **Preview** is the composition queued in OBS Studio Mode. **Program** is the current composition in OBS. A **destination** is an independently observed receiver, such as a player monitoring a delivered stream.

Only the first three are visible from the desk. In an offline rehearsal, mark the destination *unobserved*. An advancing timer or a moving local meter cannot tell the operator what arrived downstream.

## What the operator must remember

Endsley distinguishes perceiving relevant cues, understanding their significance and anticipating what happens next [@endsley1995]. The distinction suggests a useful question for an observer watching a rehearsal. Can the producer identify the current picture, explain why the next title is selected and predict the result of pressing Cut? Counting visible labels would miss the difference between reading a scene name and recognizing the wrong paper.

\clearpage

![ReviewStream in the simulator. The highlighted review on the right shares its Slides role with several later items. Preview shows Presentation while Program still shows Opening. The rundown compares its selection with the two scene identities. Inspect the title inside the picture as well. The meters below use simulated samples.](../fourcast.png){#fig:desk}

Sarter and Woods describe how multiple automation modes complicate supervisory control [@sarter1995]. To predict what a button will do here, distinguish the desk’s permission level, Studio Mode in OBS and the activity of each output. A label such as “test” answers only one of those questions.

In Tower of London tasks, preparation time aided resumption and changed visual cues impaired goal retrieval [@hodgetts2006]. A persistent cue might help a producer recover the topic after a question. Could the same highlight draw attention away from a changed Preview?

## Two ways for a transition to be correct

When consecutive reviews share Slides, taking Preview cannot turn the page. Advancing the shared document may immediately change Program. To hide navigation, first take a verified holding card or prepare the page in an independent source.

**Target correctness** means the intended scene is current. **Content correctness** requires the right paper, framing and sound. Our switcher trials score the first. The proposed operator study scores one aspect of the second by asking which title a person can read.

\clearpage
