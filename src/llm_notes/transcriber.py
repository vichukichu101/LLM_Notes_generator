"""Python wrapper around the whisper.cpp command-line program."""

from __future__ import annotations

import subprocess
from pathlib import Path


def transcribe(
    wav_path: Path,
    whisper_cli: str,
    model_path: Path,
    language: str = "auto",
) -> str:
    """Run whisper.cpp and return its plain-text transcript."""
    if not model_path.is_file():
        raise FileNotFoundError(f"Whisper model not found: {model_path}")
    command = [
        whisper_cli,
        "-m",
        str(model_path),
        "-f",
        str(wav_path),
        "--no-prints",
        "--output-txt",
        "--output-file",
        str(wav_path.with_suffix("")),
    ]
    if language != "auto":
        command.extend(["-l", language])
    try:
        subprocess.run(command, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError(
            "whisper-cli was not found. Build whisper.cpp and set WHISPER_CLI."
        ) from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError("whisper.cpp transcription failed; check its model and audio input.") from exc

    text_path = wav_path.with_suffix(".txt")
    if not text_path.is_file():
        raise RuntimeError(f"whisper.cpp finished but did not create {text_path}")
    transcript = text_path.read_text(encoding="utf-8").strip()
    if not transcript:
        raise RuntimeError("No speech was detected in the audio.")
    return transcript
