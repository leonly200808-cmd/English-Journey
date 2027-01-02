"""Local-only English speech transcription powered by whisper.cpp."""
from __future__ import annotations
import os
from pathlib import Path
import subprocess
import tempfile
from fastapi import HTTPException, UploadFile

from . import pronunciation_service

MAX_AUDIO_BYTES = 8 * 1024 * 1024
MAX_AUDIO_SECONDS = 30
BACKEND_ROOT = Path(__file__).resolve().parents[1]

def _binary_and_model() -> tuple[Path, Path]:
    binary = Path(os.getenv("EJ_WHISPER_CLI", BACKEND_ROOT / ".local/whisper.cpp/build/bin/whisper-cli")).expanduser()
    model = Path(os.getenv("EJ_WHISPER_MODEL", BACKEND_ROOT / ".local/whisper.cpp/models/ggml-small.en.bin")).expanduser()
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise HTTPException(status_code=503, detail="本机英语识别组件尚未安装。请先运行 English Journey 的本地语音组件安装。")
    if not model.is_file():
        raise HTTPException(status_code=503, detail="本机英语识别模型尚未准备好。请先完成首次语音组件安装。")
    return binary, model

def _select_pronunciation_reference(
    transcript: str,
    expected_texts: list[str],
    use_transcript_as_reference: bool = False,
) -> str | None:
    import re

    def normalize(value: str) -> str:
        value = value.casefold().replace("’", "'").replace("'", "")
        return " ".join(re.sub(r"[^a-z0-9\s]", " ", value).split())

    normalized_transcript = normalize(transcript)
    for candidate in expected_texts:
        if normalize(candidate) == normalized_transcript:
            return candidate
    # An open-ended response has no trustworthy pronunciation reference unless
    # it matches a curated equivalent. Comparing the transcript to itself would
    # hide mispronounced sounds, so skip phoneme scoring in that case.
    return None if use_transcript_as_reference else expected_texts[0]


def transcribe_upload(
    upload: UploadFile,
    expected_texts: list[str] | None = None,
    *,
    use_transcript_as_reference: bool = False,
) -> dict[str, object]:
    content_type = (upload.content_type or "").lower()
    if not (content_type.startswith("audio/") or content_type in {"application/octet-stream", "video/mp4"}):
        raise HTTPException(status_code=415, detail="录音格式不受支持，请重新录制。")
    binary, model = _binary_and_model()
    suffix = Path(upload.filename or "recording.webm").suffix.lower()
    if suffix not in {".m4a", ".mp4", ".webm", ".ogg", ".wav", ".mp3"}:
        suffix = ".audio"
    with tempfile.TemporaryDirectory(prefix="ej-speech-") as temp_dir:
        root = Path(temp_dir)
        source, converted, output_base = root / f"recording{suffix}", root / "recording.wav", root / "transcript"
        size = 0
        with source.open("wb") as target:
            while True:
                chunk = upload.file.read(64 * 1024)
                if not chunk: break
                size += len(chunk)
                if size > MAX_AUDIO_BYTES:
                    raise HTTPException(status_code=413, detail="录音文件过大，请将单次回答控制在 30 秒以内。")
                target.write(chunk)
        if size < 512:
            raise HTTPException(status_code=422, detail="录音内容太短或为空，请再说一次。")
        try:
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source), "-t", str(MAX_AUDIO_SECONDS), "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(converted)], check=True, capture_output=True, timeout=20)
            result = subprocess.run([str(binary), "-m", str(model), "-f", str(converted), "-l", "en", "-nt", "-np", "-otxt", "-of", str(output_base)], check=True, capture_output=True, text=True, timeout=90)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail="本机缺少 FFmpeg 或 Whisper 组件，请检查本地语音安装。") from exc
        except subprocess.TimeoutExpired as exc:
            raise HTTPException(status_code=504, detail="本次语音识别时间过长，请缩短回答后重试。") from exc
        except subprocess.CalledProcessError as exc:
            raise HTTPException(status_code=503, detail="本机语音识别暂时失败，请稍后重试。") from exc
        text_path = output_base.with_suffix(".txt")
        transcript = text_path.read_text(encoding="utf-8").strip() if text_path.exists() else result.stdout.strip()
        transcript = " ".join(transcript.split())
        if not transcript:
            raise HTTPException(status_code=422, detail="没有识别到清晰的英语语音，请再试一次。")
        response: dict[str, object] = {"transcript": transcript, "engine": "whisper.cpp-small.en-local"}
        if expected_texts:
            reference_text = _select_pronunciation_reference(
                transcript,
                expected_texts,
                use_transcript_as_reference=use_transcript_as_reference,
            )
            if reference_text is not None:
                response["pronunciation"] = pronunciation_service.assess_wav(converted, reference_text)
        return response
