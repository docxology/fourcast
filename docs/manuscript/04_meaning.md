# Quantum cognitive semantics of “the right scene”

“Slides is right” can mean that the requested composition is on Program. It can also mean that the speaker’s paper is legible there. In the opening example the first reading is true and the second false. A producer who answers one question may have just changed the standard by which they answer the next.

## From a phrase to a pair of judgments

Bruza and colleagues ask whether interpretations of the constituents of a compound under different primes can be accommodated in a joint probability model [@bruza2015]. Hwang proposes a model in which readers’ judgments about a text depend on the probes they have already answered [@hwang2026]. These are different problems. A study of a production cue needs to distinguish the interpretation of the phrase from the effect of eliciting a second report.

First ask a separate sample what evidence would make “Slides is right” true. Code references to the scene label, the visible work, both, or a different criterion. Keep the original explanations. If almost everyone spontaneously uses the same criterion, the ambiguity account loses force even if an order effect appears later.

For the order test, show a frozen monitor with the requested role, resolved scene binding, actual Program label, expected title and legible picture all visible. Ask two adjacent yes-or-no questions in randomized order.

- **A.** Does Program use the scene assigned to this cue?
- **B.** Does the title in the picture match the scheduled paper?

Vary the true answers independently. A different composition can contain the correct document. A correctly named composition can contain the wrong one. Neither the image nor the answer key changes between questions. The two objective checks commute. Reading the scene and reading the title in either order gives the same answer key.

A classical baseline has a joint distribution over the two answers that is fixed before either question is asked. It predicts $p_{AB}(i,j)=p_{BA}(j,i)$ in every cell after matching frames. This assumption can fail because the first question directs attention toward the label or away from it. Such a failure motivates models of state change, including classical ones.

## A testable restriction on question order

Represent the initial judgment state for a fixed stimulus population by a positive semidefinite matrix $\rho$ of trace one. Both order arms must sample the same initial state in distribution. Let $P$ and $Q$ be fixed orthogonal projectors onto the respective yes subspaces. Each is self-adjoint and idempotent. Their subspaces need not be orthogonal to each other. Write $P_+=P$, $P_-=I-P$ and use the same convention for $Q$.

With the Lüders update after the first answer and no intervening evolution, the probability of answering $i$ to A then $j$ to B is

$$
p_{AB}(i,j)=\mathrm{tr}(Q_j P_i \rho P_i Q_j).
$$

Exchange $P$ and $Q$ for the other order. The trace includes the probability of the first answer, so these are joint probabilities. The second answer can depend on which question came first. For commuting projectors the joint probabilities agree after the answers are put back in the same question order. Noncommutation permits an order effect without requiring one in every state.

\clearpage

## What an order effect cannot establish

Let $D_{AB}$ be the probability of different answers within order AB. By cyclicity of trace its operator is

$$
P(I-Q)P+(I-P)Q(I-P)=P+Q-PQ-QP=(P-Q)^2.
$$

Swapping $P$ and $Q$ leaves this expression unchanged. Hence $D_{AB}=D_{BA}=D_*$, the quantum question order equality derived by Wang and Busemeyer [@wang2013]. Wang and colleagues studied the pattern in survey and laboratory responses [@wang2014]. Their comparison involving intervening information explains why a changed Preview between questions would compromise this test. Boyer-Kassem and colleagues reanalyzed the same data and found widespread failures of stronger reciprocity constraints for nondegenerate models [@boyer2016]. Agreement on the sum can conceal discrepancies between individual cells.

A second necessary condition follows from the same operator. Let $a=\mathrm{tr}(\rho P)$ and $b=\mathrm{tr}(\rho Q)$ be the respective first-question yes rates. The variance of the self-adjoint operator $P-Q$ cannot be negative. Therefore

$$
(a-b)^2\leq \mathrm{tr}\!\left(\rho(P-Q)^2\right)=D_*.
$$

Consider a classical respondent who says yes first with probability 0.9 for A and 0.1 for B, then reverses that answer with probability 0.1 in either order. Both disagreement rates are 0.1. The squared first-rate gap is 0.64. This respondent passes the equality and violates the variance bound. The two checks address different weaknesses of a proposed fit.

## Two accounts with identical predictions

A stronger warning comes from a case in which every cell agrees. Take $P$ to project onto $(1,0)$ and $Q$ onto $(\sqrt{3}/2,1/2)$. Choose a real symmetric $\rho$ with diagonal entries 0.8 and 0.2 and both off-diagonal entries $-0.1/\sqrt{3}$. It has trace one and positive determinant. Direct substitution gives the first two rows below.

| Generator and order | Yes, yes | Yes, no | No, yes | No, no |
| --- | ---: | ---: | ---: | ---: |
| Projection AB | 0.60 | 0.20 | 0.05 | 0.15 |
| Projection BA | 0.45 | 0.15 | 0.10 | 0.30 |
| Classical AB | 0.60 | 0.20 | 0.05 | 0.15 |
| Classical BA | 0.45 | 0.15 | 0.10 | 0.30 |

