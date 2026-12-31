#!/bin/bash
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"

ROOT="$(cd "$(dirname "$0")" && pwd -P)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
LOG_DIR="$HOME/Library/Logs/EnglishJourney"
mkdir -p "$LOG_DIR"

# Create a convenient Desktop entry once, without replacing an existing item.
DESKTOP_SHORTCUT="$HOME/Desktop/English Journey.command"
if [ ! -e "$DESKTOP_SHORTCUT" ] && [ ! -L "$DESKTOP_SHORTCUT" ]; then
  ln -s "$ROOT/Start-English-Journey.command" "$DESKTOP_SHORTCUT" 2>/dev/null || true
fi

echo "English Journey：正在安全重启本项目服务……"

stop_project_listener() {
  local port="$1"
  local expected_dir="$2"
  local pids
  local pid=""
  pids="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
  [ -z "$pids" ] && return 0
  while IFS= read -r pid; do
    [ -z "$pid" ] && continue
    local cwd
    cwd="$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p' | head -n 1)"
    if [ "$cwd" = "$expected_dir" ]; then
      echo "停止旧版 English Journey 进程：$pid（端口 $port）"
      kill "$pid" 2>/dev/null || true
    else
      echo "错误：端口 $port 被其他目录的程序占用：$pid"
      echo "为避免影响其他软件，启动已中止，没有终止该进程。"
      exit 1
    fi
  done <<< "$pids"
}

stop_project_listener 8000 "$BACKEND"
stop_project_listener 5173 "$FRONTEND"
sleep 1

PYTHON=""
for candidate in "$BACKEND/.venv/bin/python" "$BACKEND/venv/bin/python" "$ROOT/.venv/bin/python" "$ROOT/venv/bin/python"; do
  if [ -x "$candidate" ]; then PYTHON="$candidate"; break; fi
done
[ -n "$PYTHON" ] || PYTHON="$(command -v python3 || true)"
if [ -z "$PYTHON" ] || ! "$PYTHON" -c 'import fastapi, uvicorn' >/dev/null 2>&1; then
  echo "错误：找不到已安装 FastAPI/Uvicorn 的 Python 环境。"
  echo "没有修改或删除任何账号数据。日志目录：$LOG_DIR"
  read -r -p "按回车关闭窗口……"
  exit 1
fi
if [ ! -x "$FRONTEND/node_modules/.bin/vite" ]; then
  echo "错误：前端依赖尚未安装（frontend/node_modules 不存在）。"
  echo "没有修改或删除任何账号数据。"
  read -r -p "按回车关闭窗口……"
  exit 1
fi

(
  cd "$BACKEND"
  nohup "$PYTHON" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 >"$LOG_DIR/backend.log" 2>&1 </dev/null &
)
(
  cd "$FRONTEND"
  nohup npm run dev -- --host 0.0.0.0 --port 5173 --strictPort >"$LOG_DIR/frontend.log" 2>&1 </dev/null &
)

echo "等待后端加载注册接口……"
READY=0
for _ in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:8000/openapi.json 2>/dev/null | grep -q '"/api/auth/register"'; then
    READY=1
    break
  fi
  sleep 1
done
if [ "$READY" -ne 1 ]; then
  echo "错误：后端未能加载注册接口。后端日志最后 40 行："
  tail -n 40 "$LOG_DIR/backend.log" 2>/dev/null || true
  echo "日志目录：$LOG_DIR"
  read -r -p "按回车关闭窗口……"
  exit 1
fi

for _ in $(seq 1 20); do
  if curl -fsS http://127.0.0.1:5173/ >/dev/null 2>&1; then break; fi
  sleep 1
done
if ! curl -fsS http://127.0.0.1:5173/ >/dev/null 2>&1; then
  echo "错误：前端未能启动。前端日志最后 40 行："
  tail -n 40 "$LOG_DIR/frontend.log" 2>/dev/null || true
  read -r -p "按回车关闭窗口……"
  exit 1
fi

echo "启动成功：注册接口已确认加载。"
echo "Mac 地址：http://127.0.0.1:5173"
echo "手机同一 Wi-Fi 可使用 Mac 的局域网 IPv4 地址和端口 5173。"
echo "日志目录：$LOG_DIR"
open -a Safari http://127.0.0.1:5173
