# Verification — fourcast

A local-first streaming workspace for OBS Studio: plan a show, rehearse it in a browser, cue the next scene, and keep a chapter log, with an offline replay and lesson library.

Run these commands from a clean checkout. They validate repository tests, metadata, manuscript sources, and API documentation without network access unless a command explicitly says otherwise.

## Setup

```bash
uv sync --locked
```

## Primary gate

```bash
./scripts/gate.sh
```

## Additional repository gates

| Surface | Command |
| --- | --- |
| Python unit tests only | `PYTHONPATH="$PWD/src:$PWD" python -B -m unittest discover -s tests -v` |
| Node module tests only | `node --test --test-concurrency=2 tests/*.mjs` |
| Browser checks (optional) | `uv run python scripts/check_browser.py --help` |

## Public-repository standard checks

Run `./run.sh` from the repository root with Bash, `dirname` and Python 3.11 or newer
available as `python3`. The manuscript checks need PyYAML installed for that
interpreter. The default `uv sync --locked` does not install PyYAML. To run the
checks in a separate environment, use `uv run --no-project --with PyYAML ./run.sh`
(uv may download PyYAML on the first run).

The wrapper runs these four checks in order and stops at the first failure.
It does not require a `python` alias.

```bash
python3 scripts/check_versioning.py --root .
python3 scripts/check_manuscript.py --root . --render
python3 scripts/check_manuscript.py --root . --check-render
python3 scripts/build_api_docs.py --root . --check
```

## What each check proves

- `scripts/check_versioning.py` verifies that the version matches across the package metadata, `CITATION.cff`, and the newest released `CHANGELOG.md` heading.
- `scripts/check_manuscript.py` validates `docs/manuscript/config.yaml`, confirms every listed section exists and is non-empty, rejects unresolved `{{token}}`/`<<TOKEN>>` placeholders, and writes or verifies a deterministic SHA-256 render manifest under `output/manuscript/`.
- `scripts/build_api_docs.py --check` (where present) verifies that `docs/api/index.md` matches the generated AST-based source index.
- The repository test gates above cover the domain code and fixtures described in the linked guides.

Record exact command output when changing results, figures, or manuscript claims. Passing these checks establishes the documented structural and test properties; it is not a claim of scientific review.
