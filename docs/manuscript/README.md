# FourCast

*What a cut can tell us about a live stream* by Daniel Ari Friedman, Active Inference Institute. [ORCID](https://orcid.org/0000-0001-6232-9096)

This is the **2026.12.30 development draft**. It has no assigned DOI.
The [December 16 edition configuration](editions/0.7.0.yaml) belongs to the
[published paper](#published-edition), which retains version 0.7.0. It connects the original experiments to media studies, the holographic free energy principle and quantum cognitive semantics. Its new calculations use the existing rehearsal traces, published schedules and explicitly constructed examples. The operator and viewer studies remain proposals.

Read the earlier paper, [Recovering from an uncertain cut in OBS Studio](https://doi.org/10.5281/zenodo.25259003) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [citation file](../../CITATION.cff) distinguishes the software from the preferred paper citation. [Paper metadata](zenodo.json) describes edition 0.7.0. The repository-level Zenodo metadata describes the MIT software.

A producer presses Cut and receives an error. Should the producer press it again? Eight scripted rehearsals demonstrate why the reply can leave the outcome uncertain. Six more compare ways to recover. Eight further trials introduce a competing operator. A second example counts the 108 of 126 paper starts in the DAF ReviewStream plans where the preceding topic also uses Slides.

## Published edition

[Read the version 0.7.0 PDF](https://zenodo.org/records/25303666/files/FourCast.pdf) · [Cite this version](https://doi.org/10.5281/zenodo.25303666) · [All editions](https://doi.org/10.5281/zenodo.25259002)

The [version 0.7.0 source](https://github.com/docxology/fourcast/tree/751ada8082453221d0820b5e5aef50e8cf41ef75) contains the exact manuscript inputs. The [publication record](publication.json) gives the software revision and SHA-256 digest of the deposited file. Compare a download with the digest using `shasum -a 256 FourCast.pdf`. The first edition’s [publication record](editions/0.6.0.json) remains available for its original experiments. A rebuild with other tools or fonts may render differently.

## Companion rehearsal

The [FourCast in Action films](../in-action.md) and [lesson exercise](../lessons.md) complement the operator materials. Try the exercise alongside the section on same-scene handoffs. The dashboard in the films has a Media strip. The experiments use a simulated switcher. The films are separate demonstrations.

## Reading paths

| Start here | Follow through |
| --- | --- |
| New to the desk | [Scene changes](00_b_workflow.md), [local API](00_c_interfaces.md), [recovery](00_d_recovery.md) |
| Producing a show | [Shared scenes](01_operator.md), [broadcast practice](01_production.md), [running order](02_plan.md), [picture and audio](04_preflight.md), [two-pass rehearsal](05_exercise.md) |
| Comparing actual show data | [DAF ReviewStream and Solar Wind](02_shows.md), [generated charts](../../scripts/plot_shows.py) |
| Investigating a command | [The API contract](03_commands.md), [controlled test](03_experiment.md), [first traces](experiment.json), [three responses](03_recovery.md), [recovery traces](recovery.json), [a competing cue](03_switching.md), [intervention data](intervention.json) |
| Evaluating the design | [Abstract](00_abstract.md), [study plan and conclusions](06_evaluation.md), [reproduction](07_reproduction.md), [references](99_references.md), [BibTeX](references.bib) |

## A research route through the paper

1. [When does a cut become an event?](01_reception.md) distinguishes a crew’s release cue, a film edit, a reported topic change and a message arriving in chat. Compare the delayed message with [the example shows](02_shows.md).
2. [How much can the scene pair tell us?](04_boundaries.md) derives an exact decoding test and partitions the [intervention traces](intervention.json) four ways by fault and timing. Read the [diagram](figures/evidence.svg) from left to right.
3. [Free energy at the control surface](04_inference.md) compares posterior uncertainty with surprisal, explains the reference and pointer distinction and constructs a failed Markov blanket. Its finite channel calculation uses ordinary probability.
4. [Quantum cognitive semantics](04_meaning.md) gives the sequential projection rule, a classical model with the same predictions and [two bounds](figures/disagreement.svg) that rule out a projective fit to two further examples. Compare the proposed frozen display study with [the timed production task](06_evaluation.md).

5. [Returning after Q&A](01_resumption.md) grounds the [cue pin](../desk-ergonomics.md) and its [three-case evaluation](05_resumption.md) in research on reminders and obsolete intentions.
6. [Losing Preview](04_erasure.md) gives an explicit noisy channel. [Repeating a judgment](04_order.md) compares two histories of answers that agree on the first pair.
7. [Caption timing](04_receiver.md) compares [three playback scenarios](figures/participation.svg) with the same spoken question. Reading time, recall and opportunity to participate need separate observations.

The [source notes](sources.md) connect claims to particular passages, objections and transfer limits. For the exact numerical examples and the table checks, use the expanded checkout.

~~~sh
python -B scripts/observables.py
python -B -m unittest discover -s tests -p test_observables.py
~~~

The [calculation script](../../scripts/observables.py) uses only the standard library. The [tests](../../tests/test_observables.py) check the pre-retry observations across both policies before pooling, cue boundary conventions, the two printed tables, the disagreement bounds and both generative models. The PDF build includes the same calculations under the observations key in the worked examples report.

## Repeat the command experiments

From the FourCast root, use the prepared project environment. The probe starts a temporary loopback HTTP server per case with the simulation adapter. It never launches OBS. Keep regenerated output separate while investigating a change.

```sh
PYTHONPATH=src python -B scripts/probe_protocol.py
PYTHONPATH=src:. python -B -m scripts.probe_recovery
PYTHONPATH=src:. python -B -m scripts.probe_intervention
PYTHONPATH=src:. python -B -m unittest discover -s tests -p 'test_intervention.py'
PYTHONPATH=src:. python -B -m unittest discover -s tests -p 'test_recovery.py'
PYTHONPATH=src:. python -B -m unittest discover -s tests -p 'test_probe.py'
```

The tests compare new observations to all three stored arrays, check the printed protocol table and verify the second action’s reported Program against the subsequent state read. Review the handler, state guard and simulated scene swap together when interpreting differences. A successful rerun establishes behavior on scripted cases only.

## Capture the cover and regenerate the diagrams

With the project dependencies, Playwright and Chromium installed, run these commands from the root of a source checkout. Set `CHROMIUM_PATH` for a custom browser binary. The browser suite starts its own rehearsal servers and captures an unmodified 2960 by 2120 pixel viewport after two completed Solar wind cues. It uses the archived replay, including the artwork supplied by the bundle. The meters and monitor data are simulated. Visual details can vary with fonts, browser version and sample timing.

```sh
PYTHONPATH=src:. python -B scripts/check_browser.py --solar-screenshot cover-review.png --review-screenshot review.png --screenshot desk.png
python -B scripts/plot_abstracts.py --check
```

Inspect the image for Gateway in Preview, Solar wind on Program and the offline indicator before replacing `figures/cover.png`. Match the cover and reader to the DOI assigned to this version. Keep the cover screenshot free of overlays. The title page in `preamble.md` carries the license and repository link. The page footers carry only page numbers.

Run `python -B scripts/plot_abstracts.py` to regenerate the diagrams from the registry, recovery and competing-cue trials and nine episode plans, plus the three synthetic disagreement cases. Keep the first three frames on pages 2–4. Figure 1 is a schematic. Its simplified titles illustrate the planned show.

## Reproduce the schedule and telemetry figures

Run `python scripts/plot_shows.py` from the repository root. Compare the two generated SVGs to their registered descriptions and the eight example files. The wind series spans 61 one-minute observations. The [operator guide](../reviewstream.md) explains the dated catalog and the distinction between topic cues and scene changes.

## Build the paper

Use a trusted checkout containing the [pinned template revision](https://github.com/docxology/template/tree/12312ca8697d00a375b902d3e7a8867c4e3e3781). Prepare its Python environment and native toolchain following the [template instructions](https://github.com/docxology/template/blob/12312ca8697d00a375b902d3e7a8867c4e3e3781/README.md). The verified setup includes Python 3.14, Pandoc, pandoc-crossref, XeLaTeX, BibTeX, Poppler and SVG conversion support. From the pinned Template checkout, install its locked rendering extra with `uv sync --locked --no-dev --extra rendering --no-install-project`. The extra provides PDFPlumber for checking the rendered PDF’s text-glyph bounds. FourCast runtime dependencies alone do not include these tools.

```sh
python3 scripts/render_docs.py --template ../template --dest build/manual
```

Use `--python` for a template interpreter outside its default virtual environment. Choose a fresh destination for each build. Set `SOURCE_DATE_EPOCH` to control the build timestamp. By default the script uses the pinned template commit timestamp.

The builder archives the pinned engine into a temporary directory. It copies the manuscript, registry, experiments and supporting inputs into the native project structure, maps the existing [rehearsal image](../fourcast.png) to the registered figures directory and derives timing and crop calculations from the [example agenda](../../src/fourcast/static/examples/review.json) and source geometry. It runs Markdown validation, native Stage 03 rendering and Stage 04 validation. Builds leave the template checkout and OBS untouched.

| Output | Distribution |
| --- | --- |
| `FourCast.pdf` | Cover, three graphical abstracts, contents, body and references. |
| `FourCast.html` | Single-file edition with embedded illustrations, expandable descriptions and linked contents. Equations use native MathML. No scripts or network required. |
| `web/index.html` | Template edition with the author and DOI block added after native validation. Distribute the complete `web/` and sibling `figures/` directories together. The native head includes a hosted math loader. |
| `reports/` | Validation, composition, provenance, experiment data, worked examples and source hashes. Retain these as local build records. |

## Maintain the edition

- Reserve a new version DOI before rendering another release. Retain the shared concept DOI across versions. Use the author and front matter declarations in [config.yaml](config.yaml). Each graphical abstract has a single top-level heading and a labeled figure. Its full caption must fit the same physical page.
- Keep the editable SVGs, alt text and long descriptions together in [the figure registry](figures/figure_registry.json). All three screenshots come from rehearsal. Exclude live sources, session URLs and private labels.
- Update the data, explanatory text and tests together. The timeline is drawn to scale. The revised schedule illustrates a manual deferral. The crop uses exclusive right and bottom coordinates.
- Inspect the rendered front pages, contents, tables, figures, captions and bibliography. Open the standalone HTML without a network, try a narrow viewport and follow the contents and reference links. The native validation report does not cover the derived reader.
