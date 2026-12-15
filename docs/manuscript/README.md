# FourCast field guide

Read the chapters directly or build the combined manual. The manuscript uses the native project layout of [docxology/template](https://github.com/docxology/template/tree/12312ca8697d00a375b902d3e7a8867c4e3e3781).

1. [Abstract](00_abstract.md)
2. [One desk, three independent decisions](01_operator.md)
3. [Turn a plan into a runnable show](02_plan.md)
4. [Follow one command from request to readback](03_commands.md)
5. [Inspect the picture and the sound](04_preflight.md)
6. [Run a repeatable rehearsal](05_exercise.md)
7. [References](99_references.md) and [BibTeX records](references.bib)

## Build

Use a trusted local template checkout containing the pinned revision. Prepare its Python environment and the native publishing tools per the [template instructions](https://github.com/docxology/template/blob/12312ca8697d00a375b902d3e7a8867c4e3e3781/README.md). The verified toolchain includes Python 3.14, Pandoc, pandoc-crossref, XeLaTeX, BibTeX and Poppler. FourCast runtime dependencies alone do not include those tools.

From the FourCast root, run the following with the path to that checkout.

```sh
python3 scripts/render_docs.py --template ../template --dest build/manual
```

Use `--python` to point at a prepared template interpreter outside its default virtual environment. Choose a fresh destination for a repeat build. The script preserves previous output. Set `SOURCE_DATE_EPOCH` for a release-specific build time. The default timestamp comes from the pinned template commit and carries no publication-date claim.

## What is verified

The builder uses a temporary archive of the pinned rendering engine. It stages only the numbered chapters, configuration, preamble, bibliography, cover and project metadata in a disposable project. It derives the example timing evidence from [the bundled review agenda](../../src/fourcast/static/examples/review.json) and calculates crop coordinates for a symmetric inset of one twelfth on each edge. The evidence registry checks supported numerical claims against those artifacts.

The build runs Markdown validation, native Stage 03 rendering and native Stage 04 validation. It requires a passing validation summary, a combined PDF, web entry point, composition report and rendered provenance. There is no change to the template checkout or OBS.

| Result | Use |
| --- | --- |
| `FourCast.pdf` | Combined PDF with cover, contents, numbered sections and references. |
| `web/index.html` | Native combined HTML. Keep its assets and chapter files together. The template includes a hosted math loader. |
| `FourCast.html` | Standalone reading copy built from the validated HTML with embedded dashboard image, linked contents and local system fonts. The guide needs no scripts or network connection. |
| `reports/` | Native validation, composition, provenance, example calculations and input hashes. Keep build records local. |

Inspect the cover at full size, read the crop table and follow the run sheet before sharing a build. The standalone HTML is an additional edition derived after template validation. Check it in a browser separately.

## Change a chapter

Keep one top-level heading in each numbered file. Cite entries from [references.bib](references.bib) by key. Keep the bibliography block at the end of the last chapter. Change the worked-example generator and tests alongside any new example measurements. Never copy an unsupported number into the evidence file to silence a failed check. Refresh the public cover only from the in-memory example with fictional labels.
