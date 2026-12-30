# Architecture

## Goals
- Separate presentation, API, domain logic, persistence, and infrastructure.
- Enforce multi-user data isolation from the first database migration.
- Support local-first development and optional local AI adapters.
- Keep learning records, scoring rules, and review scheduling deterministic.
- Build small, testable modules with explicit responsibilities.

## Initial system shape
- Frontend: a separately managed, mobile-first web client. Framework and build tooling remain undecided until a short technical evaluation is documented.
- Backend: Python with FastAPI, separated into API routes, application services, domain models, repositories, and infrastructure adapters.
- Database: SQLite for local single-machine development, behind a data-access layer designed for future migration.
- AI: disabled by default; an optional provider interface may later connect to local Ollama.
- Voice: isolated behind provider interfaces; local/offline options preferred.
- Runtime data: outside source-controlled code and excluded from Git.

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
After framework selection, keep route pages, reusable components, feature-specific UI/state, shared API access, and global design tokens in distinct locations.

## Security baseline
- Use a maintained modern password-hashing library.
- Never store plaintext passwords or session tokens in local storage.
- Use HTTP-only, same-site cookies with HTTPS-aware secure settings.
- Enforce authentication and ownership server-side on every private learner resource.
- Validate input and apply reasonable request limits.
- Keep audio, uploads, backups, and databases out of Git.

## AI boundary
Treat AI output as untrusted. Validate before display or persistence. Deterministic code owns authentication, authorization, evidence, scoring, progress aggregation, and review scheduling.

## Decisions still open
Frontend framework/tooling, ORM and migration tooling, session implementation details, deployment topology, and license selection.
