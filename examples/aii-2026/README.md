# Active Inference Institute 2026 ReviewStream

FourCast's `aii-2026` example has the original two-hour host rundown and the full public watch list. `aii-screening` maps nine original narrated modules into 45 minutes of screening and discussion time. The continuous film uses the measured speech timeline. The built-in example and its ZIP include the editable scripts, source links, timings and companion guide.

## Rehearse a module with the delivered media

Each folder in `Lessons/` is a six-file pack for the exact `aii-screening.json` agenda. In FourCast, load that agenda and choose **Media**. Select the six files in one module folder together. The desk verifies the files against the corresponding rundown cue and offers local playback, caption controls and return cueing. Load another module by selecting its six files. You can review the pack against the agenda without opening OBS.

```sh
fourcast --example aii-screening --check --lesson-pack Lessons/opening
fourcast --example aii-screening --lesson-pack Lessons/opening
```

For a multi-module OBS show, use one dedicated scene with a local Media Source per clip. Assign scenes to rows in the rundown editor and use Studio Mode Preview to check the first frame and audio routing. Keep playback, caption and monitor choices local to your setup. All published paths, hashes and chapter times describe source materials and exported media assets.

## Rebuild or replace the narration

Requires Python with LectureCreate, FFmpeg and Pillow. Stock neural generation uses LectureCreate's local MLX backend on Apple Silicon. The reference run used `mlx-audio==0.5.9`, `misaki[en]==0.9.4`, and the English `en_core_web_sm` 3.8 spaCy model. Obtain the [pinned Kokoro-82M 4-bit snapshot](https://huggingface.co/mlx-community/Kokoro-82M-4bit/tree/e4468a460f6f70b9125a003e0adb1ab7d4904bbd) in a directory named `Kokoro-82M-4bit`. The speech script checks the three exact files it uses. When the runtime and model are available locally, both inference and assembly can run offline. The render build uses the system's fonts and may vary in timing and pixels on other hosts.

```sh
HF_HUB_OFFLINE=1 python examples/aii-2026/speak.py modules.json \
  --model /path/to/Kokoro-82M-4bit --work speech

python examples/aii-2026/assemble.py --modules modules.json \
  --speech speech --agenda aii-screening.json \
  --output review-media --work review-render
```

Pass `--only MODULE_ID` to the speech script to regenerate a particular module. It reuses a local clip when its script text is identical. Use a fresh voice work directory after changing synthesis settings. The assembly step reserves audio and picture to the same frame clock and writes timing and chapter files from the measured clips. Caption groups within each measured speech segment follow text boundaries and proportional timing. To give clips different scene lengths, adjust the agenda and regenerate the lesson manifests together. The default assembler uses x264. On supported Macs, `--encoder videotoolbox` uses the hardware encoder.

`lecture.json` is a portable LectureCreate 1.0 artifact for the same beats. The standard LectureCreate renderer can use that content with another configured backend. The accompanying scripts retain the authored graphical progression and source IDs for the reference cut.

The code, original graphics, and original script are MIT-licensed. The narration uses the stock [Kokoro-82M voice](https://huggingface.co/hexgrad/Kokoro-82M), with no voice clone. The films use original graphics and synthetic speech. Public recording links are citations and follow-up resources. Their audio, video and image rights remain with the publishers.
