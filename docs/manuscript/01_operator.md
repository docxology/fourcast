# What can the producer verify?

At minute eight of a review show, the host introduces *Fourfold Vision*. The running order highlights the right title. OBS Studio reports that Slides is on Program. A viewer looking at the picture can still read *Blakean Entomology*. To discover the error, someone must read inside the frame.

A delayed confirmation creates a second risk. An operator may repeat a transition that already succeeded. In one case the picture should change while its scene identifier stays fixed. In the other, changing the identifier again would discard the intended picture. This paper uses FourCast, a browser interface for OBS Studio, to study how a producer can tell those situations apart.

## From the running order to a viewer’s screen

The **rundown** is the ordered list of topics, durations and intended scene roles. The operator can select the closing card during a rehearsal or skip ahead during a discussion. That choice records intent. **Preview** is the composition queued in OBS Studio Mode. **Program** is the current composition in OBS. A **destination** is an independently observed receiver, such as a player monitoring a delivered stream.

The first three are visible from the desk. The fourth requires another observation point. For an offline rehearsal the correct disposition of the destination check is *unobserved*. A running encoder, an advancing timer and a moving local meter each answer a different question.

![ReviewStream in the simulator. The highlighted review on the right shares its Slides role with several later items. Preview shows Presentation while Program still shows Opening. The rundown compares its selection with the two scene identities. Inspect the title inside the picture as well. The meters below use simulated samples.](../fourcast.png){#fig:desk}

## Recognizing the state of the desk

Endsley distinguishes perceiving relevant cues, understanding their significance and anticipating what happens next [@endsley1995]. The distinction suggests a useful question for an observer watching a rehearsal. Can the producer identify the current picture, explain why the next title is selected and predict the result of pressing Cut? Counting visible labels would miss the difference between reading a scene name and recognizing the wrong paper.

Mode awareness adds a second difficulty. Sarter and Woods describe the monitoring demands imposed by multiple automation modes in supervisory control [@sarter1995]. On this desk, a single word such as “test” can hide three independent facts. FourCast has a permission level. OBS has a Studio Mode setting. Each output has its own activity state. An operator needs all three facts to predict whether an action is available and where it could be seen.

\Needspace{8\baselineskip}

A cue that helps a producer remember a goal can also outlive the conditions under which it was chosen. In experiments with Tower of London problems, Hodgetts and Jones found that time to prepare for an interruption aided resumption and that changing visual cues impaired goal retrieval [@hodgetts2006]. The distinction suggests two tests for this desk. Can the producer recover the chosen topic after a question? Can the same producer detect a changed Preview while that topic remains highlighted?

## A decision rule for a shared scene

Consider two consecutive reviews that use Slides. The next topic differs, yet Slides is already on Program. A second take cannot advance the document. Changing the page in the shared source may update Program immediately. If the next paper must remain hidden, first take a verified holding card or prepare an independent source that cannot affect the current composition.

This example distinguishes two kinds of correctness. **Target correctness** means the requested scene became current. **Content correctness** means the intended paper, framing and sound were present. A scene query can help establish the former. The latter requires inspection of the material. Our switcher experiments score target correctness. The proposed operator study scores the title a person can actually read.
