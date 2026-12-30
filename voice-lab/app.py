from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
OUTPUT_ROOT = ROOT / "试听音频"
MODEL_ID = "mlx-community/Kokoro-82M-bf16"

BRITISH_VOICES = {
    "Emma 候选 · Alice": ("bf_alice", "英式女声"),
    "Emma 候选 · Emma": ("bf_emma", "英式女声"),
    "Emma 候选 · Isabella": ("bf_isabella", "英式女声"),
    "Emma 候选 · Lily": ("bf_lily", "英式女声"),
    "Leon 候选 · Daniel": ("bm_daniel", "英式男声"),
    "Leon 候选 · Fable": ("bm_fable", "英式男声"),
    "Leon 候选 · George": ("bm_george", "英式男声"),
    "Leon 候选 · Lewis": ("bm_lewis", "英式男声"),
}

# Kokoro's own voice notes recommend roughly 100-200 tokens for more reliable
# voice comparisons; very short clips can make some presets sound worse.
SAMPLE_TEXT = (
    "Good morning! I'm really glad you're here. The weather is lovely today, "
    "so why don't we take a little walk beside the river? We can cross the old "
    "bridge, find a quiet place near the college gardens, and talk about what "
    "you've been learning. There's no need to hurry. If you don't know a word, "
    "just ask me. We can practise it together, try it in a sentence, and then "
    "use it in a real conversation. Learning a language takes time, but every "
    "small step counts. Shall we get started?"
)


def explain_error(detail: str) -> str:
    lowered = detail.lower()
    if any(word in lowered for word in ("connectionerror", "timeout", "network", "huggingface", "ssl")):
        return (
            "看起来是下载模型或连接网络时遇到问题。请确认 Mac 可以正常访问互联网，"
            "然后再试一次。如果仍然失败，把下方技术信息发给我。"
        )
    if "no module named" in lowered or "modulenotfounderror" in lowered:
        return "有组件没有安装完整。请关闭试音室，再重新双击启动文件，让它自动检查安装。"
    if "voice" in lowered and ("not found" in lowered or "unknown" in lowered):
        return "模型没有找到这个候选音色。我会核对模型版本和音色清单，再修复候选列表。"
    return "这次生成没有成功。请把下方技术信息发给我，我来定位问题。"


def generate_audio(voice_code: str, text: str) -> tuple[Path | None, str]:
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    output_dir = OUTPUT_ROOT / f"{stamp}-{voice_code}"
    output_dir.mkdir(parents=True, exist_ok=True)

    command = [
        sys.executable,
        "-m",
        "mlx_audio.tts.generate",
        "--model",
        MODEL_ID,
        "--text",
        text,
        "--voice",
        voice_code,
        "--lang_code",
        "b",
        "--output_path",
        str(output_dir),
        "--file_prefix",
        f"{voice_code}_{stamp}",
        "--join_audio",
    ]

    try:
        completed = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=900,
        )
    except subprocess.TimeoutExpired:
        return None, "生成超过 15 分钟，已自动停止。可以重新尝试。"

    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "没有返回详细错误信息")[-6000:]
        return None, detail

    audio_files = sorted(
        output_dir.glob("*.wav"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    if not audio_files:
        detail = (completed.stdout or completed.stderr or "模型运行结束，但没有找到 WAV 文件。")[-3000:]
        return None, detail

    return audio_files[0], ""


st.set_page_config(
    page_title="English Journey · 角色声音试音室",
    page_icon="🎧",
    layout="centered",
)

st.title("🎧 English Journey")
st.subheader("Emma & Leon · 角色声音试音室")
st.caption("独立试验工具｜在这台 Mac 本机生成｜不调用付费语音 API")

st.info(
    "你只需要选一个候选声音，按下生成并试听。"
    "第一次生成会下载声音模型，可能需要等待一会儿。"
)

st.markdown("### 选择角色声音")
selected_label = st.selectbox("候选声音", list(BRITISH_VOICES.keys()))
voice_code, voice_type = BRITISH_VOICES[selected_label]
st.caption(f"{voice_type} · 候选编号：{voice_code}")

st.markdown("### 试听台词")
text = st.text_area(
    "所有候选尽量使用同一段台词，方便公平比较",
    value=SAMPLE_TEXT,
    height=100,
)

if st.button("生成并试听", type="primary", use_container_width=True, disabled=not text.strip()):
    with st.spinner("正在本机生成声音。第一次运行需要下载模型，请耐心等待……"):
        audio_path, error = generate_audio(voice_code, text.strip())

    if audio_path:
        st.session_state["last_audio_path"] = str(audio_path)
        st.session_state["last_voice_label"] = selected_label
        st.session_state.pop("last_error", None)
    else:
        st.session_state["last_error"] = error
        st.session_state.pop("last_audio_path", None)

if st.session_state.get("last_audio_path"):
    last_path = Path(st.session_state["last_audio_path"])
    if last_path.is_file():
        st.success(f"生成完成：{st.session_state.get('last_voice_label', '候选声音')}")
        st.audio(str(last_path), format="audio/wav")
        st.download_button(
            "保存这段试听音频",
            data=last_path.read_bytes(),
            file_name=last_path.name,
            mime="audio/wav",
            use_container_width=True,
        )

if st.session_state.get("last_error"):
    error = st.session_state["last_error"]
    st.error(explain_error(error))
    with st.expander("查看技术信息（需要我帮忙时再打开）"):
        st.code(error)

st.markdown("---")
st.markdown("### 听的时候留意")
st.write(
    "- 听起来像年轻的英国人，还是像成熟播音员？\n"
    "- 声音是否自然、亲切，有真实交流的感觉？\n"
    "- 有没有明显机械感？\n"
    "- 这个声音适不适合 Emma 或 Leon 长期陪伴学习？"
)

st.caption(
    "第一轮试听 Kokoro 的英式预设音色。候选名称不代表最终角色声音。"
    "听感合适后，还要进一步检查长期使用和分发许可。"
)
