# Reproducing the experiments and figures

## Software, fixtures and commands

Use the source checkout for this expanded draft and its locked dependencies. The initial public revision [@fourcast] predates the experiments. The archived paper predates the observation model. Only the first three commands start temporary loopback servers attached to the simulator. None require OBS credentials.

~~~sh
PYTHONPATH=src python -B scripts/probe_protocol.py
PYTHONPATH=src:. python -B -m scripts.probe_recovery
PYTHONPATH=src:. python -B -m scripts.probe_intervention
python -B scripts/plot_abstracts.py --check
python -B scripts/observables.py
~~~

Compare the outputs to `experiment.json`, `recovery.json` and `intervention.json` in the manuscript directory, in that order. Their eight, six and eight records correspond to the three experiments. The fourth command checks the diagrams against the trials and public episode plans. The last prints the observation groups, bits, nats, schedule counts, hypothetical chat interval, noisy channels, receiver windows, constructed audio levels and synthetic judgments. The reported values retain their study citations. The reading order within each judgment row is yes–yes, yes–no, no–yes and no–no. Recompute from the four combinations before rounding.

## Follow one result through the code

| Question | Where to look |
| --- | --- |
| When is the ticket consumed? | HTTP handler in `server.py` |
| When does the bridge check Program? | Take procedure in `console.py` |
| What swaps the scenes? | Simulated transition in `rehearsal.py` |
| Which faults are injected? | `scripts/probe_protocol.py` and `scripts/probe_recovery.py` |
| Which results must agree? | `tests/test_probe.py` and `tests/test_recovery.py` |

Table: The first three modules are in the FourCast package. For the competing cue, use the intervention probe and its corresponding test. The tests compare fresh observations with the saved traces.

## Reconstruct the two shows

Run `python scripts/plot_shows.py` in a source copy. The schedule plot uses the same JSON examples as the desk. The solar wind plot uses the active measurements packaged with the SynthOBS example. Preserve its observation times and replay label. To check the title change in the opening example, run `fourcast --check --example daf-01 --at 00:08:00` and compare the Slides entries beginning at minutes five and eight.

## Open materials and attribution

The [FourCast repository](https://github.com/docxology/fourcast) contains the MIT-licensed software, the data for each comparison and the rendering instructions. This expanded draft extends the December 15 paper with the media analysis, formal models and study proposals. The [earlier Zenodo edition](https://doi.org/10.5281/zenodo.25259003) of this paper is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Daniel Ari Friedman, Active Inference Institute, is the corresponding author. His [ORCID record](https://orcid.org/0000-0001-6232-9096) identifies the author. Send correspondence to daniel@activeinference.institute.

The cover is a browser screenshot of FourCast rehearsing the SynthOBS Solar wind bundle. The operator has completed two items, pinned cue three and cued Gateway. The body screenshot shows a separate ReviewStream rehearsal. Both use simulated controls and meters. Figure 1 illustrates paper 233 and explains the move to paper 196. No participant images or live audio are required.

\clearpage
