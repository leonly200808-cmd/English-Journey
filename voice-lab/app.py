from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
OUTPUT_ROOT = ROOT / "试听音频"
KOKORO_MODEL = "mlx-community/Kokoro-82M-bf16"
QWEN_MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-6bit"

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

CHARACTER_PROMPTS = {
    "Emma · 英国年轻女性": (
        "A young adult British woman in her early twenties. "
        "She speaks with a natural contemporary southern British English accent, "
        "bright, warm, friendly and clear, like a real young university student. "
        "Medium pitch, gentle energy, relaxed conversational rhythm and natural intonation. "
        "Mature and authentic, not childish, not theatrical, and not a newsreader."
    ),
    "Leon · 英国年轻男性": (
        "A young adult British man in his early twenties. "
        "He speaks with a natural contemporary southern British English accent, "
        "warm, relaxed, lively and approachable, like a real young university student. "
        "Medium pitch, clear articulation, natural conversational rhythm and expressive intonation. "
        "Mature and authentic, not overly deep, not theatrical, and not a newsreader."
    ),
    "Venus · 英国开朗女同学": (
        "A young adult British woman in her early twenties. "
        "She speaks with a natural contemporary southern British English accent, "
        "bright, cheerful, open-hearted and friendly, with a light, lively conversational energy. "
        "Medium-to-medium-high pitch, clear articulation, warm smiles in the voice, and natural intonation. "
        "She sounds like a real university classmate, not a child, not exaggerated, and not theatrical."
    ),
    "Clara · 英国成熟型高年级女学长": (
        "A British woman in her mid-twenties, a confident final-year university student who is already doing an internship. "
        "She speaks with a natural contemporary southern British English accent, "
        "warm, composed, articulate and quietly self-assured. "
        "Medium to slightly lower pitch, measured but friendly pacing, clear consonants and refined natural intonation. "
        "Mature and approachable, never stern, never seductive, and not a formal newsreader."
    ),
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
    if "memory" in lowered or "out of memory" in lowered:
        return "这次模型可能占用了过多内存。请先关闭其他大型软件，再试一次；如果仍失败，我会换更轻的配置。"
    return "这次生成没有成功。请把下方技术信息发给我，我来定位问题。"


def run_generation(command: list[str], timeout: int = 1800) -> tuple[Path | None, str]:
    try:
        completed = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return None, "生成超过 30 分钟，已自动停止。可以重新尝试。"

    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "没有返回详细错误信息")[-6000:]
        return None, detail

    return None, completed.stdout or ""


def generate_kokoro(voice_code: str, text: str, stamp: str) -> tuple[Path | None, str]:
    output_dir = OUTPUT_ROOT / f"{stamp}-{voice_code}"
    output_dir.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        "-m",
        "mlx_audio.tts.generate",
        "--model",
        KOKORO_MODEL,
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
        completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return None, "生成超过 15 分钟，已自动停止。可以重新尝试。"

    if completed.returncode != 0:
        return None, (completed.stderr or completed.stdout or "没有返回详细错误信息")[-6000:]

    audio_files = sorted(output_dir.glob("*.wav"), key=lambda path: path.stat().st_mtime, reverse=True)
    if not audio_files:
        return None, (completed.stdout or "模型运行结束，但没有找到 WAV 文件。")[-3000:]
    return audio_files[0], ""


def generate_qwen(character: str, instruction: str, text: str, stamp: str) -> tuple[Path | None, str]:
    output = OUTPUT_ROOT / f"{stamp}-{character}.wav"
    command = [
        sys.executable,
        str(ROOT / "generate_qwen_voice.py"),
        "--text",
        text,
        "--instruct",
        instruction,
        "--output",
        str(output),
    ]
    try:
        completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired:
        return None, "生成超过 30 分钟，已自动停止。可以重新尝试。"

    if completed.returncode != 0:
        return None, (completed.stderr or completed.stdout or "没有返回详细错误信息")[-6000:]
    if not output.is_file():
        return None, (completed.stdout or "模型运行结束，但没有找到 WAV 文件。")[-3000:]
    return output, ""


st.set_page_config(
    page_title="English Journey · 角色声音试音室",
    page_icon="🎧",
    layout="centered",
)

st.title("🎧 English Journey")
st.subheader("Emma · Leon · Venus · Clara 角色声音试音室")
st.caption("独立试验工具｜在这台 Mac 本机生成｜不调用付费语音 API")

st.info(
    "这里有两种试听方式：先听轻量模型的固定英式音色，"
    "再试试用文字描述设计 Emma 和 Leon 的专属声音。"
)

engine = st.radio(
    "选择声音模型",
    ["Kokoro · 固定英式音色", "Qwen3 · 设计专属角色声音"],
    horizontal=True,
)

st.markdown("### 试听台词")
text = st.text_area(
    "比较不同声音时，请尽量使用同一段台词",
    value=SAMPLE_TEXT,
    height=150,
)

selected_label = ""
voice_code = ""
character = ""
instruction = ""

if engine.startswith("Kokoro"):
    st.caption("轻量模型，第一次生成时会下载约数百 MB 的模型文件。")
    selected_label = st.selectbox("候选声音", list(BRITISH_VOICES.keys()))
    voice_code, voice_type = BRITISH_VOICES[selected_label]
    st.caption(f"{voice_type} · {voice_code}")
else:
    st.caption(
        "可用文字描述声音特点，不需要真人录音。模型文件约 2.7 GB，"
        "首次生成会下载；M4 16GB 仍需实际测试内存和速度。"
    )
    character = st.selectbox("要设计哪个角色", list(CHARACTER_PROMPTS.keys()))
    instruction = st.text_area(
        "角色声音设定（我已准备好初始版本，可以先不修改）",
        value=CHARACTER_PROMPTS[character],
        height=160,
    )

if st.button("生成并试听", type="primary", use_container_width=True, disabled=not text.strip()):
    stamp = time.strftime("%Y%m%d-%H%M%S")
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    with st.spinner("正在本机生成声音。第一次运行需要下载模型，请耐心等待……"):
        if engine.startswith("Kokoro"):
            audio_path, error = generate_kokoro(voice_code, text.strip(), stamp)
        else:
            audio_path, error = generate_qwen(character, instruction.strip(), text.strip(), stamp)

    if audio_path:
        st.session_state["last_audio_path"] = str(audio_path)
        st.session_state["last_voice_label"] = selected_label or character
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
    "- 听起来像真实的英国校园人物，还是像成熟播音员？\n"
    "- 声音是否自然、亲切，有真实交流的感觉？\n"
    "- 不同角色的声音是否明显区分？\n"
    "- 这个声音适不适合长期陪伴学习？"
)

st.caption(
    "试听结果只是候选。Qwen3 的文字音色设计需要多次生成检查身份稳定性；四位角色的声音都必须试听确认后才可作为正式声音。"
    "听感合适后，还要进一步核实模型、音色资源和音频分发许可。"
)
