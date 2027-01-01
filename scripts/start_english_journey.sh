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
  echo "无法读取当前账号文件路径；为保护现有数据，本次停止。"
  exit 1
}
if [ -z "$STORE_PATH" ]; then
  echo "无法读取当前账号文件路径；为保护现有数据，本次停止。"
  exit 1
fi

# Back up existing account and learning records before starting the rebuilt backend.
# The file contains password hashes and session hashes, so keep it private to this Mac.
if [ -f "$STORE_PATH" ]; then
  if ! "$PYTHON" -c 'import json,sys; d=json.load(open(sys.argv[1], encoding="utf-8")); assert isinstance(d,dict) and isinstance(d.get("users"),list) and isinstance(d.get("sessions"),list)' "$STORE_PATH" >/dev/null 2>&1; then
    echo "现有账号文件无法通过 JSON/结构检查；未启动新版服务，也未修改原文件。"
    exit 1
  fi
  BACKUP_DIR="$HOME/Library/Application Support/EnglishJourney/backups"
  mkdir -p "$BACKUP_DIR" || {
    echo "无法创建本机账号备份目录；为保护数据，本次停止。"
    exit 1
  }
  chmod 700 "$HOME/Library/Application Support/EnglishJourney" "$BACKUP_DIR" 2>/dev/null || true
  STORE_HASH="$(shasum -a 256 "$STORE_PATH" | awk '{print $1}')" || exit 1
  BACKUP_FILE="$BACKUP_DIR/users-$(date +%Y%m%d-%H%M%S)-$STORE_HASH.json"
  if [ ! -f "$BACKUP_FILE" ]; then
    BACKUP_TMP="$BACKUP_FILE.tmp"
    cp -p "$STORE_PATH" "$BACKUP_TMP" || {
      rm -f "$BACKUP_TMP"
      echo "账号文件备份失败；新版服务未启动。"
      exit 1
    }
    chmod 600 "$BACKUP_TMP" 2>/dev/null || true
    if ! cmp -s "$STORE_PATH" "$BACKUP_TMP"; then
      rm -f "$BACKUP_TMP"
      echo "账号文件备份校验失败；新版服务未启动。"
      exit 1
    fi
    mv "$BACKUP_TMP" "$BACKUP_FILE" || {
      rm -f "$BACKUP_TMP"
      echo "无法保存账号备份；新版服务未启动。"
      exit 1
    }
  fi
  echo "已验证本机账号备份：$BACKUP_FILE"
else
  echo "当前账号文件尚不存在；本次不会创建或初始化账号。"
fi

# Only stop a listener when its command line proves it belongs to this checkout.
# Never kill an unrelated process merely because it occupies the expected port.
stop_owned_listener() {
  local port="$1" expected_path="$2" expected_marker="$3" pid="" command=""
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
  curl -fsS --max-time 2 http://127.0.0.1:8001/api/health 2>/dev/null |
    "$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("app")=="English Journey" and d.get("api_fingerprint")=="english-journey-api-0.4.8-adaptive-growth-kokoro-v1-recording-proof-v6-reliable-pronunciation-evidence" and d.get("account_store_fingerprint")==sys.argv[1] and "/api/admin/users/{user_id}/gender" in d.get("required_routes", []) and "/api/admin/users/{user_id}/reset-password" in d.get("required_routes", []) and "/api/learning/scenarios/today" in d.get("required_routes", []) else 1)' "$EXPECTED_STORE_FINGERPRINT" >/dev/null 2>&1
}

if ! "$PYTHON" -c "import multipart" >/dev/null 2>&1; then
  echo "正在准备录音上传依赖…"
  "$PYTHON" -m pip install "python-multipart>=0.0.9,<1.0" || exit 1
fi
if [ "${CI:-}" != "true" ] && { [ ! -x "$BACKEND/.local/whisper.cpp/build/bin/whisper-cli" ] || [ ! -s "$BACKEND/.local/whisper.cpp/models/ggml-small.en.bin" ] || [ ! -f "$FRONTEND/.cert/localhost.pem" ]; }; then
  echo "首次准备免费本地语音识别与 HTTPS 安全录音环境…"
  if ! bash "$ROOT/scripts/setup_local_speech.sh"; then
    echo "本地语音/HTTPS 组件准备失败；先继续启动 English Journey 基础界面（HTTP 8000）。语音功能可稍后单独修复。"
  fi
