#!/bin/bash
ROOT="$(cd "$(dirname "$0")" && pwd)"
SCRIPT="$ROOT/scripts/start_english_journey.sh"

if [ ! -f "$SCRIPT" ]; then
  echo "找不到官方启动脚本：$SCRIPT"
  echo "请确认 English Journey 项目文件已完整同步。"
  read -r -p "按回车键关闭窗口…"
  exit 1
fi

echo "正在启动 English Journey…"
/bin/bash "$SCRIPT"
STATUS=$?

echo
if [ "$STATUS" -eq 0 ]; then
  echo "启动脚本已结束（状态码 0）。"
else
  echo "启动失败，退出状态码：$STATUS"
  echo "请把本窗口从上到下的完整内容截图发给 ChatGPT。"
fi
read -r -p "按回车键关闭窗口…"
exit "$STATUS"
