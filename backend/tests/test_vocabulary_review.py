from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app import vocabulary_review


NOW = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)


def _lookup(word="coffee", days_ago=20):
    return [{"word": word, "context": "I'd like a coffee, please.", "created_at": (NOW - timedelta(days=days_ago)).isoformat()}]


def _review(word, days_ago, correct=True):
    return {"word": word, "correct": correct, "created_at": (NOW - timedelta(days=days_ago)).isoformat()}


def test_new_lookup_enters_review_queue_immediately_and_is_not_mastered():
    queue = vocabulary_review.build_queue(_lookup(), [], now=NOW)
    assert queue["total_words"] == 1 and queue["due_words"] == 1
    item = queue["items"][0]
    assert item["is_mastered"] is False and item["correct_streak"] == 0 and item["due"] is True


def test_review_schedule_expands_after_successful_reviews():
    one = vocabulary_review.word_state(_lookup(), [_review("coffee", 2)], now=NOW)
    two = vocabulary_review.word_state(_lookup(), [_review("coffee", 5), _review("coffee", 4)], now=NOW)
    three = vocabulary_review.word_state(_lookup(), [_review("coffee", 11), _review("coffee", 10), _review("coffee", 7)], now=NOW)
    four = vocabulary_review.word_state(_lookup(), [_review("coffee", 18), _review("coffee", 17), _review("coffee", 14), _review("coffee", 7)], now=NOW)
    assert one["next_review_at"] == (NOW - timedelta(days=1)).isoformat()
    assert two["next_review_at"] == (NOW - timedelta(days=1)).isoformat()
    assert three["is_mastered"] is False and three["due"] is True
    assert three["next_review_at"] == NOW.isoformat()
    assert four["is_mastered"] is True


def test_failed_review_resets_success_streak_and_keeps_word_in_queue():
    item = vocabulary_review.word_state(_lookup(), [_review("coffee", 5), _review("coffee", 4), _review("coffee", 2, False)], now=NOW)
    assert item["correct_streak"] == 0 and item["is_mastered"] is False and item["due"] is True
    assert item["next_review_at"] == (NOW - timedelta(days=1)).isoformat()


def test_future_due_date_keeps_word_scheduled_but_not_due_yet():
    item = vocabulary_review.word_state(_lookup(), [_review("coffee", 0)], now=NOW)
    assert item["due"] is False
    assert item["next_review_at"] == (NOW + timedelta(days=1)).isoformat()


def test_queue_groups_words_and_hides_only_mastered_words():
    lookups = _lookup() + [{"word": "coffee", "context": "Coffee, please.", "created_at": (NOW - timedelta(days=19)).isoformat()}] + _lookup("tea")
    reviews = [_review("coffee", 18), _review("coffee", 17), _review("coffee", 14), _review("coffee", 7)]
    queue = vocabulary_review.build_queue(lookups, reviews, now=NOW)
    assert queue["total_words"] == 1 and queue["mastered_words"] == 1
    assert queue["items"][0]["word"] == "tea"


def test_new_lookup_reopens_a_previously_mastered_word():
    lookups = _lookup(days_ago=30) + _lookup(days_ago=0)
    reviews = [_review("coffee", 28), _review("coffee", 27), _review("coffee", 24), _review("coffee", 17)]
    item = vocabulary_review.word_state(lookups, reviews, now=NOW)
    assert item["is_mastered"] is False and item["correct_streak"] == 0
    assert item["due"] is True and item["review_attempts"] == 4
