# Product Requirements

## Purpose
English Journey helps Chinese-speaking beginners build practical, lasting English communication ability. It is a long-term learning companion, not a fixed one-year course.

## Core principles
1. Real communication comes before test-taking.
2. Learning tasks and expected answers use English; beginner-facing navigation, instructions, and explanations use clear Chinese.
3. Seven capabilities are developed through meaningful scenarios: vocabulary, grammar, listening, speaking, reading, writing, and pronunciation.
4. The learner's level and plan are evidence-based and continuously recalibrated.
5. Privacy and local-first operation are default constraints.
6. Feedback is concise, supportive, and actionable.

## Learner account foundation — first milestone
- Public registration creates regular learner accounts only; role and administrator flags are never accepted from clients.
- Three account roles: Leon super administrator (`super_admin`), second-level administrator (`admin`), and learner (`learner`).
- Only Leon can create learner accounts or second-level administrators, and only Leon can delete second-level administrators.
- Leon and second-level administrators can reset learner passwords; second-level administrators cannot create accounts, delete accounts, or change administrator permissions.
- The reserved username `Leon` is case-insensitively unavailable to all other accounts.
- Login, logout, secure password hashing, and server-managed sessions.
- Leon is the reserved highest-privilege administrator, provisioned only by a one-time local script.
- Learner profile is created automatically with each registration. Profile read/update APIs are scoped to the authenticated user; client-supplied owner IDs are never trusted.
- Real-world gender is selected once during first account setup after registration/login. The user must confirm the warning before saving; each account can select it only once, and it cannot be edited or reset afterward. The backend enforces this rule.
- Story-character preference is separate from real-world gender and remains changeable in settings. Male-character choice maps Leon protagonist + Emma teacher; female-character choice maps Emma protagonist + Leon teacher.
- Registration, login, and logout.
- Secure password hashing; never store plaintext passwords.
- Server-managed sessions with secure cookie settings.
- Learner profile, including optional gender selection (男 / 女).
- Learning records scoped to the authenticated user.
- Server-side authorization checks for every learner-owned resource.
- Extension points for profile images, preferences, password recovery, and user-controlled backup.
- No real learner data or secrets in Git.

## First-launch character choice and opening sequence
- On first launch, before entering the main app, present a clear choice between the male-character experience and the female-character experience.
- This is a character/presentation preference for the learning experience; do not silently treat it as a verified statement about the learner's real-world gender.
- If the learner chooses the male-character experience: Leon is the protagonist of the opening animation, discovering the ink-wash painting hanging on the Chinese totem at Tiananmen; Emma becomes the default English teacher inside the app.
- If the learner chooses the female-character experience: Emma is the protagonist of the opening animation, discovering the same ink-wash painting hanging on the Chinese totem at Tiananmen; Leon becomes the default English teacher inside the app.
- The protagonist and teacher are intentionally complementary: male-character choice means Leon protagonist + Emma teacher; female-character choice means Emma protagonist + Leon teacher.
- Persist the choice in the learner's profile/preferences so it remains consistent on later launches and can be changed in settings. Do not ask again after the initial choice unless the learner chooses to change it.
- Keep both characters' established visual identities consistent with the approved master key visual. Do not generate substitute character designs or search for replacement character imagery. Only use or derive assets from the user's approved master KV when authorized.
- The two opening variants share the same scene, visual language, painting, and sequence structure; only the protagonist-specific performance and character presence change.
- Until the opening animation is implemented, the onboarding choice and role mapping must still be represented in application state and tests; do not show a misleading or unrelated animation.

## Learning experience
- Initial placement uses multiple task types, not only multiple-choice questions.
- Later practice validates and updates the placement using observed behavior.
- Target approximately one hour of meaningful daily learning, while allowing shorter sessions.
- Vary scenarios and task types; avoid mechanical repetition.
- Emma guides diagnosis, scenario learning, feedback, and adaptive planning.
- Correct answers should not receive unnecessary explanations.
- Focus feedback on at most two or three high-value issues at a time.

## Learning evidence
Record task attempts, answers, corrections, response patterns, and voluntary word lookups. A lookup should retain the word, context, and lookup frequency, and may add it to a review queue.

Progress emphasizes history, trends, goals, and demonstrated ability. Do not add XP, levels, badges, or points as a substitute for learning progress.

## Beginner support
- Explain corrections in clear Chinese while preserving English examples.
- Adapt speech speed and task difficulty to demonstrated ability.
- Keep spoken guidance and on-screen key points aligned.
- Make selected, correct, and incorrect states visually distinct and persistent.
- Provide clear interaction feedback and phone-friendly touch targets.

## Deferred capabilities
Local AI integration, local speech generation, richer pronunciation assessment, optional second-device local AI, avatar upload, backup workflows, and opening animation.

## Out of scope for the foundation
Importing legacy EnglishQuest code/data, paid cloud AI as a default dependency, gamified XP/levels/badges, and seven separate top-level skill modules.
