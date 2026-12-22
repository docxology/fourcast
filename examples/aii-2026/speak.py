"""Produce measured local narration clips through LectureCreate."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import time

from lecturecreate.tts.mlx import MLXTTSBackend
from lecturecreate.tts.speech import inspect_speech, split_narration

VOICE = {
    "config.json": "a7ca69f4c4cfcfc030b994a0b33dbc69d209d05c800a74657e0346d522f4fd46",
    "kokoro-v1_0.safetensors": "5a5cb3d87478f2e74dfca208ee52209ccfce024095e137097fd276026506e45f",
    "voices/af_heart.safetensors": "4e40b08984cd84a86b4d07960939bd85bb6b3747dd747b7de48dca3aaeab37ca",
}

def pronunciation(text):
    for written, spoken in {
        "pymdp": "pie M D P", "GNN": "G N N", "GEO-INFER": "geo infer",
        "PRISM": "Prism", "POMDP": "P O M D P", "JAX": "Jacks", "AII": "A I I",
        "TTS": "T T S", "CSV": "C S V", "MLX": "M L X", "GitHub": "Git Hub",
    }.items():
        text = re.sub(r"(?<![\w])"+re.escape(written)+r"(?![\w])", spoken, text)
    return text

def generate(args):
    for name, expected in VOICE.items():
        with (args.model / name).open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != expected:
                raise ValueError(f"Stock model mismatch for {name}")
    modules = json.loads(args.modules.read_bytes())
    engine = MLXTTSBackend(model=str(args.model.resolve()),
                           voice=str((args.model / "voices/af_heart.safetensors").resolve()),
                           language="a", sample_rate=24000, max_chars=320,
                           local_files_only=True, max_tokens=2048)
    for module in modules:
        if args.only and module["id"] not in args.only:
            continue
        start = time.perf_counter()
        identity = module["id"]
        if not re.fullmatch("[a-z][a-z0-9-]*", identity):
            raise ValueError("Invalid module ID.")
        root = args.work / identity
        root.mkdir(parents=True, exist_ok=True)
        rows = []
        for i, card in enumerate(module["cards"], 1):
            texts = split_narration(card["narration"], max_chars=258)
            for j, text in enumerate(texts, 1):
                label = f"{i:02}-{j:02}"
                spoken = pronunciation(text)
                path = root / f"{label}.wav"
                key = root / f"{label}.txt"
                if not path.exists() or not key.is_file() or key.read_text() != spoken:
                    engine.synthesize(spoken, path)
                    key.write_text(spoken, encoding="utf-8")
                proof = inspect_speech(path, text=spoken)
                if proof["duration_ms"] <= 500 or proof["duration_ms"] >= 45000:
                    raise RuntimeError(f"Check speech audio for {identity}, {label}.")
                rows.append(dict(card=i, index=j, text=text, file=path.name,
                                 duration_ms=proof["duration_ms"]))
            print(identity, "slide", i, "audio seconds",
                  round(sum(r["duration_ms"] for r in rows if r["card"]==i)/1000, 1), flush=True)
        receipt = root / "speech.new"
        receipt.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        receipt.replace(root / "speech.json")
        print(identity, "finished speaking", len(rows), "clips in",
              round(time.perf_counter()-start, 1), "seconds", flush=True)

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("modules", type=Path)
    cli.add_argument("--model", type=Path, required=True)
    cli.add_argument("--work", type=Path, required=True)
    cli.add_argument("--only", action="append", default=[])
    generate(cli.parse_args())
