# Product Requirements

## Purpose
English Journey is a free, open-source, mobile-first English-learning application for Chinese-speaking beginners. It is a long-term learning companion, not a fixed one-year course.

## Core principles
1. Build practical communication ability through realistic, varied everyday and campus scenarios.
2. Keep navigation, instructions, and explanations in clear Chinese; use natural English for learning tasks, dialogue, and expected answers.
3. Develop vocabulary, grammar, listening, speaking, reading, writing, and pronunciation through integrated activities, not seven separate top-level modules.
4. Use an initial multi-skill diagnosis and ongoing learning evidence to adapt the learner's plan.
5. Prefer local-first operation and protect learner-owned data.
6. Keep feedback concise, supportive, and actionable.
7. Do not use XP, points, levels, badges, or reward logs as a substitute for meaningful progress.

## Account foundation
- Three account roles: Leon's unique `super_admin`, second-level `admin`, and regular `learner`.
- The reserved username `Leon` is unavailable to all other accounts, case-insensitively.
- Public registration creates learner accounts only. Role and administrator flags are never accepted from the client.
- Leon alone can create learner accounts and second-level administrators, and delete second-level administrators.
- Leon and second-level administrators can reset regular learner passwords. Second-level administrators cannot create accounts, delete accounts, or change administrator permissions.
- Leon's super-administrator account is provisioned only by a one-time local script.
- Use secure password hashing and server-managed sessions. Never store plaintext passwords or session tokens.
- Every learner profile and learning record is owned by the authenticated account. Enforce ownership on the server; never trust a client-supplied owner ID.
- Phone-number registration or binding is deferred. Do not collect phone numbers or expose phone registration/binding UI or APIs in the current version.
- Keep databases, learner records, audio, uploads, backups, credentials, and private environment files out of Git.

## Permanent story identity and opening animation
- During first-run setup, the learner selects their real gender once and explicitly confirms the choice. The choice is permanent and cannot be edited, reset, or switched by the learner or an administrator.
- Male learner: Leon is the story protagonist; Emma is his classmate and peer English-practice partner.
- Female learner: Emma is the story protagonist; Leon is her classmate and peer English-practice partner.
- Leon and Emma are classmates of equal status. Neither is a teacher, tutor, or instructor.
- The four recurring campus characters — Leon, Emma, Venus, and Clara — are all students aged approximately 18–20. Clara is a senior-year student (around 20), still studying while completing an internship; she is not a graduate or full-time professional.
- Character personalities must remain distinct in dialogue and voice: Leon is warm, natural, clear, friendly, and lightly energetic; Emma is bright, kind, warm, lively, and patient; Venus is confident, upbeat, expressive, and unmistakably different from Emma; Clara is mature, cool, elegant, self-possessed, and restrained, with a slightly aloof presence; beneath that distance she is composed and considerate. She remains a young senior-year student.
- All four use modern standard British English. Their voices should have natural pauses, emphasis, and conversational emotion, never an exaggerated announcer style.
- After the choice is saved, automatically play the matching approved opening-animation version, then transition to Home when playback actually ends.
- An onboarded learner can replay the same saved protagonist version from the `我的 → 开屏动画` entry. Replay must not ask for gender again or modify identity, and it transitions to Home when playback ends.
- The approved Cambridge riverside master key visual is the single visual source of truth for character identity, illustration quality, palette, and storybook atmosphere. Use approved KV-derived assets only. Do not invent, generate, or search for substitute character artwork.
- Keep campus/environment backgrounds subtle and low-contrast so learning content remains readable. Dialogue, questions, and answers sit on clear light surfaces.
- Until approved animation media is integrated, do not claim that the animation is complete and do not show a fake animation or an unrelated placeholder video.

## Learning experience
- Initial placement uses multiple task types, not only multiple-choice questions.
- Later practice validates and updates placement using observed behavior.
- The product supports approximately one hour of meaningful daily learning while allowing shorter sessions.
- Vary scenarios, task formats, and dialogue. Avoid repetitive, mechanical practice.
- Leon and Emma participate as classmates in shared situations; teaching guidance is delivered by the learning experience, not by portraying either character as a teacher.
- Correct answers do not need unnecessary explanations.
- Focus feedback on at most two or three high-value issues at a time.

## Learning evidence and progress
- Record task attempts, answers, corrections, response patterns, and voluntary word lookups.
- A word lookup retains the word, surrounding context, and lookup frequency, and returns it to the not-yet-mastered review queue.
- Vocabulary review uses account-scoped spaced repetition: an unsuccessful recall schedules a short retry; successful recall progressively extends the interval; repeated voluntary lookups reset the schedule.
- Progress emphasizes learning history, trends, goals, and demonstrated ability.

## Beginner support
- Explain errors in simple Chinese while retaining the relevant English examples.
- Adapt speech speed and task difficulty to demonstrated ability.
- Keep spoken guidance and visible key points synchronized.
- Distinguish selected state from correct/incorrect evaluation state. A selected answer remains visibly selected after evaluation.
- Provide clear interaction feedback and phone-friendly touch targets.

## Development order
1. Complete and verify the account, profile, permanent identity, session, and user-data-isolation foundation.
2. Unify UI interaction behavior and visual components.
3. Build the multi-task learner diagnosis and evidence-based placement.
4. Build varied classmate-led scenario learning.
5. Expand listening, speaking, reading, writing, pronunciation, and local AI/voice capabilities.

## Deferred capabilities
Local AI integration, local speech generation, richer pronunciation assessment, optional second-device local AI, avatar upload, backup workflows, and richer learning history are later milestones. Do not make paid cloud AI a default dependency.

## Out of scope
- Importing legacy EnglishQuest code or data.
- Seven separate top-level skill modules.
- XP, points, levels, badges, or reward logs.
- Phone-number registration or binding in the current version.
- Unapproved character artwork or substitute opening-animation media.
