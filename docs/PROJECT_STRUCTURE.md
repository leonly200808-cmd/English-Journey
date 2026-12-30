# Project Directory Structure

The repository is divided by responsibility. Runtime data is separate from source code.

## Root
- `backend/`: Python API and domain services.
- `frontend/`: browser client and UI.
- `data/`: local runtime data only; private contents are ignored by Git.
- `docs/`: product, architecture, privacy, UI, and development decisions.
- `scripts/`: repeatable local maintenance and development scripts.

## Backend
- `app/api/`: HTTP routes and API composition.
- `app/core/`: configuration, security, and shared infrastructure policy.
- `app/db/`: database engine, sessions, and migrations.
- `app/models/`: persistence models.
- `app/schemas/`: validated request and response shapes.
- `app/repositories/`: database queries and persistence operations.
- `app/services/`: application use cases.
- `app/learning/`: assessment, learner evidence, and review logic.
- `app/ai/`: optional model-provider interfaces and adapters.
- `app/voice/`: speech provider interfaces and adapters.
- `tests/`: automated backend tests.

## Frontend
- `src/app/`: application entry and top-level composition.
- `src/components/`: reusable interface components.
- `src/features/`: feature-owned pages, components, and state.
- `src/services/`: API client and transport concerns.
- `src/styles/`: design tokens and global styles.
- `public/assets/`: approved static brand assets.

## Runtime data
- `data/database/`: local database files.
- `data/audio/`: generated and recorded audio.
- `data/uploads/`: learner uploads.
- `data/backups/`: local backups.

Never commit real user data, audio, uploads, backups, or credentials.
