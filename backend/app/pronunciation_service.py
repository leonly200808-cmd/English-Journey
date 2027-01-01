"""Local phoneme-level pronunciation assessment through the OpenPronounce CLI.

The upstream engine is installed in an isolated local virtual environment and
runs as a separate process. Audio is passed only as a local temporary WAV file.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
LOCAL_ROOT = BACKEND_ROOT / ".local"
PRONUNCIATION_PYTHON = LOCAL_ROOT / "openpronounce-venv" / "bin" / "python"
PRONUNCIATION_CLI = LOCAL_ROOT / "openpronounce-venv" / "bin" / "openpronounce"
MODEL_CACHE = LOCAL_ROOT / "openpronounce-hf"
PHONE_MODEL_ID = "OpenPronounce/wav2vec2-base-phones-en"
MIN_WORD_CONFIDENCE = 0.65
MAX_REPORTED_WORDS = 2


def _phone_tip(expected: str, heard: str) -> str:
    expected = (expected or "").strip().lower()
    heard = (heard or "").strip().lower()
    if expected in {"θ"}:
        return "发 /θ/ 时，把舌尖轻轻放在上下牙齿之间，让气流通过；不要把它发成 /t/ 或 /s/。"
    if expected in {"ð"}:
        return "发 /ð/ 时，舌尖轻触上下牙齿之间，同时让声带振动；不要直接发成 /d/。"
    if expected in {"r", "ɹ"}:
        return "发英语 /r/ 时，舌尖不要顶住上颚，舌身稍向后收，嘴唇略微收圆，再平稳带出声音。"
    if expected == "l":
        return "发 /l/ 时，让舌尖轻触上排门牙后方的齿龈，再让声音通过舌头两侧。"
    if expected == "v":
        return "发 /v/ 时，用上门牙轻触下嘴唇，并让声带振动；不要只做嘴唇圆合。"
    if expected == "w":
        return "发 /w/ 时，先把嘴唇收圆，再迅速滑向后面的元音；不要让上门牙碰到下嘴唇。"
    if expected in {"ɪ", "i", "iː"}:
        return "注意 /ɪ/ 和 /iː/ 的区别：/ɪ/ 更短、更放松；/iː/ 舌位更高、声音更紧，通常也更长。"
    if expected in {"æ"}:
        return "发 /æ/ 时，下巴要比 /e/ 张得更开，舌头靠前、位置较低；不要把它收得太扁。"
    if expected in {"ʊ", "u", "uː"}:
        return "注意 /ʊ/ 和 /uː/：/ʊ/ 短而放松，/uː/ 更长、嘴唇更圆，舌身也更靠后。"
    if expected == "ŋ":
        return "发 /ŋ/ 时，用舌后部抵住软腭，让声音从鼻腔出来；不要在后面额外加一个清晰的 /g/。"
    if expected in {"p", "t", "k"}:
        return f"这个位置需要清辅音 /{expected}/。先轻柔地完成闭塞，再释放气流；不要把它读得过重。"
    if not heard:
        return f"目标音是 /{expected}/。先单独慢慢练这个音，再放回单词里。"
    return f"目标音是 /{expected}/，模型听到的更接近 /{heard}/。先放慢速度，单独练习目标音，再连读整个单词。"


def build_feedback(result: dict[str, Any]) -> dict[str, Any]:
    reliable = bool(result.get("reliable", False))
    reasons = [str(reason) for reason in result.get("reasons", []) if reason]
    if not reliable:
        return {
            "available": True,
            "reliable": False,
            "score": None,
            "issues": [],
            "feedback_zh": "这次录音暂时不足以作出可靠的发音判断。请在安静环境中靠近麦克风，再完整说一遍。",
            "reasons": reasons,
        }

    differences = result.get("differences") or {}
    raw_errors = differences.get("errors") or []
    issues: list[dict[str, Any]] = []
    # OpenPronounce's word confidence is the estimated probability that human raters
    # would reject the word, not ASR certainty. Surface the strongest candidates first.
    ranked_errors = sorted(raw_errors, key=lambda error: float(error.get("confidence") or 0), reverse=True)
    for error in ranked_errors:
        confidence = float(error.get("confidence") or 0)
        if confidence < MIN_WORD_CONFIDENCE:
            continue
        phones = error.get("phones") or []
        phone = max(phones, key=lambda item: float(item.get("confidence") or 0), default={})
        expected = str(phone.get("expected") or error.get("expected") or "")
        heard = str(phone.get("heard") or error.get("actual") or "")
        word = str(error.get("word") or "")
        missing = bool(error.get("missing"))
        issues.append({
            "word": word,
            "expected": str(error.get("expected") or ""),
            "actual": str(error.get("actual") or ""),
            "expected_phone": expected,
            "heard_phone": heard,
            "confidence": round(confidence, 2),
            "missing": missing,
            "tip_zh": "这次没有完整听到这个词。请先把整词说清楚，再练习其中的发音。" if missing else _phone_tip(expected, heard),
        })
        if len(issues) >= MAX_REPORTED_WORDS:
            break

    score_value = result.get("score")
    try:
        score = round(float(score_value)) if score_value is not None else None
    except (TypeError, ValueError):
        score = None

    if issues:
        feedback = "我发现了值得优先练习的发音位置。我们先改这 " + str(len(issues)) + " 处，不用一次纠正所有问题。"
    else:
        feedback = "这次没有发现达到提示阈值的明确发音问题。继续保持清晰、自然的表达；这不代表每个音都绝对标准。"

    return {
        "available": True,
        "reliable": True,
        "score": score,
        "issues": issues,
        "feedback_zh": feedback,
        "reasons": [],
    }


def assess_wav(wav_path: Path, expected_text: str) -> dict[str, Any]:
    if not PRONUNCIATION_CLI.is_file() or not os.access(PRONUNCIATION_CLI, os.X_OK):
        return {
            "available": False,
            "reliable": False,
            "score": None,
            "issues": [],
            "feedback_zh": "本机发音分析组件尚未准备好。语音转写仍可使用；完成本地发音模型安装后即可进行音素分析。",
        }

    env = os.environ.copy()
    env.update({
        "HF_HOME": str(MODEL_CACHE),
        "OPENPRONOUNCE_DEVICE": "cpu",
        "OPENPRONOUNCE_PHONEME_MODEL": PHONE_MODEL_ID,
        "HF_HUB_DISABLE_TELEMETRY": "1",
        "OMP_NUM_THREADS": "4",
        "MKL_NUM_THREADS": "4",
        "TOKENIZERS_PARALLELISM": "false",
    })
    if (LOCAL_ROOT / "openpronounce.ready").is_file():
        env["HF_HUB_OFFLINE"] = "1"

    try:
        completed = subprocess.run(
            [str(PRONUNCIATION_CLI), str(wav_path), expected_text, "--fast", "--json"],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
        )
        raw = json.loads(completed.stdout)
        return build_feedback(raw)
    except subprocess.TimeoutExpired:
        message = "发音分析耗时较长，本次先保留语音转写结果。你可以稍后再试。"
    except (subprocess.CalledProcessError, json.JSONDecodeError, OSError, ValueError):
        message = "本机发音分析暂时没有完成，本次先保留语音转写结果。请稍后重试。"

    return {
        "available": False,
        "reliable": False,
        "score": None,
        "issues": [],
        "feedback_zh": message,
    }
