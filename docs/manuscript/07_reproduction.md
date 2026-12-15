# Reproducing the evidence

## Software and data

The first public distribution provides a baseline for FourCast [@fourcast]. The implementation examined here is the development snapshot identified by the short Git revision `5b51e3a`. The experiment and manuscript travel together in the accompanying source tree. Use that tree to reproduce the observations. The initial public revision predates parts of this procedure.

From the repository root, prepare the project’s Python environment and run the following command. It starts a temporary loopback server for each case, uses the rehearsal adapter and prints a JSON array.

```sh
PYTHONPATH=src python -B scripts/probe_protocol.py
```

Compare the output with `docs/manuscript/experiment.json`. Each entry records the intervention, ordered HTTP responses, completed trigger count and final scene identities. The test suite regenerates the array and compares all fields. To investigate a discrepancy, retain the observed file separately and identify the first case where either the count or the readback changed.

The schedule comes from the bundled review plan. Its revised bar is a worked alternative. The crop is a geometric construction in native source coordinates. The manuscript builder records these calculations alongside the experiment, the template revision and the hashes of its source inputs. The figures folder contains editable diagrams and extended text descriptions.

## Trace the result to its source

Three checks can be repeated independently. First, compare the status for each action in the probe with the row in the results table. Second, follow the transition count through the simulator. Third, compare the final pair of scene identities with the expected order after the intervention. A matching status alone leaves the question of completion unresolved.

| Evidence | Source in the accompanying tree |
| --- | --- |
| Request order and ticket removal | `server.py` in the FourCast package |
| Context checks and transition sequence | `console.py` in the same package |
| Scene swap in the simulated show | `rehearsal.py` in the same package |
| Injected faults and independent counts | `scripts/probe_protocol.py` |
| Comparison with the published table | `tests/test_probe.py` |

Table: Traceability of the command experiment. The first three modules live under `src/fourcast`. The final two paths are relative to the repository root.

In the simulator the scene identifiers match their labels. OBS supplies opaque identifiers. Compare them within the original collection and keep a separate record of the intended title.

**Authorship and illustration**

Daniel Ari Friedman, Active Inference Institute, is the corresponding author. His [ORCID record](https://orcid.org/0000-0001-6232-9096) identifies the author. Send correspondence to daniel@activeinference.institute. An AI image generator produced the cover illustration of the tetrahedron and signal traces. The dashboard image uses simulated material. No guest images, session keys or live meter traces are needed to reproduce the experiment.

\clearpage
