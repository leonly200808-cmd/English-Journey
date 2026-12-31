# Project Directory Structure

The repository is divided by responsibility. Runtime data is separate from source code.

## Root
- `backend/`: Python API, domain services, persistence, and tests.
- `frontend/`: browser client and UI.
- `data/`: local runtime data only; private contents are ignored by Git.
- `docs/`: product, architecture, privacy, UI, and development decisions.
- `scripts/`: repeatable local maintenance and development scripts.

## Backend
- `app/api/`: HTTP routes and API composition.
- `app/core/`: configuration, security, and shared infrastructure policy.
- `app/db/`: database engine, sessions, metadata, and migrations.
- `app/models/`: account, profile, session, learning-plan, assessment, evidence, and word-review persistence models.
- `app/schemas/`: validated API input/output contracts.
- `app/repositories/`: owner-scoped database queries.
- `app/services/`: application use cases and transaction boundaries.
- `app/learning/`: deterministic learning taxonomy and future assessment/review rules.
- `app/ai/`: optional model-provider interfaces and adapters.
- `app/voice/`: speech provider interfaces and adapters.
- `tests/`: API, authorization, ownership, model, and migration behavior tests.

## Frontend
- `src/app/`: application bootstrap, route composition, and global providers.
- `src/components/`: reusable UI primitives.
- `src/app/`: typed primary navigation configuration.
- `src/features/auth/`: authentication flows.
- `src/features/home/`: learner dashboard and next-step summary.
- `src/features/learning/`: scenario learning, typed learning contracts, and feature API adapter.
- `src/features/growth/`: owner-scoped learning activity and review summaries; richer trends are planned.
- `src/features/profile/`: profile and settings.
- `src/services/`: shared typed API transport.
- `src/styles/`: design tokens, typography, responsive layout, and interaction states.
- `public/assets/`: approved static brand assets.

## Runtime data
- `data/database/`: local database files.
- `data/audio/`: generated and recorded audio.
- `data/uploads/`: learner uploads.
- `data/backups/`: local backups.

Never commit real user data, audio, uploads, backups, or credentials. Empty feature folders are intentional extension points, not claims that those user-facing features are finished.
