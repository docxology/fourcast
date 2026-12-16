#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python_bin="${PYTHON:-python3}"
if [[ -z "${PYTHON:-}" && -x .venv/bin/python ]]; then
  python_bin=.venv/bin/python
fi
export PYTHONPATH="$PWD/src:$PWD"
"$python_bin" -B -m unittest discover -s tests -v
"$python_bin" -B -m fourcast --help >/dev/null
"$python_bin" -B -m fourcast.replay --help >/dev/null
if command -v node >/dev/null; then
  node --check src/fourcast/replay_assets/player.js
  for module in src/fourcast/static/*.js; do
    node --input-type=module --check < "$module"
  done
  node --test --test-concurrency=2 tests/*.mjs
else
  echo 'Node unavailable. Run the browser module tests with Node 20+ before publishing.' >&2
  exit 1
fi