Table: Synthetic probabilities in the order asked. The first answer in BA concerns the title. The two generators agree on all eight probabilities, including disagreement of 0.25 in each order.

The classical generator says yes to A first with probability 0.8 or to B first with probability 0.6. It then flips the first answer with probability 0.25. Both generators predict a drop in A from 0.80 first to 0.55 second and a rise in B from 0.60 first to 0.65 second. A larger sample of these same two distributions could never distinguish the generators. Dynamic Bayesian accounts also make order dependence possible [@moreira2021].

\clearpage

## A tighter test using the same answers

Even a table that passes the equality and the variance check can be incompatible with the projective model. Consider a producer who almost always affirms the scene when asked first, yet divides evenly on the title when asked first. How far can the first answer pull the second? The two first-answer rates constrain this change.

![Each red dot is the probability of giving different answers in either order. The black tick marks the lower bound from the variance of the difference. The green interval uses both marginal variances. The third dot clears the black tick but falls outside the interval. All three cases are synthetic.](figures/disagreement.svg){#fig:disagreement}

Write $C=\mathrm{Re}\,\mathrm{tr}(\rho P Q)-ab$. Expanding the disagreement operator gives $D_*=a+b-2ab-2C$. Apply Cauchy–Schwarz to the centered operators $P-aI$ and $Q-bI$ with the positive semidefinite form $\mathrm{tr}(\rho X^\dagger Y)$. Their squared lengths are $a(1-a)$ and $b(1-b)$ because the projectors square to themselves. The real part of the product cannot exceed the product of the lengths in magnitude. Hence

$$
|D_*-(a+b-2ab)|\leq 2\sqrt{a(1-a)b(1-b)}.
$$

The lower endpoint exceeds or equals the variance floor. Subtracting $(a-b)^2$ leaves the square of the difference between the two marginal standard deviations. Large differences in response variability make this check especially useful.

In the third example $a=0.99$ and $b=0.50$. A classical flip probability of 0.30 produces equal disagreement in both orders. It exceeds the variance floor of 0.2401. Yet the allowed interval runs only from about 0.401 to 0.599. No choice of dimension or common initial state can reproduce those three population values with the specified projective update.

These checks use three summaries. Passing them cannot establish a fit to the individual joint cells. For actual counts, recompute the endpoints on each joint uncertainty draw. Near a zero or one response rate, simulate coverage under the constrained model before interpreting small departures. A zero count in a finite sample cannot fix the corresponding population probability at zero.

\clearpage

## A study that could change the model

Randomize the order of the first pair within each frame. Use the same frames in both arms, with equal weights across the four truth combinations. Keep the display frozen, give no feedback and withhold action controls. Use each producer’s first pair for the primary test. Analyze later trials separately for practice and carryover, counterbalancing frame positions and never repeating a frame for a producer. Record both responses, time and omissions. A missing answer has no implied polarity.

Before collecting the main sample, specify the primary stimulus class, a smallest meaningful difference in disagreement, the coding of missing pairs and the target precision. Estimate the difference $D_{AB}-D_{BA}$ within matched stimulus classes. A confidence interval wholly inside the prespecified equivalence margin supports approximate equality at that resolution. A wide interval spanning zero remains inconclusive. Resample producers within frame and order strata. On each draw recompute the difference and both margins $D_{AB}-(a-b)^2$ and $D_{BA}-(a-b)^2$. Include the distances to both covariance endpoints for each order and use simultaneous intervals across the contrasts. Preserve whole producer histories for the repeat analysis. To generalize to new works, also account for item sampling or repeat on held-out works.

Report the eight cells even if the equality holds. In a two-dimensional rank-one model the probability of a second yes after a first yes is the same squared overlap in both orders. A first no gives the complementary probability. Estimate these conditionals only when the denominator is supported. Test those restrictions separately from the general equality. Mixtures of different stimuli with different overlaps can invalidate a pooled conditional comparison.

Compare predictive log loss on producers excluded from fitting. Use a model with fixed answer rates independent of order, a classical transition rule that conditions on the preceding response, and a constrained projective model with its state and probes shared across orders. Declare the parameter sharing and regularization before fitting. An unrestricted pair of conditional tables can reproduce any two joint distributions. If models tie, retain the ambiguity. A future test could add a third prompt about whether the slide supports the spoken claim, with probe parameters set on separate calibration trials before predicting new sequences.

## From an answer to an editorial decision

The test concerns how a producer interprets evidence already in view. In a live cut, looking again can yield a different image. A late guest cue is a change in the world. Recovering a goal after an interruption is a change in memory. Answering a question about a frozen display may change the criterion applied to the next question. All three can produce different reports at different times. Only the last belongs in the order test as designed.

A practical change requires no commitment to a particular cognitive model. During handoff, say “Program is Slides. The paper is still 233.” That sentence separates a successful scene selection from an outstanding editorial task. Whether the wording improves recovery belongs in the operator study below. The probabilities in this section are calculations, and no participants have supplied responses.

\clearpage
