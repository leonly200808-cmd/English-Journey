#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
SCRIPT="$ROOT/scripts/start_english_journey.sh"

if [ ! -f "$SCRIPT" ]; then
  echo "找不到官方启动脚本：$SCRIPT"
  echo "请确认 English Journey 项目文件已完整同步。"
  read -r -p "按回车键关闭窗口…"
  exit 1
fi

exec /bin/bash "$SCRIPT"
