# Architecture

## Goals
- Separate presentation, API, domain logic, persistence, and infrastructure.
- Enforce multi-user data isolation from the first database migration.
- Support local-first development and optional local AI adapters.
- Keep learning records, scoring rules, and review scheduling deterministic.
- Build small, testable modules with explicit responsibilities.

## Selected stack
- Frontend: React 19, TypeScript, and Vite.
- Backend: Python 3.12+ with FastAPI.
- Persistence: SQLAlchemy 2.x and Alembic migrations.
- Initial database: SQLite, stored under the repository-root `data/database/` runtime directory.
- Tests: pytest for backend behavior; TypeScript checking and production build for the frontend.
- AI: disabled by default; a future provider interface may connect to local Ollama.
- Voice: isolated behind provider interfaces; local/offline options preferred.

## Backend boundaries
- api: HTTP routing, request/response handling, dependency injection.
- core: configuration, security primitives, session policy, shared errors.
- db: database connection, session lifecycle, migrations.
- models: persistence models.
- schemas: API input/output validation.
- repositories: database queries and persistence.
- services: application use cases such as registration and profile management.
- learning: learner model, assessment, evidence, review scheduling, deterministic evaluation.
- ai: model-provider contracts and optional local AI adapters.
- voice: speech input/output contracts and adapters.

## Frontend boundaries
- app: application bootstrap, routing, and global providers.
- components: reusable UI primitives.
- features: feature-owned pages, components, and state.
- services: API client and shared external-service adapters.
- styles: design tokens, typography, and global styles.

## Security baseline
- Use Argon2 password hashing through a maintained library.
- Store only hashes of opaque, random session tokens; never store plaintext passwords or session tokens in local storage.
- Use HTTP-only, same-site cookies with HTTPS-aware secure settings.
- Enforce authentication and ownership server-side on every private learner resource.
- Never trust a client-supplied user ID as proof of ownership.
- Validate input and apply reasonable request limits.
- Keep audio, uploads, backups, databases, and secrets out of Git.

## Configuration and runtime data
- Load the project-root `.env` regardless of the process working directory.
- Resolve relative SQLite paths against the repository root.
- Reject the development-only secret key outside development and test environments.
- Runtime data remains outside source-controlled code and excluded from Git.

## AI boundary
Treat AI output as untrusted. Validate before display or persistence. Deterministic code owns authentication, authorization, evidence, scoring, progress aggregation, and review scheduling.
