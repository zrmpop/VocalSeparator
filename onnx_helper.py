#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""VocalPeel v2 lightweight ONNX separation helper.

Reads a JSON config from argv[1] and writes newline-delimited JSON events to
stdout so the Qt GUI can show progress. Fully offline: the model path is
passed in explicitly, no HuggingFace / network calls are made.
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import numpy as np
import soundfile as sf

from demucs_onnx.inference import (
    N_CHANNELS,
    SAMPLE_RATE,
    SOURCES,
    _chunked_separate_single,
    load_audio,
    resample_to_native,
)
from demucs_onnx import SessionPool

SIX_SOURCES = ("drums", "bass", "other", "vocals", "guitar", "piano")
FFMPEG_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".mpeg", ".mpg", ".webm", ".m4v", ".m4a"}


def emit(event, **data):
    print(json.dumps({"event": event, **data}, ensure_ascii=False), flush=True)


def ffmpeg_extract(source: Path, ffmpeg: Path, workdir: Path) -> Path:
    """Convert video / M4A input to a temporary 44.1 kHz stereo WAV."""
    target = workdir / (source.stem + "_decode.wav")
    cmd = [
        str(ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(source), "-vn", "-ac", "2", "-ar", str(SAMPLE_RATE), str(target),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return target


def write_stem(path: Path, audio: np.ndarray, sr: int, codec: str):
    """Write one stem in the requested format (via ffmpeg for m4a)."""
    suffix = path.suffix.lower()
    if suffix == ".m4a":
        wav_tmp = path.with_suffix(".tmp.wav")
        sf.write(str(wav_tmp), audio.T, sr, subtype="FLOAT")
        # ffmpeg is resolved by caller via env VP_FFMPEG
        ffmpeg = Path(os.environ["VP_FFMPEG"])
        subprocess.run(
            [str(ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
             "-i", str(wav_tmp), "-c:a", "aac", "-b:a", "192k", str(path)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        wav_tmp.unlink(missing_ok=True)
        return
    if suffix == ".mp3":
        sf.write(str(path), audio.T, sr, format="MP3")
        return
    if suffix == ".flac":
        sf.write(str(path), audio.T, sr, format="FLAC")
        return
    if suffix == ".ogg":
        sf.write(str(path), audio.T, sr, format="OGG")
        return
    sf.write(str(path), audio.T, sr, format="WAV", subtype="FLOAT")


def main():
    cfg = json.loads(sys.argv[1])
    model_path = Path(cfg["model_path"])
    if not model_path.exists():
        emit("error", message=f"Model not found: {model_path}")
        return 2

    out_dir = Path(cfg["out"]); out_dir.mkdir(parents=True, exist_ok=True)
    codec = cfg.get("codec", "wav").lower()
    six = bool(cfg.get("six", False))
    sources = SIX_SOURCES if six else SOURCES
    wanted = list(sources)
    ffmpeg = Path(cfg.get("ffmpeg", ""))

    pool = SessionPool()
    providers = ["CPUExecutionProvider"]
    try:
        session = pool.get(model_path, providers)
    except Exception as exc:
        emit("error", message=f"Cannot load model: {exc}")
        return 3
    emit("loaded", model=str(model_path), stems=wanted)

    source = Path(cfg["input"])
    workdir = Path(cfg.get("workdir", str(out_dir))); workdir.mkdir(parents=True, exist_ok=True)
    try:
        decode_input = (
            ffmpeg_extract(source, ffmpeg, workdir)
            if source.suffix.lower() in FFMPEG_EXTENSIONS
            else source
        )
        audio, native_sr = load_audio(decode_input, target_sr=SAMPLE_RATE)
    except Exception as exc:
        emit("error", message=f"Cannot decode audio: {exc}")
        return 4

    total = time.time()
    result = _chunked_separate_single(
        session, sources, audio, wanted=wanted, verbose=False, progress=False,
    )
    if native_sr != SAMPLE_RATE:
        result = {k: resample_to_native(v, SAMPLE_RATE, native_sr) for k, v in result.items()}
    emit("separated", seconds=round(time.time() - total, 1))

    written = []
    for stem in wanted:
        target = out_dir / f"{stem}.{codec}"
        try:
            write_stem(target, result[stem], native_sr, codec)
            written.append(str(target))
            emit("written", stem=stem, path=str(target))
        except Exception as exc:
            emit("warn", stem=stem, message=str(exc))
    emit("done", files=written, stems=wanted, seconds=round(time.time() - total, 1))
    return 0 if written else 5


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        emit("error", message=str(exc))
        sys.exit(1)
