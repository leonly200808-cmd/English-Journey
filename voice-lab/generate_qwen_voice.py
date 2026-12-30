from __future__ import annotations

import argparse
from pathlib import Path

MODEL_ID = "mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-6bit"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    parser.add_argument("--instruct", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    from mlx_audio.sts import save_audio
    from mlx_audio.tts.utils import load_model

    model = load_model(MODEL_ID)
    results = list(
        model.generate_voice_design(
            text=args.text,
            language="English",
            instruct=args.instruct,
        )
    )
    if not results:
        raise RuntimeError("VoiceDesign 模型没有返回音频结果。")

    result = results[0]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    save_audio(result.audio, str(output), sample_rate=result.sample_rate)
    print(f"Saved: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
