"""Audio preparation helpers."""

from __future__ import annotations

import subprocess
from pathlib import Path


def prepare_audio(input_path: Path, output_path: Path, ffmpeg: str) -> Path:
    """Convert audio to mono 16 kHz PCM WAV for predictable ASR input."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {input_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(input_path),
        "-ar",
        "16000",
        "-ac",
        "1",
        "-c:a",
        "pcm_s16le",
        str(output_path),
    ]
    try:
        subprocess.run(command, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError("ffmpeg was not found. Install it and check the FFMPEG setting.") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError("ffmpeg could not convert the input audio.") from exc
    return output_path
