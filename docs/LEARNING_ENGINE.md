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
- Exact-match short response.\n- Open spoken-response task: the browser speech-recognition interface can provide a transcript for a learner's spoken answer; the learner can review and correct the transcript before submission. The current evaluator accepts a small set of authored phrase variants only.

Choice IDs are validated against the available options. Text normalization handles case and redundant whitespace for English responses. Correctness is deterministic and testable; the task engine does not ask an AI model to decide whether an answer is correct. More expressive open-ended writing and speech feedback require separate evaluation workflows and must not be falsely represented as deterministic exact-match scoring. Browser speech recognition support and processing location vary by browser and operating system; this first pilot is not guaranteed to work offline. Transcript matching is not semantic conversation understanding or phoneme-level pronunciation assessment.

The learner's selected option and its correctness result are separate UI states. The interface must preserve the selected highlight after evaluation. Incorrect feedback may reveal the expected answer only after submission; hints before submission must not disclose it.

## Evidence contract
Evidence is recorded as an observation with an authenticated owner, event type, optional skill, scenario/item references, prompt/response, correctness when deterministic, duration, and timestamp. Evidence is append-oriented; aggregate progress is derived from it.

## Real study time and adaptive planning
- Count learning time only while a learner is completing a placement diagnosis, has an active lesson, or has opened a focused practice task in a visible foreground tab.
- Send periodic heartbeats; pause when the tab is hidden, the learner leaves the learning/practice view, or no interaction has occurred for three minutes.
- Cap elapsed time credited by a missed heartbeat so a closed or suspended browser cannot accumulate unlimited idle time.
- Keep time sessions scoped to the authenticated learner. The Growth API groups dates using the learner's local timezone offset.
- The daily plan combines the initial skill diagnosis, recent verified evidence (with gradual recency decay), due vocabulary reviews, and actual study minutes. Uncertain or unscored answers do not affect the priority calculation.
- The plan shows the remaining daily time, not a fresh full target on every visit. Once the learner has reached the goal, the system does not assign another full session that day.
- Default scene selection ranks unfinished scenes against the current focus skill and priority skills, then uses scene history to reduce repetitive recommendations. Explicitly selected scenes remain available.
- Diagnostic sessions are counted alongside lesson and focused-practice sessions; background time, hidden tabs, and idle periods remain excluded.
- Weekly skill points require at least three verified observations in that week. Only compare consecutive weeks that both meet the threshold; if a week is missing or sparse, show that evidence is insufficient rather than inferring improvement or decline.

## Vocabulary lookup
A word lookup:
- Stores the looked-up word and the surrounding sentence/context.
- Increments that learner's lookup frequency for the word.
- Retains phonetic and Chinese meaning when available.
- Creates vocabulary evidence.
- Keeps the item in the review queue as not yet mastered until later review evidence supports a status change.

Vocabulary review uses a persistent, learner-scoped spaced-repetition schedule:
- A new lookup is due immediately; repeated lookups increase its review priority but do not mark it mastered.
- "还不熟" resets the interval and schedules another attempt in about ten minutes.
- "记住了" advances a conservative interval ladder of 1, 3, 7, 14, then up to 60 days.
- Three successful scheduled retrievals move the item to a stable state; it can still be looked up and reviewed again.
- Only due words appear in the active queue. Upcoming review time and total vocabulary counts remain available in the API.
- Existing lookup-only records are initialized into the new schedule without losing their original contexts or lookup counts.

Lookup records and review lists are always scoped to the authenticated account.

## Feedback
- Keep learner-facing instructions and explanations in clear Chinese.
- Preserve natural English examples and dialogue.
- Do not explain correct answers unnecessarily.
- Focus on no more than two or three high-value corrections at a time.
- Keep spoken guidance synchronized with visible key points when voice support is added.

## Local character voice engine

- Prefer the local Kokoro ONNX neural speech engine when its model files are installed; no dialogue text or audio is sent to a paid cloud voice provider.
- Character identity remains distinct, while speaking pace adapts to the learner's assessed level: slower for pre-A1/A1, moderately paced for A2, and closer to natural speed as proficiency increases. The character's own base pace and delivery profile remain separate from this learner-level adjustment.
- Map four stable British English voices: Leon `bm_lewis`, Emma `bf_emma`, Venus `bf_isabella`, Clara `bf_alice`. Clara's delivery is deliberately mature, cool, restrained, and slightly aloof; the current local voice profile approximates this through its selected voice and slower pace, and must not be described as a fully controllable emotional voice clone.
- Device speech synthesis remains a fallback only when the local model is unavailable. Do not describe system TTS as the finished neural voice engine.
- Model binaries live under `backend/.local/tts/`, are installed once by the local setup script, and must never be committed to Git.

## AI and voice boundaries
Local AI may later help generate varied explanations, adapt practice, or support conversational feedback. It must not own account permissions, learner data ownership, deterministic task correctness, evidence integrity, or review scheduling. Voice providers remain optional adapters, with local/offline choices preferred.
