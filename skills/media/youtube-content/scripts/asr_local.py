"""Local fallback transcription when YouTube captions are refused (502/429).

Decodes with ffmpeg to 16 kHz mono WAV and hands faster-whisper a float32
numpy array, so faster-whisper never calls av.open() — recent PyAV removed the
``metadata_errors`` keyword that faster-whisper still passes.

    python asr_local.py <media> <out.txt> [model]

Writes timestamped lines of ~45 words plus <out.txt>.json with the run stats.
Measured 5.6x realtime with small.en, int8, 8 threads on a Windows laptop.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def to_wav(media: str) -> str:
    out = str(Path(tempfile.gettempdir()) / (Path(media).stem + ".asr.wav"))
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", media,
         "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", out],
        check=True,
    )
    return out


def read_wav(path: str) -> np.ndarray:
    with wave.open(path, "rb") as fh:
        frames = fh.readframes(fh.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def group(segments, words_target: int = 45):
    lines, buf, start = [], [], None
    for s in segments:
        text = s.text.strip()
        if not text:
            continue
        if start is None:
            start = s.start
        buf.append(text)
        if sum(len(b.split()) for b in buf) >= words_target:
            lines.append((start, " ".join(buf)))
            buf, start = [], None
    if buf:
        lines.append((start or 0.0, " ".join(buf)))
    return lines


def main() -> int:
    media, out = sys.argv[1], sys.argv[2]
    model_name = sys.argv[3] if len(sys.argv) > 3 else "small.en"
    started = time.perf_counter()
    audio = read_wav(to_wav(media))
    model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=8)
    segments, info = model.transcribe(
        audio,
        language="en",
        vad_filter=True,
        beam_size=1,
        condition_on_previous_text=False,
    )
    lines = group(segments)
    with open(out, "w", encoding="utf-8") as fh:
        for start, text in lines:
            fh.write(f"[{int(start // 60):02d}:{int(start % 60):02d}] {text}\n")
    meta = {
        "media": media,
        "model": model_name,
        "lines": len(lines),
        "words": sum(len(t.split()) for _, t in lines),
        "duration_min": round(info.duration / 60, 1),
        "seconds": round(time.perf_counter() - started, 1),
    }
    Path(out + ".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
