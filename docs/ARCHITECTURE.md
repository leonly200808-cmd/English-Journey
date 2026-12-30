# Architecture

## Goals
- Separate presentation, API transport, application use cases, domain rules, persistence, and infrastructure.
- Enforce account ownership in every private resource from the first migration.
- Support local-first operation and optional local AI/voice adapters.
- Keep evidence, evaluation, progress aggregation, and review scheduling deterministic.
- Allow the learning product to grow without turning seven skills into seven unrelated top-level modules.

## Selected stack
- Frontend: React 19, TypeScript, Vite 7.
- Backend: Python 3.12+, FastAPI, Pydantic.
- Persistence: SQLAlchemy 2.x, Alembic, SQLite initially.
- Tests: pytest/httpx; frontend TypeScript check and production build.
- AI/voice: optional provider interfaces; no paid cloud AI dependency in the core.

## System layers

### Frontend
- `app/`: bootstrap, session state, route composition, global providers.
- `components/`: reusable buttons, fields, dialogs, navigation, feedback, loading/empty/error states.
- `features/auth/`: login, registration, password change.
- `features/onboarding/`: profile setup, one-time protagonist identity, opening-animation entry points.
- `features/learning/`: learner home, scenario, lesson, task interactions.
- `features/assessment/`: multi-format placement and later progress checks.
- `features/growth/`: history, trends, goals, demonstrated ability.
- `features/profile/`: personal settings and account management.
- `services/`: typed API client and feature-specific API adapters.
- `styles/`: design tokens, typography, responsive layout, accessibility states.

### Backend
- `api/`: HTTP routing, dependency injection, request/response mapping.
- `core/`: configuration, security, session policy, errors, logging.
- `db/`: engine, session lifecycle, metadata, migrations.
- `models/`: persistence models only.
- `schemas/`: validated API contracts.
- `repositories/`: owner-scoped database queries.
- `services/`: application use cases and transaction boundaries.
- `learning/`: deterministic learning rules, evidence taxonomy, assessment and review policies.
- `ai/`: optional model-provider contracts and local adapters.
- `voice/`: speech playback, recording, transcription, and pronunciation provider contracts.

## Core domain boundaries

1. **Identity and access** — accounts, roles, sessions, learner profile, permanent story identity.
2. **Assessment and placement** — multi-format assessment sessions, stages, responses, evidence, placement confidence.
3. **Learning plan** — target time, scenario sequence, skill coverage, adaptation history.
4. **Scenario learning** — scenario, dialogue, task, choices/free response, deterministic evaluation, feedback.
5. **Evidence and review** — attempts, corrections, word lookups, context, frequency, review scheduling.
6. **Growth and history** — daily activity, trends, learning history, goals; no XP/points/badges.
7. **AI and voice adapters** — optional assistance and local speech services; never the source of truth for permissions or scoring.

## Data ownership
Every learner-owned row carries an authenticated `user_id` foreign key or is reachable only through an owner-scoped parent. Repository methods always receive the authenticated owner ID. API handlers never accept a client-supplied owner ID as authorization. Tests must create at least two learners and prove isolation.

## Learning evidence contract
Evidence records are append-oriented observations, not mutable profile scores. They retain event type, skill when relevant, scenario/item references, prompt/response, correctness when deterministic, duration, optional structured details, and UTC timestamp. Word lookup is evidence of uncertainty and updates a single owner-scoped review item with lookup frequency and latest context.

## Security baseline
- Argon2 password hashing.
- Random opaque session tokens; store only token hashes.
- HTTP-only, same-site cookies with environment-aware secure settings.
- Server-side authorization and owner scoping for every private resource.
- Validate input and bound text, list sizes, and duration values.
- Keep databases, recordings, uploads, backups, and secrets out of Git.

## AI boundary
AI output is untrusted. Validate before display or persistence. Deterministic code owns authentication, authorization, assessment state, scoring, evidence, progress aggregation, and review scheduling.

## Delivery order
1. Account, profile, permanent identity, sessions, and data isolation.
2. Shared frontend shell, navigation, API client, and UI state contracts.
3. Assessment engine and evidence-based initial placement.
4. Scenario/course content model and adaptive daily plan.
5. Dialogue and task engine; integrate skills naturally into scenarios.
6. Listening, speaking, reading, writing, pronunciation, and review workflows.
7. Growth/history, local AI/voice adapters, backup/restore, and packaging.
