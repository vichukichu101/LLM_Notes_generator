"""Client for a local llama.cpp OpenAI-compatible chat-completions server."""

from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


SYSTEM_PROMPT = """You are a careful teaching assistant. Turn lecture transcripts into accurate study material.
Do not invent facts absent from the transcript. If a detail is unclear, say so. Return only valid JSON
with this schema: {"title": string, "summary": string, "outline": [string],
"key_concepts": [{"term": string, "explanation": string}],
"quiz": [{"question": string, "answer": string}]}. Make 5 to 8 useful quiz questions.
"""


def generate_notes(
    transcript: str,
    endpoint: str,
    model: str,
    timeout_seconds: int = 300,
    max_tokens: int = 1800,
    temperature: float = 0.2,
) -> dict:
    """Ask the local LLM to generate structured notes and parse the JSON response."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Create study notes from this transcript:\n\n" + transcript},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    request = Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(
            f"Could not reach local LLM at {endpoint}. Start llama-server and try again ({exc})."
        ) from exc

    try:
        content = result["choices"][0]["message"]["content"]
        notes = json.loads(content)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("The local LLM returned an invalid response; try again or adjust the prompt.") from exc
    validate_notes(notes)
    return notes


def validate_notes(notes: dict) -> None:
    """Check the minimum output structure before writing files."""
    required = {"title": str, "summary": str, "outline": list, "key_concepts": list, "quiz": list}
    if not isinstance(notes, dict):
        raise RuntimeError("The LLM response must be a JSON object.")
    for key, expected_type in required.items():
        if not isinstance(notes.get(key), expected_type):
            raise RuntimeError(f"The LLM response is missing a valid '{key}' field.")
