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
- During first account setup, the learner chooses male or female once. This selection represents the learner's gender and permanently determines the story protagonist and peer practice companion: male → Leon protagonist + Emma classmate practice partner; female → Emma protagonist + Leon classmate practice partner. Leon and Emma are fellow students at the school, never teachers or tutors.
- The learner must confirm the irreversible choice before saving. Each account can make this choice only once; it cannot be edited, reset, or switched by the learner or an administrator. The backend enforces this rule.
- Administrator APIs also require completed first-run setup: the initial password must be changed and the permanent gender/story identity must be saved. The profile endpoint remains available after password change so the learner can make that one-time choice; other protected product capabilities must use the completed-onboarding guard.
- Registration, login, and logout.
- Secure password hashing; never store plaintext passwords.
- Server-managed sessions with secure cookie settings.
- Learner profile, including optional gender selection (男 / 女).
- Learning records scoped to the authenticated user.
- Server-side authorization checks for every learner-owned resource.
- Extension points for profile images, preferences, password recovery, future optional phone-number binding, and user-controlled backup. Phone-number binding is deferred: do not collect phone numbers, require them for registration, or expose phone registration/binding UI or APIs in the current version.
- No real learner data or secrets in Git.

## First-launch character choice and opening sequence
- The same opening animation has two entry points: it plays automatically immediately after the learner confirms and saves the one-time gender/story identity choice during first-run setup; an already-onboarded learner can replay it at any time from the "我的" menu using the "开屏动画" entry.
- First-run order: explain the irreversible choice and obtain confirmation → save gender/story identity → play the matching protagonist version of the opening animation → automatically transition to Home when playback ends.
- Manual replay uses the already-saved identity, never asks for gender again, never changes the protagonist/companion binding, and automatically transitions to Home when playback ends.
- After registration and login, but before the opening animation or entry into the main app, present a clear male/female choice.
- This choice represents the learner's gender and permanently binds the story protagonist and peer practice companion. It is not a separate character preference.
- If the learner chooses the male-character experience: Leon is the protagonist of the opening animation, discovering the ink-wash painting hanging on the Chinese totem at Tiananmen; Emma is Leon's fellow student and English practice partner inside the school story.
- If the learner chooses the female-character experience: Emma is the protagonist of the opening animation, discovering the same ink-wash painting hanging on the Chinese totem at Tiananmen; Leon is Emma's fellow student and English practice partner inside the school story.
- The protagonist and peer practice companion are intentionally complementary: male-character choice means Leon protagonist + Emma classmate practice partner; female-character choice means Emma protagonist + Leon classmate practice partner.
- Persist the choice in the learner's profile. It is immutable after confirmation, is never asked again, and has no change/switch entry anywhere in the product.
- Keep both characters' established visual identities consistent with the approved master key visual. Do not generate substitute character designs or search for replacement character imagery. Only use or derive assets from the user's approved master KV when authorized.
- The two opening variants share the same scene, visual language, painting, and sequence structure; only the protagonist-specific performance and character presence change.
- Until the opening animation is implemented, the onboarding choice and role mapping must still be represented in application state and tests; do not show a misleading or unrelated animation.
- Do not claim either animation entry point is complete until real approved animation assets are integrated. Do not generate substitute character or animation artwork without explicit user authorization.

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


## Opening animation implementation scaffold
- A reusable full-viewport video player is available at `frontend/src/components/OpeningAnimationPlayer.tsx`. It uses a portrait-first, edge-to-edge viewport with `object-fit: cover`, inline playback, and the media `ended` event as the only completion signal. It never advances by an arbitrary timer.
- Gender-to-character and peer-practice-partner mapping is centralized in `frontend/src/features/openingAnimation.ts`: male → Leon protagonist / Emma classmate practice partner; female → Emma protagonist / Leon classmate practice partner.
- The two video and poster asset paths are intentionally unset until the six approved vertical storyboard frames are finalized and assembled into real animation media. The player displays an honest unavailable state when no media exists; it does not fake playback or auto-complete.
- The player scaffold is not yet wired to first-run or replay navigation. Wire both entry points only after approved media is present: save identity → play matching variant → Home; My → replay saved variant → Home. Replay must not request or mutate identity.
- Required visual asset format: six matching full-bleed portrait 9:16 shots, consistent character designs and Cambridge watercolor visual language, with no cinematic letterbox bars or black borders.


## Story relationship clarification
- Leon and Emma are classmates at the school in the story world. Neither character is a teacher, tutor, or instructor.
- The character who is not the protagonist acts as a friendly peer practice partner, helping the protagonist improve English through shared school life, conversation, and practice.
- Male account: Leon crosses into the story as protagonist; Emma is his classmate and English practice partner. Female account: Emma is protagonist; Leon is her classmate and English practice partner.
- Their relationship is reciprocal and equal-status: classmates and companions, not teacher/student.
