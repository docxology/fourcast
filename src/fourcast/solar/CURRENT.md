# Current solar wind with SynthOBS

The seven cues run for 18 minutes. Rehearsal uses labeled replay images. The JSON never starts a reader, changes an OBS setting or contains a machine-specific scene ID.

## Start a local test

Install [SynthOBS](https://github.com/docxology/SynthOBS) 1.619.2 and [FourCast](https://github.com/docxology/fourcast) 0.7.1 into one Python environment. For example, from sibling source checkouts run `uv pip install ./SynthOBS ./fourcast` in an active virtual environment. Open OBS in Studio Mode with a dedicated collection and all outputs idle. Configure its authenticated local WebSocket. Then run

```sh
fourcast --mode test --example synthobs-current --solar-reader
```

Test enables real scene controls and locks output commands. The reader contacts NOAA SWPC once per minute. Keep the terminal open. Ctrl-C closes the desk and reader. A busy port aborts startup. Use only one owner. If running `synthobs-stream --live` separately, omit `--solar-reader`. The embedded wind display is available only with the managed reader.

## Prepare and bind the pictures

Add separate 1920 × 1080 OBS Browser Sources with control permissions disabled. Append each path below to `http://127.0.0.1:8766`. Use local files for the last two roles. For local graphics run `synthobs-stream --export solar-files` with a new destination and keep the files together. Leave existing replay sources intact.

| Minute | Role | Source |
| --- | --- | --- |
| 00 | NOAA · Solar title | /opening |
| 01 and 13 | NOAA · Current wind | /wind |
| 05 | NOAA · Gateway | /phase |
| 08 | NOAA · Discussion | /lower above a camera or wave field |
| 12 | Solar standby | Local standby.html |
| 16 | Closing | Local closing.html |

Assign the six roles in FourCast. If you added scenes after launch, reopen the bundle once the desk sees them. Keep exported bindings private. For a repeat visit, export both files from the desk. Export assigns portable role names. Use the resulting pair together because the map checks the exact JSON bytes.

```sh
fourcast --mode test --bundle show.fourcast.json --bindings local.fourcast-bindings.json --solar-reader
```

## Check the return

Compare NOAA SWPC speed and UTC in the desk, native Preview and `http://127.0.0.1:8766/health.json` (time and status). The observation can trail the clock by several minutes. Phase and lock are model outputs. The optional FractiSynth HUD polls independently and also checks solar flux and active regions. Compare wind speeds only for matching observation times.

On WAITING or HOLD, cue standby and inspect Preview before taking. At minute 13 return only after CURRENT, a fresh time and a matching picture. FourCast suppresses the speed when data expire. The status describes the reader, not which scene is on Program. It does not certify streaming or delivery.
