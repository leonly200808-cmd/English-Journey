#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
PROJECT_ROOT="$(cd "$BACKEND_DIR/.." && pwd)"
MODEL_DIR="$BACKEND_DIR/.local/tts"
PYTHON_BIN="${EJ_PYTHON:-}"

if [[ -z "$PYTHON_BIN" ]]; then
  for candidate in "$PROJECT_ROOT/venv/bin/python" "$BACKEND_DIR/.venv/bin/python"; do
    if [[ -x "$candidate" ]]; then PYTHON_BIN="$candidate"; break; fi
  done
fi
if [[ -z "$PYTHON_BIN" || ! -x "$PYTHON_BIN" ]]; then
  echo "找不到 English Journey 的项目虚拟环境。请设置 EJ_PYTHON=/完整路径/venv/bin/python 后重试。" >&2
  exit 1
fi

mkdir -p "$MODEL_DIR"
"$PYTHON_BIN" -m pip install -e "$BACKEND_DIR[voice]"

download_file() {
  local url="$1" destination="$2"
  if [[ -s "$destination" ]]; then
    echo "已存在：$(basename "$destination")"
    return
  fi
  echo "正在下载 $(basename "$destination")（仅首次安装；之后完全本地运行）..."
  curl --fail --location --retry 3 --output "$destination.tmp" "$url"
  mv "$destination.tmp" "$destination"
}

download_file "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.int8.onnx" "$MODEL_DIR/kokoro-v1.0.int8.onnx"
download_file "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin" "$MODEL_DIR/voices-v1.0.bin"

verify_file() {
  local file="$1" expected_size="$2" expected_sha="$3"
  local actual_size actual_sha
  actual_size="$(wc -c < "$file" | tr -d ' ')"
  actual_sha="$(shasum -a 256 "$file" | awk '{print $1}')"
  if [[ "$actual_size" != "$expected_size" || "$actual_sha" != "$expected_sha" ]]; then
    echo "模型文件校验失败：$(basename "$file")。为避免使用损坏或被替换的模型，已停止安装。" >&2
    exit 1
  fi
}
verify_file "$MODEL_DIR/kokoro-v1.0.int8.onnx" "114119327" "ae315a79b623f244700e4afb9246c46a26066782e049ba174bf3ba433970ee9c"
verify_file "$MODEL_DIR/voices-v1.0.bin" "28214398" "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"

EJ_TTS_MODEL_DIR="$MODEL_DIR" "$PYTHON_BIN" - <<'PY'
import os
from pathlib import Path
from kokoro_onnx import Kokoro
root = Path(os.environ["EJ_TTS_MODEL_DIR"])
engine = Kokoro(str(root / "kokoro-v1.0.int8.onnx"), str(root / "voices-v1.0.bin"))
available = set(engine.get_voices())
required = {"bm_lewis", "bf_emma", "bf_isabella", "bf_alice"}
missing = required - available
if missing:
    raise SystemExit("模型缺少角色音色：" + ", ".join(sorted(missing)))
print("本地神经语音安装完成。四个人物英式音色均已找到。")
PY
