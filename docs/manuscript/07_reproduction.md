# Reproducing the evidence

## Run both experiments

Use a prepared FourCast 0.5.0 source tree with its runtime dependencies. The initial public revision [@fourcast] predates these experiments. The following commands start temporary loopback servers attached to the simulator. They require no OBS credentials.

~~~sh
PYTHONPATH=src python -B scripts/probe_protocol.py
PYTHONPATH=src:. python -B -m scripts.probe_recovery
python -B scripts/plot_abstracts.py --check
~~~

Compare the first output with `experiment.json` and the second with `recovery.json` in the manuscript directory. The first experiment contains eight episodes. The second contains six independent rehearsals, one per combination of fault and policy. The last command checks the opening diagrams and the chart of paper boundaries against their sources. It reads the recovery matrix from the trials and counts adjacent Slides entries in each episode.

## Follow one result through the code

| Question | Where to look |
| --- | --- |
| When is the ticket consumed? | HTTP handler in `server.py` |
| When does the bridge check Program? | Take procedure in `console.py` |
| What swaps the scenes? | Simulated transition in `rehearsal.py` |
| Which faults are injected? | `scripts/probe_protocol.py` and `scripts/probe_recovery.py` |
| Which results must agree? | `tests/test_probe.py` and `tests/test_recovery.py` |

Table: The first three modules are in the FourCast package. The tests compare fresh observations to the stored traces. The protocol test also checks the eight rows printed in this paper.

## Reconstruct the two shows

Run `python scripts/plot_shows.py` in a source copy. The schedule plot uses the same JSON examples as the desk. The solar wind plot uses the active measurements packaged with the SynthOBS example. Preserve its observation times and replay label. To check the title change in the opening example, run `fourcast --check --example daf-01` and compare the Slides entries beginning at minutes five and eight.

## Author and figure provenance

Daniel Ari Friedman, Active Inference Institute, is the corresponding author. His [ORCID record](https://orcid.org/0000-0001-6232-9096) identifies the author. Send correspondence to daniel@activeinference.institute.

The cover is a browser screenshot of FourCast rehearsing the SynthOBS Solar wind bundle. The operator has completed two items and cued Gateway. The body screenshot shows a separate ReviewStream rehearsal. Both use simulated controls and meters. Figure 1 illustrates paper 233 and explains the move to paper 196. No participant images or live audio are required.

\clearpage
