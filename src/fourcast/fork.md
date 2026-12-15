# Fork a FourCast show

Start with `lightning` for a five-minute talk or `daf-01` for an 80-minute review. Each folder contains a v1 agenda named after the folder and a run sheet with planned start times. Use the [FourCast repository](https://github.com/docxology/fourcast) for setup.

1. Copy one agenda, edit its title, labels and whole minutes, and reuse roles where the same picture should return. Keep role names under 41 characters and labels under 81. The desk counts UTF-16 units.
2. From a checkout, run `uv run fourcast --check --bundle my-show.json` to see the timing. Start `uv run fourcast --bundle my-show.json` to rehearse. You can also choose the JSON file in **Bundles**.
3. Select a row, cue it, inspect Preview, then Cut or Fade. A repeated Slides role requires an independent slide advance. The timer never advances OBS.
4. For real OBS, start Monitor first. Bind roles to your own scenes. Keep the local mapping, notes and credentials outside a public fork. Review the text in a portable export before sharing it.

The DAF ReviewStream series covers 126 catalog entries dated 2026 in the December 15 snapshot. A catalog record may represent a version or collection. Each episode includes its own sources.json with catalog numbers, citation keys and DOI metadata. Use these for fact-checking. Only the agenda is a FourCast import. Reconcile later additions before claiming full-year coverage.

The SynthOBS folder contains the labeled replay artwork and host cues. Its own MIT license accompanies those assets. The bibliographic metadata identifies external works, whose full texts and rights are separate.
