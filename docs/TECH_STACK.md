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
| Local AI (future) | Ollama adapter, disabled by default | Optional local model integration |

## Design constraints
- Core learning, authorization, scoring, evidence collection, and review scheduling must not depend on an AI provider.
- Do not require paid cloud AI services for the basic application.
- Keep provider-specific AI and voice code behind interfaces.
- Do not commit secrets, databases, user uploads, recordings, or backups.
- Prefer maintained, compatible dependency ranges and validate changes in CI.

## Current implementation status
The repository currently contains the initial frontend and backend scaffolds plus a health endpoint. Database models, migrations, authentication, learner profiles, and learning workflows are not implemented yet.
