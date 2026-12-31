#!/bin/zsh
set -e
cd "$(dirname "$0")"

echo "=============================================="
echo " English Journey · 角色声音试音室"
echo "=============================================="
echo ""

if [[ "$(uname -m)" != "arm64" ]]; then
  echo "这套试音室需要 Apple Silicon Mac（M 系列芯片）。"
  read "?按回车键关闭窗口..."
  exit 1
fi

PYTHON_BIN=""
for candidate in python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    VERSION="$("$candidate" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
    if [[ "$VERSION" == "3.12" || "$VERSION" == "3.11" ]]; then
      PYTHON_BIN="$(command -v "$candidate")"
      break
    fi
  fi
done

if [[ -z "$PYTHON_BIN" ]]; then
  echo "没有找到 Python 3.11 或 3.12。"
  echo "请把这个窗口截图发给我，我会指导你用最简单的方式补齐环境。"
  read "?按回车键关闭窗口..."
  exit 1
fi

if [[ ! -d ".venv" ]]; then
  echo "第一次启动：正在创建独立运行环境……"
  "$PYTHON_BIN" -m venv .venv
fi

if ! .venv/bin/python -c "import mlx_audio, misaki, streamlit" >/dev/null 2>&1; then
  echo "第一次启动：正在安装本地声音引擎……"
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -r requirements.txt
else
  echo "本地声音引擎已准备好。"
fi

echo ""
echo "正在打开角色声音试音室……"
echo "首次生成会下载模型；完成后模型会保存在本机缓存。"
echo "关闭这个窗口即可停止试音室。"
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false
