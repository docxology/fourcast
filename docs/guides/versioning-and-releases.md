# Versioning and releases

FourCast development uses calendar versions in year.month.day order.
The current development version is 2026.12.30. Use a final sequence number
for additional builds on the same day. Keep the preferred paper citation
and the [published edition](../manuscript/README.md#published-edition)
at the version deposited with Zenodo. A new development version creates
no tag or deposit.

The version must agree in `pyproject.toml` (or the package manifest), the package `__version__` when present, `CITATION.cff`, and the newest released `CHANGELOG.md` heading:

```bash
python scripts/check_versioning.py --root .
```

Keep an `Unreleased` section in `CHANGELOG.md`. Before a release, run the checks in [../verification.md](../verification.md), update the release note under `docs/releases/`, and tag only with maintainer authorization. Never move or delete tags or minted DOIs; DOI/Zenodo actions require explicit maintainer approval.
