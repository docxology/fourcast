# When Preview disappears

Suppose the producer has a current Program reading and Preview is sometimes unavailable. A missing reading must be visible as missing. Retaining a previous title without its age would create a different task, since the operator would have to detect that an apparently valid observation came from another time.

## Losing half the readings

Keep the four equally likely histories. Independently erase Preview with probability $e$, replacing it with a distinct symbol. Call the resulting display $O_e$. Given a history, the likelihood assigns mass $e$ to its Program with a missing symbol and $1-e$ to its intact pair, with zero elsewhere. When Preview survives, the pair identifies the cell. When it disappears, the two cells sharing Program remain equally likely. Only the Opening pair differs on eligibility $D$. Thus

$$
H(Z\mid O_e)=e,\quad I(Z;O_e)=2-e,\quad H(D\mid O_e)=e/2.
$$

With one unit of loss for either classification error, the minimum error is $e/4$. A mistake is possible only on Opening with Preview missing, an event with probability $e/2$, where either guess fails half the time. At $e=1/2$ the remaining information about the cell is 1.5 bits and the error rate is one eighth. This is a prediction about classifying the read. Acting on it would incur other costs.

There is a second consequence for free energy. The missing symbol carries information about the channel itself. Writing $h_2$ for binary entropy, $H(O_e)=2-e+h_2(e)$ bits. At half erasure the expected surprise of the display rises from two to 2.5 bits while its information about the cell falls. The average of the minimized variational objective below is then $2.5\ln 2$ nats. A more surprising display can teach the producer less.

## Identical uptime, different evidence

Let $e_1$ and $e_0$ be the probabilities that Preview disappears in the eligible and ineligible Opening cases. If their sum is positive, Bayes’ rule gives

$$
p(D=1\mid \mathrm{Opening},\mathrm{missing})=\frac{e_1}{e_1+e_0}.
$$

The optimal error over all four histories becomes $\min(e_1,e_0)/4$. Change the two probabilities from $(1/2,1/2)$ to $(1,0)$ and leave the Holding cases unchanged. The missing fraction is identical. In the second construction every missing Opening reading identifies the eligible case. That inference depends entirely on knowing the loss mechanism.

The full pair can simulate either erasure channel in this design. An observer with the full pair and costless processing can therefore do at least as well. Ranking arbitrary channels by bits alone lacks that guarantee [@rauh2017]. Moreover, distinct models for unseen outcomes can agree on observed data [@molenberghs2008]. The two numerical examples here match only in uptime. To estimate conditional loss, retain an independent reference during a controlled rehearsal and vary failures deliberately. In production an expired read calls for verification.

\clearpage
