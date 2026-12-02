"""Command-line interface and end-to-end lecture processing workflow."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from .audio import prepare_audio
from .config import Settings
from .formatter import to_markdown
from .generator import generate_notes
from .transcriber import transcribe


def safe_stem(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._")
    return cleaned or "lecture"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-notes",
        description="Transcribe a lecture locally and create structured study notes.",
    )
    parser.add_argument("audio", nargs="?", type=Path, help="Audio file to process")
    parser.add_argument("--transcript", type=Path, help="Generate notes from an existing transcript")
    parser.add_argument("--output-dir", type=Path, default=Path("output"), help="Output directory")
    parser.add_argument("--language", default="auto", help="Whisper language code, e.g. en; default: auto")
    parser.add_argument("--whisper-cli", help="Override WHISPER_CLI")
    parser.add_argument("--whisper-model", type=Path, help="Override WHISPER_MODEL")
    parser.add_argument("--llm-url", help="Override LLAMA_SERVER_URL")
    parser.add_argument("--keep-wav", action="store_true", help="Keep the converted intermediate WAV")
    return parser


def run(args: argparse.Namespace) -> int:
    settings = Settings.from_environment()
    whisper_cli = args.whisper_cli or settings.whisper_cli
    whisper_model = args.whisper_model or settings.whisper_model
    endpoint = args.llm_url or settings.llama_server_url

    if bool(args.audio) == bool(args.transcript):
        raise ValueError("Provide exactly one audio file or --transcript.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.transcript:
        if not args.transcript.is_file():
            raise FileNotFoundError(f"Transcript not found: {args.transcript}")
        transcript_text = args.transcript.read_text(encoding="utf-8").strip()
        transcript_path = args.transcript
        if not transcript_text:
            raise ValueError("Transcript file is empty.")
        stem = safe_stem(args.transcript.stem)
    else:
        audio_path = args.audio.resolve()
        stem = safe_stem(audio_path.stem)
        work_dir = args.output_dir / stem
        wav_path = prepare_audio(audio_path, work_dir / f"{stem}.wav", settings.ffmpeg)
        print("Transcribing audio with whisper.cpp...")
        transcript_text = transcribe(wav_path, whisper_cli, whisper_model, args.language)
        transcript_path = work_dir / "transcript.txt"
        transcript_path.write_text(transcript_text + "\n", encoding="utf-8")
        if not args.keep_wav:
            wav_path.unlink(missing_ok=True)

    result_dir = args.output_dir / stem
    result_dir.mkdir(parents=True, exist_ok=True)
    if transcript_path.parent != result_dir:
        transcript_path = result_dir / "transcript.txt"
        transcript_path.write_text(transcript_text + "\n", encoding="utf-8")

    print("Generating notes with the local LLM...")
    notes = generate_notes(
        transcript_text,
        endpoint=endpoint,
        model=settings.llama_model,
        timeout_seconds=settings.llama_timeout_seconds,
        max_tokens=settings.llama_max_tokens,
        temperature=settings.llama_temperature,
    )
    json_path = result_dir / "notes.json"
    markdown_path = result_dir / "notes.md"
    json_path.write_text(json.dumps(notes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(to_markdown(notes), encoding="utf-8")
    print(f"Transcript: {transcript_path}")
    print(f"Markdown notes: {markdown_path}")
    print(f"Structured notes: {json_path}")
    return 0


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        raise SystemExit(run(args))
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
