# Fork a FourCast show

Start with `lightning` for a five-minute talk or `daf-01` for an 80-minute review. Each folder contains a v1 agenda named after the folder and a run sheet with planned start times. Open `rehearsal.html` offline or print it. It compares the planned roles and does not contact OBS. Use the [FourCast repository](https://github.com/docxology/fourcast) for setup.

1. Copy one agenda, edit its title, labels and whole minutes, and reuse roles where the same picture should return. Keep role names under 41 characters and labels under 81. The desk counts UTF-16 units.
2. From a checkout, run `uv run fourcast --check --bundle my-show.json` to see the timing. Start `uv run fourcast --bundle my-show.json` to rehearse. You can also choose the JSON file in **Bundles**.
3. Select a row, cue it, inspect Preview, then Cut or Fade. If the next topic uses the scene already on Program, check the title and advance the document as needed. The timer never advances OBS.
4. For real OBS, start Monitor first. Bind roles to your own scenes. Keep the local mapping, notes and credentials outside a public fork. Review the text in a portable export before sharing it.

For the Active Inference Institute video archive, choose `aii-2026`. The folder includes a 120-minute agenda, host guide, public watch list, scene slates and planned chapters. Read its README for the snapshot, source links and playback instructions.

For the two-hour paper edition, import only `review-2026/review-2026.json`. The December 16 snapshot covers 130 paper records and 11 companion works. Use `host.html` privately, share `reading-list.html` with the audience and compare the planned description with the actual show before publishing. Run `fourcast --example review-2026 --export-review presenter.html` to create the separate interactive deck. Only capture its audience window. A page change there is immediately visible. Editing the JSON leaves these companion materials unchanged.

The earlier DAF ReviewStream series covers 126 catalog entries dated 2026 in the December 15 snapshot. A catalog record may represent a version or collection. Each episode includes its own sources.json with catalog numbers, citation keys and DOI metadata. Use these for fact-checking. Only the agenda is a FourCast import. Reconcile later additions before claiming full-year coverage.

For `synthobs-current`, read CURRENT.md for the reader, Browser Sources and local fallback. The SynthOBS folder contains the labeled replay artwork and host cues. Its own MIT license accompanies those assets. The bibliographic metadata identifies external works, whose full texts and rights are separate.
