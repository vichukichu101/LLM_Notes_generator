"""Configuration loading for the command-line application."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_env_file(path: Path = Path(".env")) -> None:
    """Load simple KEY=VALUE settings without overwriting the current environment."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


@dataclass(frozen=True)
class Settings:
    whisper_cli: str
    whisper_model: Path
    ffmpeg: str
    llama_server_url: str
    llama_model: str
    llama_timeout_seconds: int
    llama_max_tokens: int
    llama_temperature: float

    @classmethod
    def from_environment(cls) -> "Settings":
        load_env_file()
        return cls(
            whisper_cli=os.getenv("WHISPER_CLI", "whisper-cli"),
            whisper_model=Path(os.getenv("WHISPER_MODEL", "models/ggml-base.en.bin")),
            ffmpeg=os.getenv("FFMPEG", "ffmpeg"),
            llama_server_url=os.getenv(
                "LLAMA_SERVER_URL", "http://127.0.0.1:8080/v1/chat/completions"
            ),
            llama_model=os.getenv("LLAMA_MODEL", "local-model"),
            llama_timeout_seconds=int(os.getenv("LLAMA_TIMEOUT_SECONDS", "300")),
            llama_max_tokens=int(os.getenv("LLAMA_MAX_TOKENS", "1800")),
            llama_temperature=float(os.getenv("LLAMA_TEMPERATURE", "0.2")),
        )
