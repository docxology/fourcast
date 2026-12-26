# Testing

The test suite is part of the tracked source and should run offline with real files or deterministic fixtures.

```bash
uv sync --locked
./scripts/gate.sh
```

## Related gates

```bash
PYTHONPATH="$PWD/src:$PWD" python -B -m unittest discover -s tests -v
node --test --test-concurrency=2 tests/*.mjs
uv run python scripts/check_browser.py --help
```

See [../verification.md](../verification.md) for expected scope and
[../manuscript/README.md](../manuscript/README.md) for manuscript checks.