fi
if [ "${CI:-}" != "true" ] && { [ ! -x "$BACKEND/.local/openpronounce-venv/bin/openpronounce" ] || [ ! -f "$BACKEND/.local/openpronounce.ready" ]; }; then
  echo "首次准备本地英语音素发音分析模型（只需下载一次）…"
  if ! bash "$ROOT/scripts/setup_local_pronunciation.sh"; then
    echo "提示：发音分析模型暂未准备成功，语音转写仍可使用；下次启动会再次尝试。"
  fi
fi

if ! health_matches; then
  if lsof -nP -iTCP:8001 -sTCP:LISTEN >/dev/null 2>&1; then
    stop_owned_listener 8001 "$BACKEND" "uvicorn" || exit 1
  fi
  if lsof -nP -iTCP:8001 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "后端内部端口 8001 仍被占用；未启动新版服务。请查看 $LOG_DIR/backend.log"
    exit 1
  fi
  echo "正在启动后端（内部 8001）…"
  cd "$BACKEND" || exit 1
  PYTHONPATH="$BACKEND" "$PYTHON" -m uvicorn app.main:app --host 127.0.0.1 --port 8001 >"$LOG_DIR/backend.log" 2>&1 &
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
  local page frontend_url
  if [ -f "$FRONTEND/.cert/localhost.pem" ] && [ -f "$FRONTEND/.cert/localhost-key.pem" ]; then
    frontend_url="https://127.0.0.1:8000"
    page="$(curl -kfsS --max-time 2 "$frontend_url/" 2>/dev/null)" || return 1
  else
    frontend_url="http://127.0.0.1:8000"
    page="$(curl -fsS --max-time 2 "$frontend_url/" 2>/dev/null)" || return 1
  fi
  [[ "$page" == *"<title>English Journey</title>"* && "$page" == *'src="/src/main.tsx"'* ]] || return 1

  # A matching HTML shell is not enough: an unrelated/stale Vite server can
  # serve the same entry page while proxying API calls to the wrong backend.
  # Verify the backend reached THROUGH Vite's /api proxy is this checkout.
  curl -kfsS --max-time 2 "$frontend_url/api/health" 2>/dev/null |
    "$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("app")=="English Journey" and d.get("api_fingerprint")=="english-journey-api-0.4.8-adaptive-growth-kokoro-v1-recording-proof-v6-reliable-pronunciation-evidence" and d.get("account_store_fingerprint")==sys.argv[1] and "/api/admin/users/{user_id}/gender" in d.get("required_routes", []) and "/api/admin/users/{user_id}/reset-password" in d.get("required_routes", []) and "/api/learning/scenarios/today" in d.get("required_routes", []) else 1)' "$EXPECTED_STORE_FINGERPRINT" >/dev/null 2>&1
}

if ! frontend_matches; then
  if lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
    stop_owned_listener 8000 "$FRONTEND" "vite" || exit 1
  fi
  if lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "入口端口 8000 被其他进程占用；为避免打开错误页面，本次停止。"
    exit 1
  fi
  if [ ! -d "$FRONTEND/node_modules" ]; then
    echo "缺少前端依赖：$FRONTEND/node_modules"
    exit 1
  fi
  echo "正在启动前端入口（8000）…"
  cd "$FRONTEND" || exit 1
  "$FRONTEND/node_modules/.bin/vite" --host 0.0.0.0 --port 8000 --strictPort >"$LOG_DIR/frontend.log" 2>&1 &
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

LAN_IP="$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || true)"
if [ -f "$FRONTEND/.cert/localhost.pem" ]; then
  open -a Safari "https://localhost:8000/"
  echo "English Journey 手机统一入口已就绪（HTTPS 8000），后端仅监听本机 8001。"
  [ -z "$LAN_IP" ] || echo "iPhone 同一 Wi-Fi 访问：https://$LAN_IP:8000/"
  echo "iPhone 首次使用麦克风前，请安装并信任 mkcert 根证书（路径见安装提示）。"
else
  open -a Safari "http://localhost:8000/"
  echo "English Journey 手机统一入口已就绪（HTTP 8000），后端仅监听本机 8001。"
  [ -z "$LAN_IP" ] || echo "iPhone 同一 Wi-Fi 访问：http://$LAN_IP:8000/（HTTP 模式下麦克风录音不可用）"
fi
echo "后端日志：$LOG_DIR/backend.log"
echo "前端日志：$LOG_DIR/frontend.log"
wait
