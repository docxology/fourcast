# Contributing to FourCast

Start with the [architecture](docs/architecture.md) and try the default rehearsal. Small changes that can be demonstrated with the bundled examples are easiest to review. Use synthetic data in tests, screenshots and issue reports.

## Local checks

Use Python 3.11 or newer, uv, Bash and Node 20 or newer. From the source checkout, run the following commands.

```sh
uv sync --locked
bash scripts/gate.sh
uv build
```

The publication gate is local. It requires the Python suite, CLI help, JavaScript syntax checks and Node tests to pass. A message that Node is unavailable means the gate is incomplete. The tests use temporary loopback listeners and the in-memory adapter. Keep them independent of running OBS, channels, credentials and network access.

## Browser verification

Install Chromium for Playwright once, or set `CHROMIUM_PATH` to an existing compatible executable. To check the built distribution, run the following from the repository root with a single wheel in `dist`.

```sh
uv run --isolated --no-project --with playwright python -m playwright install chromium
uv run --isolated --no-project --with dist/*.whl python -I scripts/check_install.py
uv run --isolated --no-project --with 'mcp>=1.26,<2' --with dist/*.whl python -I scripts/check_mcp.py
uv run --isolated --no-project --with playwright --with dist/*.whl python -I scripts/check_browser.py
```

The browser check uses a fresh local rehearsal. It loads and rebinds a bundle, takes scenes, checks mixer and crop changes, confirms simulated recording, exports marks, checks narrow layouts and verifies log access during a disconnect. Pass `--screenshot docs/fourcast.png` to refresh the simulated example after a visual change. Inspect the image before committing.

## Review checklist

- Use explicit modes and server-side permission checks for every operation.
- Exercise stale state, unavailable sources and failures after a possible write.
- Keep locally bound scene information and private notes out of portable files.
- Include keyboard labels and test narrow screens for new controls.
- Describe what you tested and which real hardware or platform checks remain open.
- Follow the [security guide](SECURITY.md) for sensitive reports.

## Documentation changes

See the [operator library](docs/README.md) and [manuscript build](docs/manuscript/README.md). When a change affects the guide, build a new native PDF and HTML site. Verify the validation summary and inspect the separate offline reading copy. Keep build receipts and deployment files outside the source distribution.
