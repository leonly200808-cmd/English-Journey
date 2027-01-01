# Technology Stack

## Current selections

| Area | Technology | Responsibility |
|---|---|---|
| Frontend | React 19 + TypeScript | Mobile-first application UI |
| Build tooling | Vite 7 | Development server and production build |
| Backend | Python 3.12+ + FastAPI | HTTP API and application services |
| ORM | SQLAlchemy 2.x | Database mapping and queries |
| Migrations | Alembic | Versioned database schema changes |
| Initial database | SQLite | Local-first single-instance persistence |
| Password hashing | pwdlib with Argon2 | Secure password hash storage |
| Backend tests | pytest + httpx | API and service behavior |
| Frontend validation | TypeScript + Vite build | Static checks and production compilation |
| Local AI (future) | Optional Ollama adapter, disabled by default | Local model integration without a paid cloud dependency |
| Voice | Optional Kokoro ONNX local neural TTS plus device fallback; local Whisper/OpenPronounce for speech workflows | Offline British English character voices, transcription, and pronunciation analysis |

## Architecture constraints

- Core learning, authorization, scoring, evidence, progress aggregation, and review scheduling remain deterministic and independent of AI.
- No paid cloud AI service is required for the core application.
- AI and voice providers remain optional adapters behind stable interfaces.
- User databases, audio, uploads, backups, and secrets are runtime data and must never be committed.

## Implementation status

### Implemented foundation
- FastAPI application and modular API router.
- React/TypeScript/Vite frontend scaffold with distinct Home, Learning, Growth, and Profile navigation destinations.
- SQLite + SQLAlchemy + Alembic migration workflow.
- Account roles, secure password hashing, server-managed sessions, profile, and immutable story identity.
- Learning data schema for plans, multi-stage assessments, learning evidence, and word review.
- Owner-scoped learning overview, evidence capture, word lookup, and review-list APIs.
- Deterministic task contracts and evaluation for choice, fill-blank, reorder, and exact-match response tasks.
- CI checks for backend tests, migrations, TypeScript, and production build.

### Still to build
- Complete frontend route/page composition and shared component system.
- Full first-run onboarding and approved opening-animation integration.
- Multi-format placement assessment and deterministic placement rules.
- Scenario/course content model, lesson progression, task evaluation, and adaptive plan generation.
- Listening/speaking/reading/writing/pronunciation workflows and reliable local audio.
- Growth/history visualizations, profile settings, and admin interface separation.
- Optional Kokoro model installation on each Mac, voice listening acceptance, backup/restore, and production packaging.

This status is intentionally explicit: database tables and API foundations do not mean the learner-facing workflows are already complete.
