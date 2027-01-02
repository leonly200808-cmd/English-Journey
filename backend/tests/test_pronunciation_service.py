from app import pronunciation_service, skill_practice, speech_service


def test_pronunciation_feedback_explains_high_confidence_phone_errors():
    feedback = pronunciation_service.build_feedback({
        "reliable": True,
        "score": 78.4,
        "differences": {
            "errors": [{
                "word": "three",
                "expected": "θriː",
                "actual": "triː",
                "confidence": 0.88,
                "phones": [{"expected": "θ", "heard": "t", "confidence": 0.91}],
            }]
        },
    })

    assert feedback["available"] is True
    assert feedback["reliable"] is True
    assert feedback["issues"][0]["word"] == "three"
    assert feedback["issues"][0]["expected_phone"] == "θ"
    assert "上下牙齿之间" in feedback["issues"][0]["tip_zh"]


def test_pronunciation_feedback_suppresses_unreliable_scores_and_errors():
    feedback = pronunciation_service.build_feedback({
        "reliable": False,
        "score": 12,
        "reasons": ["audio too noisy"],
        "differences": {"errors": [{"word": "hello", "confidence": 0.99}]},
    })

    assert feedback["reliable"] is False
    assert feedback["score"] is None
    assert feedback["issues"] == []


def test_repeat_practice_exposes_reference_sentence_for_phoneme_assessment():
    texts = skill_practice.expected_speech_texts("pronunciation", "pron-a1-01")
    assert texts
    assert texts[0] == "Hello, Emma."


def test_spoken_response_accepts_punctuation_and_natural_greeting_variant():
    assert skill_practice.evaluate("speaking", "speak-a1-01", "Hi Emma!")["correct"] is True


def test_unreliable_pronunciation_result_never_exposes_a_score_or_guesses():
    result = pronunciation_service.build_feedback({
        "reliable": False,
        "score": 92,
        "reasons": ["not said: hello"],
        "differences": {
            "errors": [{
                "word": "hello",
                "confidence": 0.99,
                "phones": [{"expected": "h", "heard": "f", "confidence": 0.99}],
            }]
        },
    })
    assert result["available"] is True
    assert result["reliable"] is False
    assert result["score"] is None
    assert result["issues"] == []
    assert result["reasons"] == ["not said: hello"]


def test_only_the_two_highest_confidence_word_issues_are_reported():
    result = pronunciation_service.build_feedback({
        "reliable": True,
        "score": 78.6,
        "differences": {
            "errors": [
                {"word": "think", "expected": "θɪŋk", "actual": "sɪŋk", "confidence": 0.91,
                 "phones": [{"expected": "θ", "heard": "s", "confidence": 0.94}]},
                {"word": "very", "expected": "vɛɹi", "actual": "wɛɹi", "confidence": 0.82,
                 "phones": [{"expected": "v", "heard": "w", "confidence": 0.88}]},
                {"word": "little", "expected": "lɪtəl", "actual": "lɪtəl", "confidence": 0.70,
                 "phones": [{"expected": "l", "heard": "l", "confidence": 0.99}]},
            ]
        },
    })
    assert result["score"] == 79
    assert [issue["word"] for issue in result["issues"]] == ["think", "very"]
    assert [issue["confidence"] for issue in result["issues"]] == [0.91, 0.82]
    assert result["issues"][0]["expected_phone"] == "θ"
    assert result["issues"][0]["heard_phone"] == "s"


def test_low_confidence_word_difference_is_not_presented_as_certain_error():
    result = pronunciation_service.build_feedback({
        "reliable": True,
        "score": 81,
        "differences": {
            "errors": [{
                "word": "water", "expected": "wɔtɚ", "actual": "wɑtɚ", "confidence": 0.42,
                "phones": [{"expected": "ɔ", "heard": "ɑ", "confidence": 0.48}],
            }]
        },
    })
    assert result["issues"] == []
    assert "没有发现达到提示阈值" in result["feedback_zh"]


def test_open_ended_speaking_scores_the_words_the_learner_actually_said():
    reference = speech_service._select_pronunciation_reference(
        "I would love a cup of tea.",
        ["Can I have a cup of tea, please?", "I'd like some tea."],
        use_transcript_as_reference=True,
    )
    assert reference is None


def test_speaking_uses_curated_reference_when_a_natural_variant_matches():
    reference = speech_service._select_pronunciation_reference(
        "Hi Emma!",
        ["Hello, Emma.", "hi emma"],
        use_transcript_as_reference=True,
    )
    assert reference == "hi emma"


def test_pronunciation_repeat_keeps_its_fixed_reference_sentence():
    reference = speech_service._select_pronunciation_reference(
        "I said something different.",
        ["Hello, Emma."],
        use_transcript_as_reference=False,
    )
    assert reference == "Hello, Emma."


