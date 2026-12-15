# Reproducing the evidence

## Software and data

FourCast 0.5.0 includes the experiment and study materials. The first public distribution [@fourcast] predates these tests. From a prepared checkout, start the simulated cases with the following command.

```sh
PYTHONPATH=src python -B scripts/probe_protocol.py
```

Compare the eight traces against `docs/manuscript/experiment.json`. Check ordered replies, trigger counts and the final scene pair independently. The simulator labels its scenes with readable identifiers. In OBS compare UUIDs within the original collection and inspect the corresponding pictures.

## Reconstruct the two show comparisons

Run `python scripts/plot_shows.py` in a source copy and compare the generated diagrams with the registered SVGs. The schedule plot reads the same JSON examples as the desk. The wind plot uses the active observations in `solar/measurements.json` inside the FourCast package. The script checks the sampling interval before joining points. Retain the original dates and replay label if the graphic is reused.

Run `fourcast --check --example daf-01` to inspect planned offsets. Compare the two adjacent Slides entries starting at minutes five and eight. The public citation keys can be checked independently of a production machine. The local bindings refer to one installation and stay outside this experiment.

## Trace the result to its source

| Evidence | Source in the accompanying tree |
| --- | --- |
| Request order and ticket removal | `server.py` in the FourCast package |
| Context checks and transition sequence | `console.py` in the same package |
| Scene swap in the simulated show | `rehearsal.py` in the same package |
| Injected faults and independent counts | `scripts/probe_protocol.py` |
| Comparison with the published table | `tests/test_probe.py` |

Table: Traceability of the command experiment. The first three modules live under `src/fourcast`. The final two paths are relative to the repository root.

**Authorship and illustration**

Daniel Ari Friedman, Active Inference Institute, is the corresponding author. His [ORCID record](https://orcid.org/0000-0001-6232-9096) identifies the author. Send correspondence to daniel@activeinference.institute. An AI image generator produced the cover illustration of the tetrahedron and signal traces. The dashboard image uses simulated material. No guest images, session keys or live meter traces are needed to reproduce the experiment.

\clearpage
