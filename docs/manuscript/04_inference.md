# Free energy at the control surface

The constant 503 is perfectly predictable and tells us nothing about the fault. How well does a belief fit a signal? What would a new signal teach us? When could these signals define a system boundary?

## A generative model small enough to enumerate

Give each design cell prior mass $1/4$. For readout $h$, set $p_h(o\mid z)$ to one if $h(z)=o$ and zero otherwise. For an observation $o$ of positive probability and a belief $q$ over compatible cells, the variational free energy in nats is

$$
F_h(q,o)=\sum_z q(z)\ln\frac{q(z)}{p_h(z,o)}.
$$

Substituting $p_h(z,o)=p_h(z\mid o)p_h(o)$ gives

$$
F_h(q,o)=D_{\mathrm{KL}}\!\left(q\,\|\,p_h(z\mid o)\right)-\ln p_h(o).
$$

The divergence is nonnegative and vanishes at the posterior [@friston2010]. Zero weights contribute zero. Positive mass on an impossible cell incurs infinite cost. A noisy display needs its own likelihood.

Given Opening, the posterior splits equally between the dispatch cases. The minimum is $\ln 2$. Certainty of the early cue costs another $\ln 2$ in divergence. Revising that belief improves the fit. Looking at Preview changes the evidence.

| Observation channel | $I(Z;O)$ in bits | $H(D\mid O)$ in bits | Mean minimum $F_h$ in nats |
| --- | ---: | ---: | ---: |
| First status | 0 | 0.811 | 0 |
| Program | 1 | 0.500 | 0.693 |
| Scene pair | 2 | 0 | 1.386 |

Table: Each channel defines its own observation alphabet. The status is certain, each Program value has probability one half and each pair one quarter. More surprising individual outcomes coexist with better discrimination. No values were fitted to operator behavior.

## Choosing a check before seeing its result

For a proposed observation $O$ and existing evidence $b$, the expected gain about a target $Z$ averages $D_{\mathrm{KL}}(p(z\mid o,b)\,\|\,p(z\mid b))$ over possible outcomes $o$. With a base-two logarithm this gives the remaining entropy before the check minus its expected value afterward. In active inference this kind of epistemic value contributes to policy evaluation alongside preferences for outcomes [@friston2015]. Minimizing the last column across different sensors would select the constant status. It would confuse fitting a belief to a given signal with choosing a useful signal.

For an editorial decision, specify the loss. Suppose an unnecessary cut costs $c_w$, a missed eligible handoff costs $c_m$ and correct choices cost zero. If the state stays fixed and the probability of eligibility is $r$, taking the cut minimizes this two-action loss when $(1-r)c_w<r c_m$. A perfect check before acting is worth at most the smaller of these two expected losses. If both costs are one and Program says Opening, that ceiling is one half. If Holding is current, the ceiling is zero.

This calculation freezes the state. A real cut still needs authorization and a current guard. Another operator may intervene during a read. A dynamic model needs transition probabilities, delays and costs for waiting, re-cueing and refusal that four scripted cases cannot supply.

\clearpage

## What the holographic free energy principle adds

Fields, Glazebrook and Marcianò formulate a generalized holographic principle for separable systems [@fieldsghp2022]. They ask what two finite systems can learn about one another through their interaction. In their construction, the classical information accessible across a partition is limited by the distinguishable interactions at that boundary. Their “screen” is a way of representing that exchange. Counting the pixels of a physical monitor would answer a different question.

Fields, Friston, Glazebrook and Levin apply this construction to the free energy principle [@fieldsfep2022]. In section 2.3 they consider a bipartite quantum system with sufficiently weak interaction for an approximately separable description over the interval of interest. Their Figure 1 represents a preparation by one system and a measurement by the other on an auxiliary array of qubits. The two directions of exchange play active and sensory roles. A quantum reference frame gives physical meaning to a reading by specifying how a measurement is made. In their language a reference sector supports reidentification while a pointer sector supplies changing readings. The distinction matters when a source stays put and its contents change.

A productive question for FourCast follows. **What must remain identifiable while the reading changes?** To compare two frames the producer needs continuity of the source, the capture region and the relevant clock. A fixed scene name is compatible with a new document in a window. A fixed number on a Solar Wind card is compatible with a stopped feed or a second sample of the same speed. Retain the source identifier and observation time alongside the value. Then test the identification by replacing the window or freezing the timestamp during rehearsal.

The finite decoder criterion above follows from ordinary functions. The entropy bound follows from a classical distribution. Neither calculation estimates a physical interaction Hamiltonian, establishes separability or identifies the dashboard with a quantum reference frame. The holographic account motivates the choice of measurements. It does not furnish a microscopic model of OBS.

Write a desk reading as $(R_t,V_t)$, with $R_t$ the source and capture configuration and $V_t$ the timestamped value. If $R_t$ changes, the difference between successive values can mix a source substitution with a change in the measured process. Even equality of $R_t$ only supports continuity at the chosen resolution. A guest can change pages behind the same capture.

## A proposed Markov blanket can fail

To claim that fields $B$ statistically screen an internal memory $M$ from an external variable $X$, specify a joint law and test

$$
p(m,x\mid b)=p(m\mid b)p(x\mid b)
$$

for every supported $b$. A diagram with arrows passing through one box cannot establish that equality. Aguilera and colleagues give examples in which sparse dynamical coupling fails to imply the desired independence [@aguilera2022]. Heins and Da Costa derive additional conditions for Gaussian steady states [@heins2022]. Those results concern dynamical systems with specified distributions. They warrant care when transferring the language of blankets to a workstation.

For a counterexample, keep $B$ fixed at the same scene pair. Let a fair bit $X$ select the paper on the slide. Let a producer who can read the native monitor remember the title perfectly, so $M=X$. Then $p(M=1,X=1\mid B)=1/2$, while the product of the two marginals is $1/4$. The omitted video path carries one bit. Adding the title would screen this particular dependence trivially. A private talkback channel or memory of a prior cue could defeat the enlarged boundary for another variable.

This example rules out a universal claim for the two labels. To investigate a particular installation, specify the sampling interval and channels, vary the title independently of the labels and compare predictions of the operator’s report with and without the omitted channel. Predictive improvement is evidence against the proposed screening under that design. Failure to detect improvement leaves other paths and limited power open.

\clearpage