def test_assessment_uses_local_fast_cli_and_offline_cache_when_warmed(tmp_path, monkeypatch):
    import json
    from types import SimpleNamespace

    cli = tmp_path / "openpronounce"
    cli.write_text("#!/bin/sh\\nexit 0\\n", encoding="utf-8")
    cli.chmod(0o755)
    (tmp_path / "openpronounce.ready").touch()
    audio = tmp_path / "answer.wav"
    audio.write_bytes(b"wav")
    captured = {}

    monkeypatch.setattr(pronunciation_service, "PRONUNCIATION_CLI", cli)
    monkeypatch.setattr(pronunciation_service, "LOCAL_ROOT", tmp_path)
    monkeypatch.setattr(pronunciation_service, "MODEL_CACHE", tmp_path / "models")

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["env"] = kwargs["env"]
        return SimpleNamespace(stdout=json.dumps({
            "reliable": True,
            "score": 80,
            "differences": {"errors": []},
        }))

    monkeypatch.setattr(pronunciation_service.subprocess, "run", fake_run)
    result = pronunciation_service.assess_wav(audio, "Hello, Emma.")

    assert result["available"] is True
    assert result["reliable"] is True
    assert captured["command"][-2:] == ["--fast", "--json"]
    assert captured["env"]["HF_HUB_OFFLINE"] == "1"
    assert captured["env"]["OPENPRONOUNCE_DEVICE"] == "cpu"
    assert captured["env"]["HF_HOME"] == str(tmp_path / "models")


def test_assessment_degrades_gracefully_when_local_engine_is_not_installed(tmp_path, monkeypatch):
    monkeypatch.setattr(
        pronunciation_service,
        "PRONUNCIATION_CLI",
        tmp_path / "missing-openpronounce",
    )
    result = pronunciation_service.assess_wav(tmp_path / "answer.wav", "Hello, Emma.")
    assert result["available"] is False
    assert result["score"] is None
    assert result["issues"] == []
    assert "语音转写仍可使用" in result["feedback_zh"]


def test_open_ended_speaking_does_not_use_asr_transcript_as_its_own_pronunciation_reference():
    reference = speech_service._select_pronunciation_reference(
        "I would love a cup of tea.",
        ["Can I have a cup of tea, please?", "I'd like some tea."],
        use_transcript_as_reference=True,
    )
    assert reference is None


def _mock_local_transcription_pipeline(tmp_path, monkeypatch, transcript):
    from pathlib import Path
    from types import SimpleNamespace
    from app import speech_service

    binary = tmp_path / "whisper-cli"
    model = tmp_path / "model.bin"
    binary.touch()
    model.touch()
    monkeypatch.setattr(speech_service, "_binary_and_model", lambda: (binary, model))

    def fake_run(command, **kwargs):
        if Path(command[0]).name == "ffmpeg":
            Path(command[-1]).write_bytes(b"wav-data")
        else:
            output_base = Path(command[command.index("-of") + 1])
            output_base.with_suffix(".txt").write_text(transcript, encoding="utf-8")
        return SimpleNamespace(stdout="")

    monkeypatch.setattr(speech_service.subprocess, "run", fake_run)


def test_open_speaking_transcription_skips_phoneme_engine_without_a_curated_match(tmp_path, monkeypatch):
    from io import BytesIO
    from starlette.datastructures import UploadFile
    from app import pronunciation_service, speech_service

    _mock_local_transcription_pipeline(tmp_path, monkeypatch, "Would you mind repeating that for me?")
    calls = []
    monkeypatch.setattr(
        pronunciation_service,
        "assess_wav",
        lambda *args: calls.append(args) or {"available": True, "score": 1},
    )
    upload = UploadFile(
        filename="answer.wav",
        file=BytesIO(b"a" * 1024),
        headers={"content-type": "audio/wav"},
    )

    result = speech_service.transcribe_upload(
        upload,
        ["Could you say that again, please?", "Please say that again."],
        use_transcript_as_reference=True,
    )

    assert result["transcript"] == "Would you mind repeating that for me?"
    assert "pronunciation" not in result
    assert calls == []


def test_fixed_repeat_transcription_still_runs_phoneme_engine(tmp_path, monkeypatch):
    from io import BytesIO
    from starlette.datastructures import UploadFile
    from app import pronunciation_service, speech_service

    _mock_local_transcription_pipeline(tmp_path, monkeypatch, "Hello, Emma.")
    calls = []
    expected = {"available": True, "reliable": True, "score": 88, "issues": []}
    monkeypatch.setattr(
        pronunciation_service,
        "assess_wav",
        lambda wav_path, reference: calls.append((wav_path, reference)) or expected,
    )
    upload = UploadFile(
        filename="repeat.wav",
        file=BytesIO(b"a" * 1024),
        headers={"content-type": "audio/wav"},
    )

    result = speech_service.transcribe_upload(
        upload,
        ["Hello, Emma."],
        use_transcript_as_reference=False,
    )

    assert result["pronunciation"] == expected
    assert len(calls) == 1
    assert calls[0][1] == "Hello, Emma."

