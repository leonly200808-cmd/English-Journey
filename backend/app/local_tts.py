"""Optional fully local Kokoro neural TTS for the four campus characters.

Model files are installed separately under backend/.local/tts and never committed.
"""
from __future__ import annotations

import hashlib
import io
import os
import threading
import wave
from collections import OrderedDict
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
VOICE_PROFILES: dict[str, dict[str, Any]] = {
    # All voices use British English; their pace and voice identity are distinct.
    "leon": {"voice": "bm_lewis", "speed": 0.98, "lang": "en-gb", "label_zh": "温暖自然、清晰亲和，略有活力"},
    "emma": {"voice": "bf_emma", "speed": 1.00, "lang": "en-gb", "label_zh": "明亮亲切、温柔活泼、耐心"},
    "venus": {"voice": "bf_isabella", "speed": 1.06, "lang": "en-gb", "label_zh": "自信轻快、有鲜明个性"},
    "clara": {"voice": "bf_alice", "speed": 0.93, "lang": "en-gb", "label_zh": "成熟冷艳、性感克制、从容清晰，略带高冷疏离感"},
}
_LOCK = threading.RLock()
_ENGINE: Any = None
_AUDIO_CACHE: OrderedDict[str, bytes] = OrderedDict()
_MAX_AUDIO_CACHE_ITEMS = 128


def _model_paths() -> tuple[Path, Path]:
    root = Path(os.getenv("EJ_KOKORO_DIR", BACKEND_ROOT / ".local" / "tts")).expanduser()
    model = Path(os.getenv("EJ_KOKORO_MODEL", root / "kokoro-v1.0.int8.onnx")).expanduser()
    voices = Path(os.getenv("EJ_KOKORO_VOICES", root / "voices-v1.0.bin")).expanduser()
    return model, voices


def engine_status() -> dict[str, Any]:
    model, voices = _model_paths()
    try:
        import kokoro_onnx  # noqa: F401
        package_ready = True
    except Exception:
        package_ready = False
    ready = package_ready and model.is_file() and voices.is_file()
    return {
        "engine": "kokoro-onnx-local" if ready else "device-fallback",
        "ready": ready,
        "local_only": True,
        "characters": {
            key: {"label_zh": value["label_zh"], "voice_id": value["voice"]}
            for key, value in VOICE_PROFILES.items()
        },
        "message_zh": "四位角色使用本机 Kokoro 神经语音。" if ready else "本机神经语音尚未安装完整；当前可使用设备离线语音，安装模型后自动切换。",
    }


def _get_engine() -> Any:
    global _ENGINE
    with _LOCK:
        if _ENGINE is None:
            model, voices = _model_paths()
            if not model.is_file() or not voices.is_file():
                raise RuntimeError("本机 Kokoro 模型文件尚未安装")
            try:
                from kokoro_onnx import Kokoro
            except Exception as exc:
                raise RuntimeError("本机 Kokoro 运行组件无法加载") from exc
            _ENGINE = Kokoro(str(model), str(voices))
        return _ENGINE


def synthesize_wav(text: str, character: str) -> bytes:
    cleaned = " ".join(text.split())
    if not cleaned or len(cleaned) > 400:
        raise ValueError("朗读文本不能为空，且不能超过 400 个字符")
    if character not in VOICE_PROFILES:
        raise ValueError("没有找到对应的人物声音")
    cache_key = hashlib.sha256((character + "\\0" + cleaned).encode("utf-8")).hexdigest()
    with _LOCK:
        cached = _AUDIO_CACHE.get(cache_key)
        if cached is not None:
            _AUDIO_CACHE.move_to_end(cache_key)
            return cached
        profile = VOICE_PROFILES[character]
        try:
            engine = _get_engine()
            samples, sample_rate = engine.create(
                cleaned,
                voice=profile["voice"],
                speed=profile["speed"],
                lang=profile["lang"],
            )
            import numpy as np
            pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
            output = io.BytesIO()
            with wave.open(output, "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(int(sample_rate))
                wav.writeframes(pcm.tobytes())
            result = output.getvalue()
        except Exception as exc:
            raise RuntimeError("本机人物语音暂时无法生成，请检查 Kokoro 模型安装。") from exc
        _AUDIO_CACHE[cache_key] = result
        if len(_AUDIO_CACHE) > _MAX_AUDIO_CACHE_ITEMS:
            _AUDIO_CACHE.popitem(last=False)
        return result
