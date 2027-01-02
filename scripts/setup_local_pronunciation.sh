#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOCAL="$ROOT/backend/.local"
VENV="$LOCAL/openpronounce-venv"
CACHE="$LOCAL/openpronounce-hf"
PYTHON="$VENV/bin/python"
CLI="$VENV/bin/openpronounce"

mkdir -p "$LOCAL" "$CACHE"

# OpenPronounce 1.1.0 requires Python >=3.10. Use a known, supported
# interpreter instead of silently creating its venv with an older system Python.
PYTHON_BIN=""
for candidate in python3.12 python3.11 python3.10; do
  if command -v "$candidate" >/dev/null 2>&1; then
    version=$("$candidate" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    PYTHON_BIN="$(command -v "$candidate")"
    break
  fi
done
if [ -z "$PYTHON_BIN" ]; then
  if command -v brew >/dev/null 2>&1; then
    echo "未找到 Python 3.10 或更新版本，正在通过 Homebrew 安装 Python 3.12…"
    brew install python@3.12
    for candidate in "$(brew --prefix python@3.12)/bin/python3.12" python3.12; do
      if [ -x "$candidate" ] || command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_BIN="$candidate"
        break
      fi
    done
  fi
fi
if [ -z "$PYTHON_BIN" ]; then
  echo "发音分析需要 Python 3.10 或更新版本；未找到可用解释器。请安装 Python 3.12 后重试。" >&2
  exit 1
fi
PYTHON_VERSION="$("$PYTHON_BIN" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
if ! "$PYTHON_BIN" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)'; then
  echo "检测到 Python $PYTHON_VERSION，低于 OpenPronounce 要求；停止创建环境。" >&2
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

if [ -x "$PYTHON" ] && ! "$PYTHON" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)'; then
  echo "现有 OpenPronounce 环境使用旧版 Python，正在重建专用发音环境（不会改动主应用或账号数据）…"
  rm -rf "$VENV"
fi
if [ ! -x "$PYTHON" ]; then
  "$PYTHON_BIN" -m venv "$VENV"
fi
"$PYTHON" -c 'import sys; assert sys.version_info >= (3,10), sys.version'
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
