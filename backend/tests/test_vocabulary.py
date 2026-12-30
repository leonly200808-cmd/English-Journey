from __future__ import annotations

from app import vocabulary


def test_campus_scenario_vocabulary_has_british_phonetics_and_chinese_meanings():
    for word in ("society", "photography", "membership", "internship", "placement", "deadline", "cv"):
        result = vocabulary.lookup(word)
        assert result["phonetic"].startswith("/")
        assert result["meaning"]
        assert result["meaning"] != "这个词暂未收录，之后会补充词义。"


def test_offline_dictionary_lookup_is_case_insensitive():
    assert vocabulary.lookup("Wednesday") == vocabulary.lookup("wednesday")
    assert vocabulary.lookup("CV") == vocabulary.lookup("cv")
