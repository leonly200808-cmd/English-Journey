#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOCAL="$ROOT/backend/.local"
WHISPER="$LOCAL/whisper.cpp"
FRONTEND="$ROOT/frontend"
if ! command -v brew >/dev/null 2>&1; then echo "需要先安装 Homebrew，才能自动准备免费本地语音组件。"; exit 1; fi
for tool in git cmake mkcert; do command -v "$tool" >/dev/null 2>&1 || brew install "$tool"; done
command -v ffmpeg >/dev/null 2>&1 || brew install ffmpeg
mkdir -p "$LOCAL" "$FRONTEND/.cert"
if [ ! -d "$WHISPER/.git" ]; then git clone --depth 1 https://github.com/ggml-org/whisper.cpp.git "$WHISPER"; fi
cmake -S "$WHISPER" -B "$WHISPER/build" -DCMAKE_BUILD_TYPE=Release -DGGML_METAL=ON
cmake --build "$WHISPER/build" --config Release -j"$(sysctl -n hw.ncpu)"
if [ ! -f "$WHISPER/models/ggml-small.en.bin" ]; then sh "$WHISPER/models/download-ggml-model.sh" small.en; fi
mkcert -install
mkdir -p "$HOME/Desktop"
cp "$(mkcert -CAROOT)/rootCA.pem" "$HOME/Desktop/EnglishJourney-RootCA.pem"
chmod 644 "$HOME/Desktop/EnglishJourney-RootCA.pem"
LAN_IP="$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || true)"
NAMES=(localhost 127.0.0.1 ::1)
[ -z "$LAN_IP" ] || NAMES+=("$LAN_IP")
mkcert -cert-file "$FRONTEND/.cert/localhost.pem" -key-file "$FRONTEND/.cert/localhost-key.pem" "${NAMES[@]}"
test -x "$WHISPER/build/bin/whisper-cli"
test -s "$WHISPER/models/ggml-small.en.bin"
echo "本地语音组件与 HTTPS 证书已准备好。"
echo "iPhone 首次信任证书时，需要安装并信任此根证书：$HOME/Desktop/EnglishJourney-RootCA.pem"
if ! bash "$ROOT/scripts/setup_local_pronunciation.sh"; then
  echo "提示：本地发音分析组件暂未安装成功，语音转写仍可使用；下次启动会再次尝试。"
fi
