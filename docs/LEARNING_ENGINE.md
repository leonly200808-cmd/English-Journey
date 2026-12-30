# Learning Engine Contract

## Product behavior
The learning engine supports a lifelong practical-English journey for Chinese-speaking beginners. A typical daily target is about 60 minutes, but sessions can be shorter. Vocabulary, grammar, listening, speaking, reading, writing, and pronunciation are skill targets inside meaningful scenarios, not seven separate top-level destinations.

## Core learning flow
1. Multi-format placement tasks collect an initial picture of the learner's ability.
2. Deterministic evaluation records observable results and uncertainty.
3. A learning plan selects scenario-based activities and a daily time target.
4. Scenario tasks collect evidence as the learner responds, listens, speaks, reads, writes, and looks up words.
5. Later practice checks whether the original placement was accurate and updates the plan from both assessment and behavior.
6. Growth views summarize history, trends, goals, and demonstrated ability without XP, points, levels, or badges.

## Task engine
The backend task contract currently supports:
- Single choice.
- Multiple choice.
- Fill in the blank.
- Word/sentence ordering.
- Exact-match short response.

Choice IDs are validated against the available options. Text normalization handles case and redundant whitespace for English responses. Correctness is deterministic and testable; the task engine does not ask an AI model to decide whether an answer is correct. More expressive open-ended writing and speech feedback require separate evaluation workflows and must not be falsely represented as deterministic exact-match scoring.

The learner's selected option and its correctness result are separate UI states. The interface must preserve the selected highlight after evaluation. Incorrect feedback may reveal the expected answer only after submission; hints before submission must not disclose it.

## Evidence contract
Evidence is recorded as an observation with an authenticated owner, event type, optional skill, scenario/item references, prompt/response, correctness when deterministic, duration, and timestamp. Evidence is append-oriented; aggregate progress is derived from it.

## Vocabulary lookup
A word lookup:
- Stores the looked-up word and the surrounding sentence/context.
- Increments that learner's lookup frequency for the word.
- Retains phonetic and Chinese meaning when available.
- Creates vocabulary evidence.
- Keeps the item in the review queue as not yet mastered until later review evidence supports a status change.
- Presents an explicit self-check after the learner recalls the meaning; it never silently marks a word mastered.
- Schedules successful reviews at 1 day, 3 days, and 7 days; an unsuccessful review resets the interval to 1 day. Four spaced successful checks are required before the word leaves the active queue.

Lookup records and review lists are always scoped to the authenticated account.

## Feedback
- Keep learner-facing instructions and explanations in clear Chinese.
- Preserve natural English examples and dialogue.
- Do not explain correct answers unnecessarily.
- Focus on no more than two or three high-value corrections at a time.
- Keep spoken guidance synchronized with visible key points when voice support is added.

## AI and voice boundaries
Local AI may later help generate varied explanations, adapt practice, or support conversational feedback. It must not own account permissions, learner data ownership, deterministic task correctness, evidence integrity, or review scheduling. Voice providers remain optional adapters, with local/offline choices preferred.


## Adaptive-plan evidence integrity
- Only the six currently scoreable skills may influence plan ranking: vocabulary, grammar, listening, speaking, reading, and writing.
- Pronunciation repetition completion is a participation event, not pronunciation accuracy; it must never increase an accuracy score, become the weakest/highest-priority skill solely through completion, or displace scoreable evidence.
- Unknown skill labels and evidence without a deterministic boolean correctness value are ignored by ranking instead of being silently counted as speaking.
- The plan uses the latest 30 valid, scoreable observations, not simply the last 30 stored events. This prevents unscored events from hiding useful evidence.
- The pronunciation skill remains visible in the seven-skill mastery summary with an explicit pending-audio-assessment state.
