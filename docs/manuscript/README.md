# FourCast

*Rehearsal and command verification in OBS Studio* by Daniel Ari Friedman, Active Inference Institute. [ORCID](https://orcid.org/0000-0001-6232-9096)

The manuscript asks how an operator can tell whether a cut happened after the control desk reports an error. It combines a reproducible experiment with a ReviewStream 2026 rehearsal and a proposed comparison of operator interfaces.

## Reading paths

| Start here | Follow through |
| --- | --- |
| New to the desk | [Scene changes](00_b_workflow.md), [local API](00_c_interfaces.md), [recovery](00_d_recovery.md) |
| Producing a show | [Which picture comes next?](01_operator.md), [running order](02_plan.md), [picture and audio](04_preflight.md), [two-pass rehearsal](05_exercise.md) |
| Comparing actual show data | [DAF ReviewStream and Solar Wind](02_shows.md), [generated charts](../../scripts/plot_shows.py) |
| Investigating a command | [The API contract](03_commands.md), [controlled test](03_experiment.md), [raw observations](experiment.json) |
| Evaluating the design | [Abstract](00_abstract.md), [study plan and conclusions](06_evaluation.md), [reproduction](07_reproduction.md), [references](99_references.md), [BibTeX](references.bib) |

## Repeat the command experiment

From the FourCast root, use the prepared project environment. The probe starts a temporary loopback HTTP server per case with the simulation adapter. It never launches OBS. Keep regenerated output separate while investigating a change.

```sh
PYTHONPATH=src python -B scripts/probe_protocol.py
PYTHONPATH=src:. python -B -m unittest discover -s tests -p 'test_probe.py'
```

The test compares the observed data to the stored array and the manuscript table. Review the handler, state guard and simulated scene swap together when interpreting differences. A successful rerun establishes behavior on scripted cases only.

## Reproduce the schedule and telemetry figures

Run `python scripts/plot_shows.py` from the repository root. Compare the two generated SVGs to their registered descriptions and the eight example files. The wind series spans 61 one-minute observations. The [operator guide](../reviewstream.md) explains the dated catalog and the distinction between topic cues and scene changes.

## Build the paper

Use a trusted checkout containing the [pinned template revision](https://github.com/docxology/template/tree/12312ca8697d00a375b902d3e7a8867c4e3e3781). Prepare its Python environment and native toolchain following the [template instructions](https://github.com/docxology/template/blob/12312ca8697d00a375b902d3e7a8867c4e3e3781/README.md). The verified setup includes Python 3.14, Pandoc, pandoc-crossref, XeLaTeX, BibTeX, Poppler and SVG conversion support. FourCast runtime dependencies alone do not include these tools.

```sh
python3 scripts/render_docs.py --template ../template --dest build/manual
```

Use `--python` for a template interpreter outside its default virtual environment. Choose a fresh destination for each build. Set `SOURCE_DATE_EPOCH` to control the build timestamp. By default the script uses the pinned template commit timestamp.

The builder archives the pinned engine into a temporary directory. It copies the manuscript, registry, experiment and supporting inputs into the native project structure, maps the existing [rehearsal image](../fourcast.png) to the registered figures directory and derives timing and crop calculations from the [example agenda](../../src/fourcast/static/examples/review.json) and source geometry. It runs Markdown validation, native Stage 03 rendering and Stage 04 validation. Builds leave the template checkout and OBS untouched.

| Output | Distribution |
| --- | --- |
| `FourCast.pdf` | Cover, three graphical abstracts, contents, body and references. |
| `FourCast.html` | Single-file edition with embedded illustrations, expandable descriptions and linked contents. No scripts or network required. |
| `web/index.html` | Native template edition. Distribute the complete `web/` and sibling `figures/` directories together. The native head includes a hosted math loader. |
| `reports/` | Validation, composition, provenance, experiment data, worked examples and source hashes. Retain these as local build records. |

## Maintain the edition

- Use the author and front matter declarations in [config.yaml](config.yaml). Each graphical abstract has a single top-level heading and a labeled figure. Its full caption must fit the same physical page.
- Keep the editable SVGs, alt text and long descriptions together in [the figure registry](figures/figure_registry.json). The cover is generated artwork. The body screenshot uses the fictional rehearsal. Exclude live sources, session URLs and private labels.
- Update the data, explanatory text and tests together. The timeline is drawn to scale. The revised schedule illustrates a manual deferral. The crop uses exclusive right and bottom coordinates.
- Inspect the rendered front pages, contents, tables, figures, captions and bibliography. Open the standalone HTML without a network, try a narrow viewport and follow the contents and reference links. The native validation report does not cover the derived reader.
