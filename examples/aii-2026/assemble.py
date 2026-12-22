"""Assemble modular FourCast lessons from measured LectureCreate speech."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import wave

from PIL import Image
from lecturecreate.captions import to_srt, to_vtt
from lecturecreate.schema import Beat, Lecture, Section, VisualSpec
from lecturecreate.tts.speech import split_narration

from slate_design import render

FPS = 30
RATE = 24000
TITLE = "Active Inference Institute · 2026 ReviewStream"
VOICE = "Kokoro-82M · af_heart stock synthetic voice · generated locally"
RIGHTS = ("Original narration and graphics by FourCast contributors under MIT. "
          "Referenced recordings remain with their publishers. "
          "No archive footage or audio is included.")
VOICE_LINK = "https://huggingface.co/hexgrad/Kokoro-82M"


def run(args, *, cwd=None, capture=False):
    result = subprocess.run([str(s) for s in args], cwd=cwd, stdin=subprocess.DEVNULL,
                            check=True, capture_output=capture, text=True)
    return result.stdout if capture else None


def ffmpeg(*args, cwd=None):
    return run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
                "-filter_threads", 2, "-threads", 3, "-n", *args], cwd=cwd)


def probe(path):
    return json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                           "-show_chapters", "-of", "json", path], capture=True))


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def text(path, content):
    with path.open("x", encoding="utf-8") as file:
        file.write(content)


def dump(path, obj):
    text(path, json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def concat_file(path, entries):
    # Filenames are generated here or held in a trusted new render workspace.
    lines = ["ffconcat version 1.0"]
    for filename, seconds in entries:
        spelling = str(filename)
        if "\n" in spelling or "'" in spelling:
            raise ValueError("Use a render path without apostrophes or newlines.")
        lines.append(f"file '{spelling}'")
        if seconds is not None:
            lines.append(f"duration {seconds:.9f}")
    if entries[-1][1] is not None:
        lines.append(f"file '{entries[-1][0]}'")
    text(path, "\n".join(lines)+"\n")


def module_render(module, source, output, work, *, encoder, tempo):
    slug = module["id"]
    if not re.fullmatch("[a-z][a-z0-9-]*", slug):
        raise ValueError("Invalid module ID.")
    cache = work / slug
    cache.mkdir()
    pack = output / slug
    pack.mkdir()
    speech = json.loads((source / slug / "speech.json").read_bytes())
    samples = 0
    images = []
    beats = []
    chapters = []
    narration = []
    title = module["title"]
    fps_samples = RATE // FPS
    with wave.open(str(cache / "voice.wav"), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for i, card in enumerate(module["cards"], 1):
            start = samples
            split = [row for row in speech if row["card"] == i]
            expected_text = split_narration(card["narration"], max_chars=258)
            if not split or [row["text"] for row in split] != expected_text:
                raise ValueError(f"Regenerate measured speech for {slug} card {i}.")
            chapters.append({"start_ms": round(start*1000/RATE), "title": card["title"]})
            narration += [card["title"], card["narration"], ""]
            graphic = 0
            for j, row in enumerate(split):
                filename = row["file"]
                if not re.fullmatch(r"\d{2}-\d{2}\.wav", filename):
                    raise ValueError("Unexpected narration clip filename.")
                clip = source / slug / filename
                if tempo != 1.0:
                    changed = cache / filename
                    ffmpeg("-i", clip, "-af", f"atempo={tempo:.6f}", changed)
                    clip = changed
                with wave.open(str(clip), "rb") as read:
                    if (read.getframerate(), read.getnchannels(), read.getsampwidth()) != (RATE, 1, 2):
                        raise ValueError("Narration clips must be mono 24kHz PCM.")
                    count = read.getnframes()
                    wav.writeframesraw(read.readframes(count))
                silence = round((.18 if j + 1 < len(split) else .65)*RATE)
                wav.writeframesraw(bytes(silence*2))
                # Pad each pictured beat to the nearest whole frame. Sound and
                # caption starts therefore share the same clock with the images.
                offset = (-(count+silence)) % fps_samples
                wav.writeframesraw(bytes(offset*2))
                variant = max(1, math.ceil((j+1)*len(card["lines"])/len(split)))
                image = cache / f"card-{i:02}-{variant}.png"
                if not image.exists():
                    render(module, card, i, variant, image)
                if graphic != variant:
                    images.append([image, 0.0])
                    graphic = variant
                images[-1][1] += (count+silence+offset)/RATE
                beats.append(Beat(id=f"{slug}-{i:02}-{j+1:02}", narration=row["text"],
                                  visual=VisualSpec(kind="bullets", title=card["title"],
                                                    subtitle=title, bullets=card["lines"]),
                                  start_ms=round(samples*1000/RATE),
                                  duration_ms=round(count*1000/RATE)))
                samples += count+silence+offset
    lecture = Lecture(title=title, sections=[Section(id=slug, title=title, beats=beats)])
    text(pack / "captions.vtt", to_vtt(lecture))
    text(pack / "captions.srt", to_srt(lecture))
    text(pack / "transcript.txt", title+"\n\n"+"\n".join(narration))
    with Image.open(images[0][0]) as poster:
        poster.save(pack / "poster.jpg", quality=93, subsampling=0)
    concat_file(cache / "picture.ffconcat", images)
    frames = samples // fps_samples
    encoding = (["-c:v", "h264_videotoolbox", "-b:v", "1500k", "-allow_sw", "1"] if encoder=="videotoolbox"
                else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19"])
    ffmpeg("-f", "concat", "-safe", "0", "-i", cache / "picture.ffconcat",
           "-vf", "fps=30,format=yuv420p", "-frames:v", frames, *encoding,
           "-g", 60, "-an", "-movflags", "+faststart", cache / "picture.mp4")
    ffmpeg("-i", cache / "voice.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=10,aresample=48000",
           "-ar", 48000, "-ac", 1, cache / "normalized.wav")
    ffmpeg("-i", cache / "picture.mp4", "-i", cache / "normalized.wav", "-i", pack / "captions.srt",
           "-map", "0:v", "-map", "1:a", "-map", "2:s", "-map_metadata", "-1",
           "-metadata", f"title={title}", "-metadata", "artist=FourCast contributors",
           "-metadata", f"comment={VOICE}", "-metadata", f"copyright={RIGHTS}",
           "-metadata:s:s:0", "language=eng", "-metadata:s:a:0", "language=eng",
           "-c:v", "copy", "-c:a", "aac", "-ar", 48000, "-ac", 2, "-b:a", "128k",
           "-c:s", "mov_text", "-movflags", "+faststart", pack / "lesson.mp4")
    info=probe(pack / "lesson.mp4")
    picture=next(s for s in info["streams"] if s["codec_type"]=="video")
    assert picture["codec_name"]=="h264" and picture["width"]==1920 and picture["height"]==1080
    assert picture["r_frame_rate"]=="30/1" and abs(float(info["format"]["duration"])-samples/RATE)<.09
    print(slug, round(samples/RATE, 2), "seconds, 1080p30, English captions", flush=True)
    return dict(id=slug, title=title, samples=samples, chapters=chapters, section=lecture.sections[0])


def stamp(ms):
    seconds = ms // 1000
    return f"{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02}"


def assemble(args):
    modules=json.loads(args.modules.read_bytes())
    agenda_path = args.agenda.resolve()
    agenda = json.loads(agenda_path.read_bytes())
    if ([row["label"] for row in agenda["segments"]] != [module["title"] for module in modules]
            or any(row["role"] != "Slides" for row in agenda["segments"])):
        raise ValueError("The screening agenda must match the selected modules in order.")
    args.output.mkdir()
    args.work.mkdir()
    output=args.output.resolve()
    work=args.work.resolve()
    source=args.speech.resolve()
    elapsed = sum(row["duration_ms"] for module in modules for row in
                  json.loads((source/module["id"]/"speech.json").read_bytes()))
    # Pitch-preserving pacing is used only if measured local speech would fall
    # below the minimum length. Keep the film between 30 and 60 minutes.
    tempo=min(1.0, elapsed/1830000)
    if tempo<.84 or elapsed>3550000:
        raise ValueError("Measured runtime needs a revised editorial treatment.")
    modules_dir=output/"Lessons"
    modules_dir.mkdir()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures=[pool.submit(module_render, module, source, modules_dir, work,
                             encoder=args.encoder, tempo=tempo) for module in modules]
        results=[future.result() for future in futures]
    shutil.copyfile(agenda_path, output/"aii-screening.json")
    edition_digest=digest(agenda_path)
    master_picture, master_audio = [], []
    full_sections, starts, transcript, summary = [], [], [], []
    offset=0
    for n,(module,result,segment) in enumerate(zip(modules,results,agenda["segments"],strict=True),1):
        duration_ms=round(result["samples"]*1000/RATE)
        assert duration_ms<=segment["minutes"]*60000
        slug=result["id"]
        folder=modules_dir/slug
        names=("lesson.mp4","poster.jpg","captions.vtt","captions.srt","transcript.txt")
        ids=list(dict.fromkeys(ref for card in module["cards"] for ref in card["sources"]))
        credits=[VOICE+" · "+VOICE_LINK,
                 "Active Inference Institute 2026 video archive and FourCast original presentation"]
        credits.extend("Referenced recording · https://www.youtube.com/watch?v="+ref for ref in ids)
        dump(folder/"lesson.json",dict(version=1,bundle="aii-screening",
             title=result["title"],agenda_sha256=edition_digest,segment=n,duration_ms=duration_ms,
             chapters=result["chapters"],credits=credits,rights=RIGHTS,
             sha256={name:digest(folder/name) for name in names}))
        chapter_start=round(offset*1000/RATE)
        starts.append((chapter_start,result["title"]))
        full_sections.append(result["section"])
        for beat in result["section"].beats:
            beat.start_ms+=chapter_start
        summary.append(dict(id=slug, title=result["title"], start_ms=chapter_start,
                            duration_ms=duration_ms, cue=n, source_ids=ids))
        offset+=result["samples"]
        master_picture.append((work/slug/"picture.mp4",None))
        master_audio.append((work/slug/"normalized.wav",None))
        transcript.append((folder/"transcript.txt").read_text())
    total_ms=round(offset*1000/RATE)
    if not 1800000<=total_ms<=3600000:
        raise ValueError("Measured final cut is outside the requested length.")
    master=Lecture(title=TITLE,sections=full_sections)
    text(output/"ReviewStream-2026.vtt",to_vtt(master))
    text(output/"ReviewStream-2026.srt",to_srt(master))
    text(output/"Transcript.txt","\n\n".join(transcript))
    text(output/"Chapters.txt","\n".join(f"{stamp(ms)} {val}" for ms,val in starts)+"\n")
    concat_file(work/"master-video.ffconcat",master_picture)
    concat_file(work/"master-voice.ffconcat",master_audio)
    chapter_data=[";FFMETADATA1"]
    for i,(start,title) in enumerate(starts):
        end=starts[i+1][0] if i+1<len(starts) else total_ms
        chapter_data+=["[CHAPTER]","TIMEBASE=1/1000",f"START={start}",f"END={end}",f"title={title}"]
    text(work/"chapters.ffmeta","\n".join(chapter_data)+"\n")
    final=output/"Active-Inference-Institute-2026-ReviewStream.mp4"
    ffmpeg("-f", "concat", "-safe", 0, "-i", work/"master-video.ffconcat",
           "-f", "concat", "-safe", 0, "-i", work/"master-voice.ffconcat",
           "-i", output/"ReviewStream-2026.srt", "-i", work/"chapters.ffmeta",
           "-map", "0:v", "-map", "1:a", "-map", "2:s", "-map_metadata", "-1", "-map_chapters", "3",
           "-metadata", f"title={TITLE}", "-metadata", "artist=FourCast contributors",
           "-metadata", f"comment={VOICE}", "-metadata", f"copyright={RIGHTS}",
           "-metadata:s:s:0", "language=eng", "-metadata:s:a:0", "language=eng",
           "-c:v", "copy", "-c:a", "aac", "-ar", 48000, "-ac", 2, "-b:a", "128k",
           "-c:s", "mov_text", "-movflags", "+faststart", final)
    info=probe(final)
    assert len(info["chapters"])==len(starts) and abs(float(info["format"]["duration"])-total_ms/1000)<.15
    shutil.copyfile(modules_dir / modules[0]["id"] / "poster.jpg", output / "Poster.jpg")
    dump(output/"Edition.json",dict(title=TITLE, duration_ms=total_ms, modules=summary,
                                    voice=VOICE, voice_model=VOICE_LINK, rights=RIGHTS,
                                    agenda_sha256=edition_digest, sha256=digest(final)))
    print("Complete narrated cut",stamp(total_ms),flush=True)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--modules",type=Path,required=True)
    cli.add_argument("--speech",type=Path,required=True)
    cli.add_argument("--agenda",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--work",type=Path,required=True)
    cli.add_argument("--encoder",choices=("videotoolbox","x264"),default="x264")
    cli.add_argument("--jobs",type=int,choices=(1,2),default=2)
    assemble(cli.parse_args())


if __name__=="__main__":
    main()
