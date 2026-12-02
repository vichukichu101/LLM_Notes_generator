#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${LLAMA_MODEL_PATH:-}" ]]; then
  echo "Set LLAMA_MODEL_PATH to a local .gguf instruction model file." >&2
  exit 2
fi

LLAMA_SERVER_BIN="${LLAMA_SERVER_BIN:-llama-server}"
LLAMA_HOST="${LLAMA_HOST:-127.0.0.1}"
LLAMA_PORT="${LLAMA_PORT:-8080}"
LLAMA_CONTEXT="${LLAMA_CONTEXT:-4096}"

exec "$LLAMA_SERVER_BIN" \
  --model "$LLAMA_MODEL_PATH" \
  --host "$LLAMA_HOST" \
  --port "$LLAMA_PORT" \
  --ctx-size "$LLAMA_CONTEXT"
