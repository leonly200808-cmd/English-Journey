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


def test_vocabulary_review_storage_is_scoped_to_each_account(tmp_path, monkeypatch):
    from app import storage

    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage.append_vocabulary_lookup(701, "coffee", "I'd like a coffee.")
    storage.append_vocabulary_lookup(702, "coffee", "A coffee, please.")
    storage.append_vocabulary_review(701, "coffee", True)
    assert len(storage.list_vocabulary_reviews(701)) == 1
    assert storage.list_vocabulary_reviews(702) == []
