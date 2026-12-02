# Learning Guide

This guide follows one lecture file through the program. Read a section, then find the named file and trace the values it passes to the next step.

## 1. Start at the command line

The `llm-notes` command is registered in `pyproject.toml`. It calls `main()` in `src/llm_notes/cli.py`.

- `build_parser()` defines inputs such as the audio path, language, and output folder.
- `run()` coordinates the workflow.
- `main()` turns common setup and processing errors into readable terminal messages.

Try `llm-notes --help` after installing the package.

## 2. Configuration

`config.py` reads settings from the process environment and a simple `.env` file. The app keeps the path to each local tool/model outside the source code so the laptop and board can use different paths.

## 3. Prepare the audio

`audio.py` builds an argument list and starts `ffmpeg` with Python's `subprocess.run`. It asks for mono, 16 kHz, signed 16-bit PCM WAV, a common input format for speech recognition.

Notice that the command is a list of arguments. This avoids building a shell command string from filenames.

## 4. Transcribe with Whisper.cpp

`transcriber.py` calls the native `whisper-cli` program. The C/C++ inference engine lives in Whisper.cpp; Python handles file paths, options, and errors. The model file is separate from the program and must be downloaded for the desired language/accuracy tradeoff.

## 5. Ask the local LLM

`generator.py` sends the transcript to the llama.cpp server using Python's standard-library HTTP client. The system prompt requests a JSON object. Parsing and validation make sure the required fields exist before formatting.

The first MVP sends the whole transcript in one request. If a recording is too long for the selected model, later lessons can add chunking and merge notes from each chunk.

## 6. Save readable and structured results

`formatter.py` converts the structured Python dictionary into Markdown. The CLI also writes the same data as JSON, which is useful for a future web UI or quiz app.

## Data flow

```text
lecture audio
    -> ffmpeg WAV
    -> whisper.cpp transcript
    -> llama.cpp JSON response
    -> transcript.txt + notes.json + notes.md
```

## Suggested first code changes

1. Change the quiz count instruction in `generator.py` and inspect the new notes.
2. Add a `--title` option and use it in the notes prompt.
3. Add timestamps or speaker labels after confirming the chosen Whisper model can produce them.
4. Add transcript chunking for long lectures while preserving the source order.
5. Measure runtime and peak memory on the RUBIK Pi 3 before choosing final models.
