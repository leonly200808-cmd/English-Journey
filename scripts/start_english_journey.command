#!/bin/bash
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
LOG_DIR="$HOME/Library/Logs/EnglishJourney"
mkdir -p "$LOG_DIR"

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  if [ -n "$FRONTEND_PID" ]; then kill "$FRONTEND_PID" 2>/dev/null || true; fi
  if [ -n "$BACKEND_PID" ]; then kill "$BACKEND_PID" 2>/dev/null || true; fi
}
trap cleanup EXIT INT TERM

if [ ! -d "$BACKEND/app" ] || [ ! -f "$FRONTEND/package.json" ]; then
  echo "找不到 English Journey 的前后端项目目录：$ROOT"
  read -r -p "按回车关闭…"
  exit 1
fi

PYTHON=""
for candidate in "$BACKEND/.venv/bin/python" "$ROOT/.venv/bin/python" "$ROOT/venv/bin/python"; do
  if [ -x "$candidate" ]; then PYTHON="$candidate"; break; fi
done
if [ -z "$PYTHON" ]; then
  PYTHON="$(command -v python3 || true)"
fi
if [ -z "$PYTHON" ] || ! "$PYTHON" -c "import fastapi, uvicorn, pwdlib" >/dev/null 2>&1; then
  echo "找不到已安装 FastAPI、Uvicorn 和 pwdlib 的 Python 环境。"
  echo "没有修改账号文件。请先恢复项目原有 Python 虚拟环境。"
  read -r -p "按回车关闭…"
  exit 1
fi

health_matches() {
  curl -fsS --max-time 2 http://127.0.0.1:8000/api/health 2>/dev/null |
    "$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("app")=="English Journey" and d.get("api_fingerprint")=="english-journey-api-0.3.0-registration-v1" else 1)' >/dev/null 2>&1
}

if ! health_matches; then
  if lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "8000 端口已有其他服务，或运行着不匹配版本的后端。"
    echo "为避免误关进程或连接错误账号文件，本次没有启动第二个后端。"
    read -r -p "按回车关闭…"
    exit 1
  fi
  echo "正在启动 English Journey 后端…"
  cd "$BACKEND" || exit 1
  PYTHONPATH="$BACKEND" "$PYTHON" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 >"$LOG_DIR/backend.log" 2>&1 &
  BACKEND_PID=$!
  ready=0
  for _ in $(seq 1 30); do
    if health_matches; then ready=1; break; fi
    sleep 1
  done
  if [ "$ready" -ne 1 ]; then
    echo "后端启动失败。日志位置：$LOG_DIR/backend.log"
    read -r -p "按回车关闭…"
    exit 1
  fi
else
  echo "检测到 English Journey 后端已运行。"
fi

if ! curl -fsS --max-time 2 http://127.0.0.1:5173/ >/dev/null 2>&1; then
  if lsof -nP -iTCP:5173 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "5173 端口已被其他服务占用；为避免启动到错误页面，本次停止。"
    read -r -p "按回车关闭…"
    exit 1
  fi
  if [ ! -d "$FRONTEND/node_modules" ]; then
    echo "前端依赖目录不存在：$FRONTEND/node_modules"
    read -r -p "按回车关闭…"
    exit 1
  fi
  echo "正在启动 English Journey 前端…"
  cd "$FRONTEND" || exit 1
  npm run dev -- --host 0.0.0.0 --strictPort >"$LOG_DIR/frontend.log" 2>&1 &
  FRONTEND_PID=$!
  ready=0
  for _ in $(seq 1 30); do
    if curl -fsS --max-time 2 http://127.0.0.1:5173/ >/dev/null 2>&1; then ready=1; break; fi
    sleep 1
  done
  if [ "$ready" -ne 1 ]; then
    echo "前端启动失败。日志位置：$LOG_DIR/frontend.log"
    read -r -p "按回车关闭…"
    exit 1
  fi
else
  echo "检测到 English Journey 前端已运行。"
fi

open -a Safari "http://localhost:5173/"
echo "English Journey 已启动。后端：8000；前端：5173。"
echo "关闭此终端窗口会停止本次由快捷启动器启动的服务。"
wait
