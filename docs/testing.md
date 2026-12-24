# Offline audit and reproducible tests

This audit exercises the local state machine, user interface, parsers and package using synthetic data. It does not use OBS credentials, enumerate real shows, contact a streaming destination or test audience delivery. A passing run establishes the expectations in these tests. It cannot prove that every possible race, input or renderer is covered.

## Library and connection regression checks

The Python suite checks all 20 examples. It checks 126 distinct citation keys across the original episodes and all 7,200 seconds of the [two-hour show](reviewstream.md), including 141 catalog entries. The presenter test opens the deck from Bundles, verifies the separate audience window, reveals an example, restores a log and reaches the end without an OBS command. It round-trips deterministic ZIPs and checks existing destinations. Browser checks exercise search, a single-episode download, the minute-eight cue, a narrow dialog and retention of Program on load. The fault tests change the connection or Preview during capture, revoke a ticket across an observation gap, and exercise a refusal after a simulated cut.

Run [the installation check](../scripts/check_install.py) in the wheel environment. It uses an unrelated working directory, compares all 20 printed briefs with the ZIP and checks the packaged lookup at second zero. The Chrome test also pins a cue through a reload, navigates Q&A, returns to the paused countdown and tests an expired Preflight sample. These actions must emit zero requests to `/action`. Use `--mobile-screenshot mobile.png` for the narrow view and `--audio-screenshot sound.png` for the A/B comparison. The check exercises both holds, clear and close without an OBS write.

The same browser check opens the opt-in `/review-stage` presenter against a bound offline test server with synthetic artwork. It links the deck, sends a cue, suppresses a click while a step is in flight, sends only when the scrubber is released, and holds the link after an external stamp change or a hidden tab. That exercises `review.js` and the deck's explicit clock interface.

The separate [MCP smoke test](mcp.md) requires the installed wheel and optional SDK. It opens two stdio sessions and never reads a real OBS configuration.

For a fresh bibliography, run `uv run --locked python scripts/check_review_year.py /path/to/works.json`. A matching edition has no added, missing, changed or duplicate entries. A file digest match also confirms identical source bytes.

## Reproduce the checks

Use the [contributor environment](../CONTRIBUTING.md) with Node and the project Python dependencies available. Run the following from the checkout.

```sh
bash scripts/gate.sh
PYTHONPATH=src python -B scripts/probe_protocol.py
PYTHONPATH=src:. python -B -m scripts.probe_recovery
python -B scripts/plot_abstracts.py --check
uv build
```

The gate runs the Python and Node suites, a CLI help check and JavaScript syntax checks. The probes print eight command traces and [six recovery trials](manuscript/03_recovery.md). The diagram check compares the opening pages and paper sequence with their inputs. The browser test is separate. Run [the wheel check](../CONTRIBUTING.md#browser-verification) with Chromium and Playwright. It launches a temporary simulated desk on loopback. Tests do not need a real OBS profile.

## Generated cases

| Family | Reproducible sample | Invariant |
| --- | --- | --- |
| [Commands and source geometry](../tests/test_command_properties.py) | Seeds starting at `0x4ca57`. 2,048 rectangles, 1,280 output commands, 256 fades and 512 meter samples | Invalid edits stop before writing. Allowed actions respect the current show and mode. One malformed channel leaves other readings usable. |
| [Bundle parity](../tests/test_bundle_properties.py) | 1,039 byte cases, 221,184 Unicode comparisons and 128 binding pairs with 256 mutations | Python and the browser module agree on the tested labels and file inputs. A changed digest or row count invalidates a binding. |
| [Portable schedules](../tests/bundle-properties.mjs) | 512 schedules and 1,024 log entries | Rebinding retains the schedule. A portable plan omits machine identifiers. Notes stay out of chapters. |
| [Logbook](../tests/logbook.mjs) | 4,096 timestamp round trips, 4,096 clock steps and 1,024 mixed logs | Corrections preserve original marks. Pauses exclude elapsed time. Invalid or duplicate chapters are refused. |
| [Desk state](../tests/panels.mjs) | All 84 panel permutations with visibility and health settings, 2,048 malformed layouts and 2,048 restored schedules | Only presentation choices travel in a layout. The next pending item follows the agenda and wraps correctly. |
| [Installed browser](../scripts/check_browser.py) | Seed `0x4ca57`, 256 randomized rundown operations plus scripted interactions | The selected row and completion counts match the model after each event. Local tools issue no OBS action. |

These counts refer to different kinds of observations. A character comparison is much smaller than a complete browser interaction. Preserve the original seed and add a focused regression when a counterexample is found.

## Failure cases worth repeating

- **Unreadable results.** Supply a nonfinite meter reading or return an unencodable state after a successful take. The bridge reports an unavailable reading or an unconfirmed command. A rejected readback issues no new ticket. Check Program before deciding what to do next.
- **Slow scene and state reads.** Age a pending Preview across a newer state read. Cut stays disabled until a fresh image arrives. Both main images have freshness checks. A scene guard cannot detect a changed slide in the same window.
- **Interrupted launch.** Start a local timer before the launch plan arrives. The delayed response leaves the timer alone. Dismiss the binding dialog, reload and resume from Bundles.
- **Transition changes.** Change duration during selection or switch collections during cleanup. The bridge rechecks the selected transition and show before restoring settings. OBS can still change after a check.
- **Incomplete sources.** A missing dimension disables crop while the rest of the desk remains usable. A late output start in Test blocks the pending edit.
- **Storage failure.** Corrupt a saved plan or deny storage in a disposable browser context. The desk must still open, show the warning when storage is unavailable and permit in-memory marks.
- **Interrupted commands.** The [failure experiment](manuscript/03_experiment.md) demonstrates why identical error codes can accompany different Program states. The browser never automatically repeats an uncertain command.

For a hardware check, use a dedicated collection and [the offline Test procedure](operations.md). Record the OBS version, source type, browser, mode and observed result separately. Exclude actual meeting screenshots, private logs, launch keys and device bindings from reports.

## SynthOBS acceptance

Run the installed browser check with `--solar-screenshot rehearsal.png` for a capture of the wind and phase monitors. It verifies the downloaded kit byte for byte, six bindings, seven cues and takes, the interruption drill, persistent completion counts and loopback-only requests. The package tests also check transparency, media sizes, the measurement count and refusal to overwrite a ZIP. The current-data example also checks all seven Preview assignments, the fork ZIP, synthetic expiry and speed suppression without contacting NOAA. Use the [source guide](../src/fourcast/solar/README.md) to match the current-data service separately.

To reproduce the five graphics, install the FourCast and SynthOBS wheels together in a test environment with Playwright and Chromium. Run `python scripts/render_synthobs.py new-folder` from the FourCast checkout. The script checks the exact packaged measurements, renders the five local SynthOBS pages offline at 1920 × 1080 and checks replay labels, plot size and final speed. Browser and font versions can affect pixels. Inspect generated graphics before updating the packaged files.

## Verify the lesson handoff

The regular gate covers missing or changed files, wrong agenda bytes, stale media commands, a shared scene and a lost playback acknowledgment. Run the [browser exercise](lessons.md#repeat-the-playback-checks) against the extracted lesson library for decoding and sound controls. Verify native Test separately with a dedicated source. Read back Program identity, playback position and track state, listen to the result, and confirm deactivation after the return. Record native and browser results separately.
