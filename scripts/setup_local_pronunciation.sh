#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOCAL="$ROOT/backend/.local"
VENV="$LOCAL/openpronounce-venv"
CACHE="$LOCAL/openpronounce-hf"
PYTHON="$VENV/bin/python"
CLI="$VENV/bin/openpronounce"

mkdir -p "$LOCAL" "$CACHE"

if ! command -v python3 >/dev/null 2>&1; then
  echo "未找到 python3。请先在 Mac 上安装 Python 3.12 或更新版本。" >&2
  exit 1
fi
if ! command -v say >/dev/null 2>&1; then
  echo "未找到 macOS say 命令，无法生成本地安装自检语音。" >&2
  exit 1
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    brew install ffmpeg
  else
    echo "未找到 FFmpeg。请先安装 Homebrew 和 FFmpeg，再重新运行本脚本。" >&2
    exit 1
  fi
fi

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
