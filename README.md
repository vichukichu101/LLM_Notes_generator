# LLM Notes Generator

An edge-AI lecture assistant that turns a recording into a transcript, structured notes, key concepts, a summary, and quiz questions. The first version is a command-line app designed to be developed on a laptop and later moved to a RUBIK Pi 3.

## How it works

1. `ffmpeg` converts the input audio to mono, 16 kHz WAV.
2. `whisper.cpp` transcribes the WAV locally.
3. A local `llama.cpp` server generates structured study material from the transcript.
4. The app saves Markdown and JSON output under `output/`.

Audio and transcript are processed locally. The local LLM server is accessed over localhost by default.

## Requirements

- Python 3.10 or newer
- `ffmpeg`
- `whisper.cpp` built with its `whisper-cli` executable and a downloaded Whisper model
- `llama.cpp` `llama-server` and a compatible GGUF instruction model

The laptop workflow and RUBIK Pi deployment use the same Python app. Model size and speed will depend on the device; start with small quantized models on the board.

## Setup (Ubuntu)

Install system tools:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg git cmake build-essential
```

Create a virtual environment and install the Python package:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
```

Build `whisper.cpp` and download a model using its official instructions: <https://github.com/ggml-org/whisper.cpp>. Build `llama.cpp` and start its OpenAI-compatible local server using its official instructions: <https://github.com/ggml-org/llama.cpp>.

Copy `.env.example` to `.env`, then set paths for your binaries and models. Example:

```dotenv
WHISPER_CLI=/home/ubuntu/whisper.cpp/build/bin/whisper-cli
WHISPER_MODEL=/home/ubuntu/whisper.cpp/models/ggml-base.en.bin
LLAMA_SERVER_URL=http://127.0.0.1:8080/v1/chat/completions
```

Start the local model server in another terminal (model path and options depend on the model you choose):

```bash
llama-server -m /path/to/instruct-model.gguf --host 127.0.0.1 --port 8080
```

## Run

```bash
llm-notes lecture.wav
```

Or specify a destination and language:

```bash
llm-notes lecture.mp3 --output-dir output/week-01 --language en
```

The command prints the output paths when complete. If the LLM server is unavailable, transcription is still saved and the command reports the connection error; notes generation can be retried without transcribing again:

```bash
llm-notes --transcript output/lecture/transcript.txt --output-dir output/lecture
```

## Output

Each run creates:

- `transcript.txt` — Whisper.cpp transcript
- `notes.json` — structured notes data
- `notes.md` — readable summary, outline, concepts, and quiz

## Project layout

```text
src/llm_notes/
  cli.py          command-line entry point and workflow
  config.py       environment and CLI configuration
  audio.py        ffmpeg conversion to Whisper-friendly WAV
  transcriber.py  whisper.cpp command wrapper
  generator.py    local llama.cpp HTTP client and response parsing
  formatter.py    JSON-to-Markdown rendering
```

## Learning path

1. Run `llm-notes --help` and inspect `cli.py` to follow the command flow.
2. Read `audio.py` and `transcriber.py` to see how Python calls native tools.
3. Read `generator.py` to see a local HTTP request and structured JSON prompt.
4. Change the prompt in `generator.py`, then run it on a short lecture.
5. Once the laptop MVP works, configure smaller models and benchmark on the RUBIK Pi 3.

## Current scope

This is an initial CLI MVP. It does not include a web interface, live recording, speaker diarization, or automatic chapter timestamps yet. Keep recordings short while developing; very long transcripts may exceed the selected language model's context window.

## License

MIT. See [LICENSE](LICENSE).
