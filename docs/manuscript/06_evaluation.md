# A study design for interrupted producers

An operator can correctly identify Slides, perform exactly one transition and still show the wrong paper. The experiments measure scene changes. The frozen-frame test isolates question order. Here the producer can act, so a new reading may reflect a changed picture as well as a changed judgment. To investigate the decision a person makes after an interruption, we propose a study in which the unit of observation is a scheduled change of topic. The study has yet to be conducted.

## Two competing predictions

Brief interruptions can selectively impair a person’s ability to maintain a sequence. In a laboratory task, Altmann and colleagues found that interruptions averaging 2.8 seconds doubled the rate of sequence errors on resumption. Interruptions averaging 4.4 seconds tripled it. Errors unrelated to sequence showed a different pattern [@altmann2014]. Those ratios describe that task. They supply neither an expected effect size nor a timing threshold for a webcast.

If the selected title helps a producer retrieve the suspended goal, keeping the title beside Preview should reduce skipped topics after an interruption. If the same highlight encourages the producer to trust the selection without reading the picture, it could increase wrong titles when a slide changes within the expected scene. Pooling the two kinds of error would obscure this distinction.

## Comparing two desks with the same operators

Each participant would use both FourCast and OBS Studio Mode with a separate running order. Match training and script difficulty, counterbalance interface order and use different fictional titles on the two runs. Keep the outputs idle. Collect a local research record of the Program monitor with participant consent. Crop the clips to conceal the interface from coders. This comparison estimates the combined effect of the desk. Isolating the persistent title would require a separate comparison within FourCast, changing only its visibility.

Assign matched boundaries to uninterrupted trials, interruptions after selection and interruptions after cueing. Within each timing condition, leave the queued material intact, substitute another scene or replace only the title within the correct scene. Include consecutive papers that require a page advance without a scene change. Prespecify comparisons of omissions by interruption timing and wrong titles by substitution type. On intact trials, count unnecessary cues and measure any delay.

## Distinguishing errors, omissions and editorial holds

List eligible paper boundaries before each run. Exclude scripted breaks and expressly authorized holds in advance. Start the observation window at the scripted handoff or, for an interrupted handoff, when the interruption ends. In a pilot, test a ten-second window and require a title to be continuously legible for half a second. Freeze both thresholds before the main study. A title still visible from the preceding topic counts as an omission if the producer never moves on.

Two reviewers would independently identify the first stable new title. Code a correct first title, a wrong first title or an omission at the deadline. After blinded scoring, flag holds that the operator declared in the session log. This distinguishes a deliberate pause from a missed cue. Adjudicate disagreements against the original clip and report their frequency before adjudication. Treat missing or unreadable recordings as unknown outcomes.

## Estimating differences and recovery time

For each operator and interface, divide wrong first titles by all scorable eligible boundaries, including omissions. Report omission rates alongside the primary outcome. Report missing counts. Include only operators with at least one scorable trial on each interface in paired estimation, and report exclusions. For sensitivity bounds, include all eligible observations and assign unknowns as wrong in FourCast and correct in OBS, then reverse the assignments. A desk that encourages inaction could lower the wrong-title rate while increasing omissions.

Estimate the mean of the operator differences, subtracting the OBS rate from the FourCast rate. Resample whole operators with their paired runs for an uncertainty interval. Preserve the within-operator correlation if fitting a secondary model. With sufficient independent operators, generalized estimating equations could estimate the association between interface and error while accounting for interruption, their interaction and order [@liang1986]. Use a pilot to assess variation between operators before setting the main study size.

Measure time to the first correct stable title from the same origin. Right-censor unresolved trials at the deadline and report their number. After title coding, join the masked ratings to synchronized scene and action logs to distinguish wrong scenes, wrong titles in the right scene and repeated cuts. Research on hierarchical teams under time pressure demonstrates that strategy can change with demand [@adelman2003]. Code a redundant check separately from a repeated transition. Only the latter changes the picture.

## Which results could transfer to a live show?

Both fault injections occur inside the bridge. A lost network reply, a stalled video source and a disconnected OBS process could produce different evidence at the desk. Repeating these deterministic trials confirms their reproducibility. It supplies no additional independent observations about the prevalence of faults. A field study would need to distinguish the point at which each observation was made.

| Observation | What it can establish | What still needs checking |
| --- | --- | --- |
| HTTP status | How the bridge classified a request | Which writes took effect |
| Fresh scene pair | Which scenes OBS reports now | What happened between reads |
| Native Program picture | Which title appears locally | What a receiver displayed |
| Independent receiver | What arrived there at that time | Whether other viewers saw the same thing |

Table: Each observation has a scope. A brief loss at one receiver may coexist with an intact local picture and a different experience at another receiver.

Experiment 3 imposes a known order on an outside cue and a bridge read. In a real installation the producer would have to reconstruct that order. Pair a recording of a dedicated test monitor with time-stamped bridge and controller logs. First identify intervals where clocks disagree or observations are absent. Within such an interval, an apparent sequence in the combined log may be an artifact of clock alignment.

## Returning to the paper at minute eight

In the six recovery trials, a refusal could leave the intended scene current and a successful command could put the wrong scene back. The producer’s first question after an ambiguous response should be whether the intended picture is already on Program. The next question is what a new transition would put there.

The three proposed studies address different links in a chain. A producer could benefit from the persistent title in a timed rehearsal even if the order of two frozen-frame questions had no effect. A viewer could miss a carefully timed change or understand the argument while disagreeing with it. Keep the producer’s choice, the delivered sequence and the viewer’s account as separately scored records. Link them by the work and time interval only when the evidence supports that link.

For the host introducing *Fourfold Vision*, a correct scene name answers neither question in full. Read the paper title in the frame. If Opening is queued, another Cut would remove the slides. The appropriate change is in the document, with a holding card first if the audience must be shielded from navigation. A claim about what viewers received still requires a check at a receiver.

\clearpage
