# Which picture comes next?

A guest is finishing a paper while the host opens the next one. Both papers use the same slide capture. The agenda highlights the new title, OBS reports the expected scene, and the captured window still displays the previous paper. All three observations can be accurate at once.

This is the central design problem for FourCast. The producer wants to change what the audience sees. The software can address a scene by identifier. The guest can change what that scene contains without changing its identifier. Which observations justify a cut, and which observations establish its effect?

## Four observations with different lifetimes

The **rundown** is the ordered list of topics, durations and intended scene roles. The operator can select the closing card during a rehearsal or skip ahead during a discussion. That choice records intent. **Preview** is the composition queued in OBS Studio Mode. **Program** is the current composition in OBS. A **destination** is an independently observed receiver, such as a player monitoring a delivered stream.

The first three are visible from the desk. The fourth requires another observation point. For an offline rehearsal the correct disposition of the destination check is *unobserved*. A running encoder, an advancing timer and a moving local meter each answer a different question.

![ReviewStream in the simulator. The highlighted review on the right shares its Slides role with several later items. Preview shows Presentation while Program still shows Opening. The rundown compares its selection with the two scene identities. Inspect the title inside the picture as well. The meters below use simulated samples.](../fourcast.png){#fig:desk}

## Why separate selection, cue and take?

Endsley distinguishes perceiving relevant cues, understanding their significance and anticipating what happens next [@endsley1995]. The distinction suggests a useful question for an observer watching a rehearsal. Can the producer identify the current picture, explain why the next title is selected and predict the result of pressing Cut? Counting visible labels would miss the difference between reading a scene name and recognizing the wrong paper.

Mode awareness adds a second difficulty. Sarter and Woods describe the monitoring demands imposed by multiple automation modes in supervisory control [@sarter1995]. On this desk, a single word such as “test” can hide three independent facts. FourCast has a permission level. OBS has a Studio Mode setting. Each output has its own activity state. An operator needs all three facts to predict whether an action is available and where it could be seen.

These studies motivate the interface questions. Their settings differ from a producer switching a webcast. An evaluation must determine whether the additional distinctions help an operator resume work or simply add more places to look.

## A decision rule for a shared scene

Consider two consecutive reviews that use Slides. The next topic differs, yet Slides is already on Program. A second take cannot advance the document. Changing the page in the shared source may update Program immediately. If the next paper must remain hidden, first take a verified holding card or prepare an independent source that cannot affect the current composition.

This example distinguishes two kinds of correctness. **Target correctness** means the requested scene became current. **Content correctness** means the intended paper, framing and sound were present. A scene query can help establish the former. The latter requires inspection of the material. The experiment below deliberately measures only the former.
