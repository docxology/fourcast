# Can an operator recover the right paper?

An operator can correctly identify Slides, perform exactly one transition and still show the wrong paper. The experiments measure scene changes. To investigate the decision a person makes after an interruption, we propose a study in which the unit of observation is a scheduled change of topic. The study has yet to be conducted.

## Two competing predictions

Brief interruptions can selectively impair a person’s ability to maintain a sequence. In a laboratory task, Altmann and colleagues found that interruptions averaging 2.8 seconds doubled the rate of sequence errors on resumption. Interruptions averaging 4.4 seconds tripled it. Errors unrelated to sequence showed a different pattern [@altmann2014]. Those ratios describe that task. They supply neither an expected effect size nor a timing threshold for a webcast.

If the selected title helps a producer retrieve the suspended goal, keeping the title beside Preview should reduce skipped topics after an interruption. If the same highlight encourages the producer to trust the selection without reading the picture, it could increase wrong titles when a slide changes within the expected scene. Pooling the two kinds of error would obscure this distinction.

## A comparison within operators

Each participant would use both FourCast and OBS Studio Mode with a separate running order. Match training and script difficulty, counterbalance interface order and use different fictional titles on the two runs. Keep the outputs idle. Collect a local research record of the Program monitor with participant consent. Crop the clips to exclude controls that reveal the interface to coders.

Assign matched boundaries to uninterrupted trials, interruptions after selection and interruptions after cueing. Within each timing condition, leave the queued material intact, substitute another scene or replace only the title within the correct scene. Include consecutive papers that require a page advance without a scene change. Prespecify comparisons of omissions by interruption timing and wrong titles by substitution type. On intact trials, count unnecessary cues and measure any delay.

## Deciding which events count

List eligible paper boundaries before each run. Exclude scripted breaks and expressly authorized holds in advance. Start the observation window at the scripted handoff or, for an interrupted handoff, when the interruption ends. In a pilot, test a ten-second window and require a title to be continuously legible for half a second. Freeze both thresholds before the main study. A title still visible from the preceding topic counts as an omission if the producer never moves on.

Two reviewers would independently identify the first stable new title. Code a correct first title, a wrong first title or an omission at the deadline. Record actual holds as a separate flag so a prudent pause remains distinguishable from losing one’s place. Adjudicate disagreements against the original clip and report their frequency before adjudication. Treat missing or unreadable recordings as unknown outcomes.

## Estimating differences and recovery time

For each operator and interface, divide wrong first titles by all scorable eligible boundaries, including omissions. Report omission rates alongside the primary outcome. Report missing counts. Include only operators with at least one scorable trial on each interface in paired estimation, and report exclusions. For sensitivity bounds, include all scheduled observations and assign unknowns as wrong in FourCast and correct in OBS, then reverse the assignments. A desk that encourages inaction could lower the wrong-title rate while increasing omissions.

Estimate the mean of the operator differences, subtracting the OBS rate from the FourCast rate. Resample whole operators with their paired runs for an uncertainty interval. Preserve the within-operator correlation if fitting a secondary model. With sufficient independent operators, generalized estimating equations could estimate the association between interface and error while accounting for interruption, their interaction and order [@liang1986]. Use a pilot to assess variation between operators before setting the main study size.

Measure time to the first correct stable title from the same origin. Right-censor unresolved trials at the deadline and report their number. After title coding, join the masked ratings to synchronized scene and action logs to distinguish wrong scenes, wrong titles in the right scene and repeated cuts. Research on hierarchical teams under time pressure demonstrates that strategy can change with demand [@adelman2003]. Here a fast cut to a wrong title and a deliberate pause have different consequences, even if both delay the right picture.

## Limits of transfer to a live show

Both fault injections occur inside the bridge. A lost network reply, a stalled video source and a disconnected OBS process could produce different evidence at the desk. Repeating these deterministic trials confirms their reproducibility. It supplies no additional independent observations about the prevalence of faults. A field study would need to distinguish the point at which each observation was made.

| Observation | What it can establish | What still needs checking |
| --- | --- | --- |
| HTTP status | How the bridge classified a request | Which writes took effect |
| Fresh scene pair | Which scenes OBS reports now | What happened between reads |
| Native Program picture | Which title appears locally | What a receiver displayed |
| Independent receiver | What arrived there at that time | Whether other viewers saw the same thing |

Table: Each observation has a scope. A brief loss at one receiver may coexist with an intact local picture and a different experience at another receiver.

A useful next engineering test would pair a time-stamped recording of a dedicated test monitor with the bridge log and a second controller’s event log. Introduce a known intervening cue and compare what each record can reconstruct. Report discrepancies in order and missing intervals before estimating delay. This would test the limits of the one-controller assumption used here.

## What the producer can conclude

In the six recovery trials, a refusal could leave the intended scene current and a successful command could put the wrong scene back. The producer’s first question after an ambiguous response should be whether the intended picture is already on Program. The next question is what a new transition would put there.

For the host introducing *Fourfold Vision*, a correct scene name answers neither question in full. Read the paper title in the frame. If Opening is queued, another Cut would remove the slides. The appropriate change is in the document, with a holding card first if the audience must be shielded from navigation. A claim about what viewers received still requires a check at a receiver.

\clearpage
