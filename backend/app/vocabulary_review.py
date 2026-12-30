"""Deterministic, account-agnostic spaced vocabulary review scheduling."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def word_state(lookups: list[dict[str, Any]], reviews: list[dict[str, Any]], now: datetime | None = None) -> dict[str, Any]:
    if not lookups:
        raise ValueError("A review word must have at least one lookup.")
    current = now or datetime.now(timezone.utc)
    word = lookups[-1]["word"]
    history = sorted((item for item in reviews if item.get("word") == word), key=lambda item: item["created_at"])
    latest_lookup_at = max((_parse_time(item["created_at"]) for item in lookups if item.get("created_at")), default=None)
    active_history = [item for item in history if latest_lookup_at is None or _parse_time(item["created_at"]) >= latest_lookup_at]
    streak = 0
    for item in reversed(active_history):
        if item.get("correct") is True:
            streak += 1
        else:
            break
    mastered = streak >= 4
    latest = active_history[-1] if active_history else None
    next_review_at = None
    due = True
    if latest:
        interval_days = 1 if streak <= 1 else 3 if streak == 2 else 7
        due_at = _parse_time(latest["created_at"]) + timedelta(days=interval_days)
        next_review_at = due_at.isoformat()
        due = due_at <= current
    contexts = []
    for item in lookups:
        context = item.get("context", "")
        if context and context not in contexts:
            contexts.append(context)
    return {"word": word, "lookup_count": len(lookups), "contexts": contexts,
            "review_attempts": len(history), "correct_streak": streak,
            "is_mastered": mastered, "due": due and not mastered, "next_review_at": next_review_at}


def build_queue(lookups: list[dict[str, Any]], reviews: list[dict[str, Any]], now: datetime | None = None) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in lookups:
        grouped.setdefault(item["word"], []).append(item)
    mastered = 0
    items = []
    for word_lookups in grouped.values():
        state = word_state(word_lookups, reviews, now)
        if state["is_mastered"]:
            mastered += 1
        else:
            items.append(state)
    items.sort(key=lambda item: (not item["due"], -item["lookup_count"], item["word"]))
    return {"total_words": len(items), "due_words": sum(item["due"] for item in items),
            "mastered_words": mastered, "total_lookups": len(lookups), "items": items}
