# Solar wind | An 18-minute SynthOBS show

Unzip the kit. In FourCast Rehearsal, choose **Bundles → SynthOBS · Solar wind → Load rundown**. Alternatively import `synthobs.json`. Select a row, press **Cue**, check Preview, then press **Cut**. Next selects a segment. Timers never switch scenes.

## Prepare an OBS collection

With outputs idle, create a dedicated collection in Studio Mode. Add the four stills as Image Sources, fit each to the 16:9 canvas and keep all edges visible. Add your camera and closing slate separately. Bind these six roles in FourCast. The files contain no device names, account identifiers or output commands.

| Elapsed | Role | Source | Host cue |
| --- | --- | --- | --- |
| 00:00 | Solar title | opening.jpg | Introduce the recorded hour and the difference between a measurement and a model. |
| 01:00 | Solar wind | wind.jpg | Read the UTC timestamp. Follow the speed curve from 412.9 to 416.7 km/s. |
| 05:00 | Gateway | phase.jpg | Explain the SynthOBS mapping. Phase bias and lock are calculated values. |
| 08:00 | Discussion | Host camera with optional lower.png above it | Take questions. Add a chapter mark for each topic. |
| 12:00 | Solar standby | standby.jpg | Demonstrate a break without displaying stale numbers as current. |
| 13:00 | Solar wind | wind.jpg | Verify the source label and observation time before returning. |
| 16:00 | Closing | Your credits | Credit NOAA SWPC and the open-source projects. End at 18:00. |

The stills show a replay. Keep that label visible. The transparent lower third fits a 1920 × 1080 canvas. The Discussion and Closing scenes are generic in rehearsal. For a second screen, show the audience graphic alone and keep the operator desk outside capture.

## Verify the reader separately

Current SynthOBS source includes a script-free `closing.html` alongside its exported pages and a loopback `/health.json` for its running reader. Older installations may provide only the five original views. Use a local credit slide if the closing page is unavailable. A fresh reader check covers the Browser Source alone. The native FractiSynth HUD checks additional feeds. Compare observation times before presenting a current figure.

## Optional current readings

Use the stream tools from [SynthOBS](https://github.com/docxology/SynthOBS) version 1.619.2 or the corresponding source checkout. Run `synthobs-stream --live` on the OBS host. Add separate 1920 × 1080 Browser Sources at `http://127.0.0.1:8766/opening`, `/wind`, `/phase` and `/lower`. Keep the offline standby still. Wait for CURRENT, inspect UTC and check the picture in native Preview. HOLD preserves the last reading. WAITING means no reading has been accepted. Select standby if a timestamp stops moving. For a managed reader use the separate `synthobs-current` example and explicitly launch FourCast with `--mode test --example synthobs-current --solar-reader`. Do not run both readers together.

## Credit and reuse

The replay uses 61 one-minute active records from [NOAA SWPC real-time solar wind](https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json) from 18:43 through 19:43 UTC on 15 December 2026. The selected fields are in `measurements.json`. The eclipse is an AI-generated illustration. The graph uses observations and SynthOBS computes the two model values. These values demonstrate the SynthOBS model.

SynthOBS material is provided under the enclosed MIT license. FourCast agenda and instructions are provided under the [FourCast MIT license](https://github.com/docxology/fourcast/blob/main/LICENSE).

## FourCast license

MIT License

Copyright (c) 2026 docxology and FourCast contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
