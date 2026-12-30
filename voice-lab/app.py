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
    "Emma 候选 · Alice": ("bf_alice", "清晰、自然的英式女声候选"),
    "Emma 候选 · Emma": ("bf_emma", "英式女声候选；名称不代表最终角色"),
    "Emma 候选 · Isabella": ("bf_isabella", "英式女声候选"),
    "Emma 候选 · Lily": ("bf_lily", "英式女声候选"),
    "Leon 候选 · Daniel": ("bm_daniel", "英式男声候选"),
    "Leon 候选 · Fable": ("bm_fable", "英式男声候选"),
    "Leon 候选 · George": ("bm_george", "英式男声候选"),
    "Leon 候选 · Lewis": ("bm_lewis", "英式男声候选"),
}

SAMPLE_TEXT = (
    "Hello! It's lovely to meet you. "
    "Shall we explore Cambridge together today?"
)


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
        return None, "生成时间超过 15 分钟，已停止本次任务。可以稍后重试。"

    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "没有返回详细错误信息")[-5000:]
        return None, detail

    audio_files = sorted(output_dir.glob("*.wav"), key=lambda p: p.stat().st_mtime, reverse=True)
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
st.caption("独立试验工具｜声音在这台 Mac 上生成｜不调用付费语音 API")

st.info(
    "你只需要选择一个声音，按下生成并试听。"
    "第一次生成会下载模型，可能需要几分钟；以后会快一些。"
)

st.markdown("### 第一步：选择要试听的角色声音")
selected_label = st.selectbox("候选声音", list(BRITISH_VOICES.keys()))
voice_code, description = BRITISH_VOICES[selected_label]
st.caption(f"{description} · 声音编号：{voice_code}")

st.markdown("### 第二步：试听同一段英文")
text = st.text_area(
    "试听台词（可以先保持默认）",
    value=SAMPLE_TEXT,
    height=110,
    help="比较不同声音时，尽量使用同一段文字，才公平。",
)

if st.button("生成并试听", type="primary", use_container_width=True, disabled=not text.strip()):
    with st.spinner("正在本机生成声音。第一次运行需要下载模型，请耐心等待……"):
        audio_path, error = generate_audio(voice_code, text.strip())
    if audio_path:
        st.success("生成完成！请听听这个声音是否符合角色。")
        st.audio(str(audio_path), format="audio/wav")
        st.download_button(
            "保存这段试听音频",
            data=audio_path.read_bytes(),
            file_name=audio_path.name,
            mime="audio/wav",
            use_container_width=True,
        )
    else:
        st.error("这次没有成功生成声音。请把下面的错误信息发给我，我来处理。")
        st.code(error)

st.markdown("---")
st.markdown("### 试听时可以留意")
st.write(
    "- 听起来像年轻的英国人，还是像成熟播音员？\n"
    "- 声音是否自然、亲切，有真实交流的感觉？\n"
    "- 有没有明显机械感？\n"
    "- 这个声音适不适合 Emma 或 Leon 长期陪伴学习？"
)

st.caption(
    "第一阶段只试听 Kokoro 的英式预设音色。"
    "它们是候选，不会自动成为正式角色声音。后续模型会经过兼容性和授权检查后再加入。"
)
