# How much can the scene pair tell us?

In Experiment 3, a 503 occurs in every trial. Yet the next question has several possible meanings. Did the cut happen? Is Holding ready to take? Will the next request succeed? A display can settle one of these questions while leaving the others open.

## A criterion for answering a question from a display

Let $z$ denote one possible history up to a read. Let $h(z)$ be the visible fields and $g(z)$ the answer we want. An exact decoder $f$ with $g=f\circ h$ exists on the histories under consideration precisely when

$$
h(z)=h(z')\ \Longrightarrow\ g(z)=g(z').
$$

**Proof.** Equal inputs give the same decoder output. Conversely, choose one history for each observed value and give the decoder that history’s answer. The implication guarantees that any other choice gives the same answer. The criterion applies only to the histories included in the comparison.

For the two faults in Experiment 1, let the question be whether a transition completed. The two identical status codes and different counts violate the criterion. Adding Program resolves that particular collision. Now hold both scene names fixed and replace paper 233 with 196 in the shared source. The scene pair fails the same test for the title. This second comparison is a constructed source change. The adapter did not inspect a slide.

This gives a practical audit for a proposed display. Start with a claim such as “the viewer saw the new title.” Try two histories in which all proposed fields agree and a receiver stalls in just one. A single collision defeats the decoder on that set. Passing a finite list of checks leaves open collisions outside the list. The distinction also explains why a new scene label and a picture from a second receiver can have very different value.

## Four equally weighted situations

Take the four combinations of fault and cue timing in Experiment 3. The two policies agree on the evidence before retrying in every combination. Count each combination once and assign probability one quarter by design. Let $Z$ index the combination and $O$ the fields shown. Shannon’s measure counts distinctions among possible messages [@shannon1948]. With logarithms to base two, the uncertainty and the information gained are

$$
H(Z)=-\sum_z p(z)\log_2 p(z),\qquad I(Z;O)=H(Z)-H(Z\mid O).
$$

Here conditional entropy averages the uncertainty in each group over its probability. These observations are deterministic functions of the design cell. Consequently $I(Z;O)=H(O)\leq\log_2|\mathrm{im}\,h|$. Only outcomes actually possible under this design enter the bound. Character count and monitor resolution play no role.

Program partitions the four situations into two groups. The pair separates all four, including whether a competing cue was placed before or after the read. This last inference is possible only because the script guarantees one competing cue. A real operator who sees Holding queued cannot infer that someone will replace it a moment later.

\clearpage

![Each row uses the first response and the subsequent read, before the policies diverge. Each vertical block groups rows with the same evidence so far. Cue timing is relative to the read. Preview separates the two rows with Opening on Program. Only one has Holding queued. The competing cue in that row later makes the retry stale.](figures/evidence.svg){#fig:evidence}

## Knowing the present and predicting the next write

Define $D=1$ when Holding is absent from Program and present in Preview at the read. In the Opening group exactly one of two rows qualifies. In the Holding group neither qualifies. Thus $H(D\mid\mathrm{Program})$ is half of one bit plus half of zero bits. Adding Preview removes the remaining half bit. Of the full extra bit that Preview provides about the experiment, only half a bit bears on this particular predicate.

A status-only observer can always answer “no” and be right in three of four cells. With symmetric error costs, seeing Program still gives three correct answers in expectation under optimal guessing. Both Opening cases tie. The scene pair raises the score to four. Information gain and a change in the best decision need not coincide. Blackwell’s comparison of experiments explains why the extra field cannot hurt an ideal decision maker who can ignore it at zero cost [@blackwell1953]. An operator who must divert attention to read it faces a different cost.

The single qualifying row is also the one where the later cue invalidates the pair rule’s retry. It receives 409. If the aim were to *predict* a successful retry, these traces would be a poor training set. The pair rule attempts only one retry and the outcome of a withheld action is unobserved under that rule.

## How many titles fit inside Slides?

Draw one of the 126 catalog entries uniformly, regardless of duration. All have the same role. The uncertainty about the catalog number given Slides is $\log_2 126=6.98$ bits. Naming the episode reduces it to $\log_2 14=3.81$ bits. Naming the episode and the side of the break leaves $\log_2 7=2.81$ bits. Reading a unique catalog number resolves the scheduled entry. The source could still display a different document. Sampling a random minute instead would give longer talks more weight.

\clearpage
