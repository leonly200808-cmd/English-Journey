#!/bin/zsh
set -e
cd "$(dirname "$0")"

echo "=============================================="
echo " English Journey · 角色声音试音室"
echo "=============================================="
echo ""

if [[ "$(uname -m)" != "arm64" ]]; then
  echo "检测到的不是 Apple Silicon Mac。本实验室目前面向 M 系列 Mac。"
  read "?按回车键关闭窗口..."
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "没有找到 Python 3。请先安装 Python 3.12。"
  read "?按回车键关闭窗口..."
  exit 1
fi

PYTHON_VERSION="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
if [[ "$PYTHON_VERSION" != "3.12" ]]; then
  echo "当前 Python 版本是 $PYTHON_VERSION。建议使用 Python 3.12。"
  echo "请先安装 Python 3.12 后再启动。"
  read "?按回车键关闭窗口..."
  exit 1
fi

if [[ ! -d ".venv" ]]; then
  echo "第一次启动：正在创建独立运行环境……"
  python3 -m venv .venv
fi

echo "正在检查试音室组件……"
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo ""
echo "正在启动试音室。首次生成时会下载声音模型，请耐心等待。"
echo "关闭本终端窗口即可停止试音室。"
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
