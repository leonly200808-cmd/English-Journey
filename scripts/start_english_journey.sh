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
  [ -z "$FRONTEND_PID" ] || kill "$FRONTEND_PID" 2>/dev/null || true
  [ -z "$BACKEND_PID" ] || kill "$BACKEND_PID" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

if [ ! -d "$BACKEND/app" ] || [ ! -f "$FRONTEND/package.json" ]; then
  echo "找不到 English Journey 前后端目录：$ROOT"
  exit 1
fi

PYTHON=""
for candidate in "$BACKEND/.venv/bin/python" "$ROOT/.venv/bin/python" "$ROOT/venv/bin/python"; do
  if [ -x "$candidate" ]; then PYTHON="$candidate"; break; fi
done
[ -n "$PYTHON" ] || PYTHON="$(command -v python3 || true)"
if [ -z "$PYTHON" ] || ! "$PYTHON" -c "import fastapi, uvicorn, pwdlib" >/dev/null 2>&1; then
  echo "找不到已安装 FastAPI、Uvicorn 和 pwdlib 的 Python 环境；未修改任何账号数据。"
  exit 1
fi

EXPECTED_STORE_FINGERPRINT="$(cd "$BACKEND" && PYTHONPATH="$BACKEND" "$PYTHON" -c 'from app import storage; print(storage.store_path_fingerprint())' 2>/dev/null)" || {
  echo "无法确认当前项目的账号存储位置；为保护现有数据，本次停止。"
  exit 1
}
if [ -z "$EXPECTED_STORE_FINGERPRINT" ]; then
  echo "无法确认当前项目的账号存储位置；为保护现有数据，本次停止。"
  exit 1
fi

STORE_PATH="$(cd "$BACKEND" && PYTHONPATH="$BACKEND" "$PYTHON" -c 'from app import storage; print(storage.store_path())' 2>/dev/null)" || {
  echo "无法确认 SQLite 账号数据库位置；为保护现有数据，本次停止。"
  exit 1
}
if [ -z "$STORE_PATH" ]; then
  echo "无法确认 SQLite 账号数据库位置；为保护现有数据，本次停止。"
  exit 1
fi

# Only stop a listener when its command line proves it belongs to this checkout.
# Never kill an unrelated process merely because it occupies the expected port.
stop_owned_listener() {
  local port="$1" expected_path="$2" expected_marker="$3" pid command
  local pids
  pids="$(lsof -nP -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
  [ -n "$pids" ] || return 0
  while IFS= read -r pid; do
    [ -n "$pid" ] || continue
    command="$(ps -p "$pid" -o command= 2>/dev/null || true)"
    # Python's "-m uvicorn app.main:app" command line does not contain the
    # backend directory. Verify the process working directory as well as its
    # executable marker so our own server can be identified without guessing.
    local process_cwd
    process_cwd="$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p' | head -n 1)"
    if [[ "$process_cwd" == "$expected_path" && "$command" == *"$expected_marker"* ]]; then
      echo "发现本项目旧进程（PID $pid），正在安全重启…"
      kill -TERM "$pid" 2>/dev/null || true
      for _ in $(seq 1 10); do
        kill -0 "$pid" 2>/dev/null || break
        sleep 1
      done
      if kill -0 "$pid" 2>/dev/null; then
        echo "旧进程未能正常退出；为避免误操作，不强制结束。"
        return 1
      fi
    else
      echo "端口 $port 被其他进程占用（PID $pid），无法确认属于本项目；为保护其他服务，本次停止。"
      return 1
    fi
  done <<< "$pids"
}

health_matches() {
  curl -fsS --max-time 2 http://127.0.0.1:8000/api/health 2>/dev/null |
    "$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("app")=="English Journey" and d.get("api_fingerprint")=="english-journey-api-0.5.0-sqlite-v1" and d.get("account_store_fingerprint")==sys.argv[1] else 1)' "$EXPECTED_STORE_FINGERPRINT" >/dev/null 2>&1
}

if ! health_matches; then
  if lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
    stop_owned_listener 8000 "$BACKEND" "uvicorn" || exit 1
  fi
  if lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "8000 端口仍被占用；未启动新版服务。请查看 $LOG_DIR/backend.log"
    exit 1
  fi
  echo "正在启动后端（8000）…"
  cd "$BACKEND" || exit 1
  PYTHONPATH="$BACKEND" "$PYTHON" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 >"$LOG_DIR/backend.log" 2>&1 &
  BACKEND_PID=$!
  ready=0
  for _ in $(seq 1 30); do
    if health_matches; then ready=1; break; fi
    sleep 1
  done
  if [ "$ready" -ne 1 ]; then
    echo "后端启动失败，日志：$LOG_DIR/backend.log"
    exit 1
  fi
else
  echo "后端已运行。"
fi

frontend_matches() {
  local page
  page="$(curl -fsS --max-time 2 http://127.0.0.1:5173/ 2>/dev/null)" || return 1
  [[ "$page" == *"<title>English Journey</title>"* && "$page" == *'src="/src/main.tsx"'* ]] || return 1

  # A matching HTML shell is not enough: an unrelated/stale Vite server can
  # serve the same entry page while proxying API calls to the wrong backend.
  # Verify the backend reached THROUGH Vite's /api proxy is this checkout.
  curl -fsS --max-time 2 http://127.0.0.1:5173/api/health 2>/dev/null |
    "$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("app")=="English Journey" and d.get("api_fingerprint")=="english-journey-api-0.5.0-sqlite-v1" and d.get("account_store_fingerprint")==sys.argv[1] else 1)' "$EXPECTED_STORE_FINGERPRINT" >/dev/null 2>&1
}

if ! frontend_matches; then
  if lsof -nP -iTCP:5173 -sTCP:LISTEN >/dev/null 2>&1; then
    stop_owned_listener 5173 "$FRONTEND" "vite" || exit 1
  fi
  if lsof -nP -iTCP:5173 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "5173 端口仍被其他进程占用；为避免打开错误页面，本次停止。"
    exit 1
  fi
  if [ ! -d "$FRONTEND/node_modules" ]; then
    echo "缺少前端依赖：$FRONTEND/node_modules"
    exit 1
  fi
  echo "正在启动前端（5173）…"
  cd "$FRONTEND" || exit 1
  "$FRONTEND/node_modules/.bin/vite" --host 0.0.0.0 --strictPort >"$LOG_DIR/frontend.log" 2>&1 &
  FRONTEND_PID=$!
  ready=0
  for _ in $(seq 1 30); do
    if frontend_matches; then ready=1; break; fi
    sleep 1
  done
  if [ "$ready" -ne 1 ]; then
    echo "前端启动失败，日志：$LOG_DIR/frontend.log"
    exit 1
  fi
else
  echo "前端已运行。"
fi

open -a Safari "http://localhost:5173/"
echo "English Journey 前后端均已就绪。"
echo "后端日志：$LOG_DIR/backend.log"
echo "前端日志：$LOG_DIR/frontend.log"
wait
