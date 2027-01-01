#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOCAL="$ROOT/backend/.local"
VENV="$LOCAL/openpronounce-venv"
CACHE="$LOCAL/openpronounce-hf"
PYTHON="$VENV/bin/python"
CLI="$VENV/bin/openpronounce"

mkdir -p "$LOCAL" "$CACHE"
if [ ! -x "$PYTHON" ]; then
  python3 -m venv "$VENV"
fi
"$PYTHON" -m pip install --upgrade pip
"$PYTHON" -m pip install "openpronounce==1.1.0"

# Warm the compact English phoneme model once during setup. The analysis runs
# in fast mode: no cloud TTS, no remote transcription, and no uploaded audio.
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
say -o "$TMP_DIR/warmup.aiff" "Hello, Emma."
ffmpeg -nostdin -v error -y -i "$TMP_DIR/warmup.aiff" -ar 16000 -ac 1 "$TMP_DIR/warmup.wav"
unset HF_HUB_OFFLINE
HF_HOME="$CACHE" \
OPENPRONOUNCE_DEVICE=cpu \
OPENPRONOUNCE_PHONEME_MODEL="OpenPronounce/wav2vec2-base-phones-en" \
HF_HUB_DISABLE_TELEMETRY=1 \
HF_HUB_OFFLINE=0 \
OMP_NUM_THREADS=4 \
MKL_NUM_THREADS=4 \
"$CLI" "$TMP_DIR/warmup.wav" "Hello, Emma." --fast --json >/dev/null

touch "$LOCAL/openpronounce.ready"
echo "本地音素发音分析已准备完成（OpenPronounce 1.1.0，紧凑英语模型）。"
