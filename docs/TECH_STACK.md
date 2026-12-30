# Technology Stack

## Decision summary

The initial implementation uses a conventional, locally runnable web architecture:

| Layer | Choice | Reason |
|---|---|---|
| Frontend | React + TypeScript | Component-based UI with strong type checking and a large ecosystem |
| Frontend tooling | Vite | Fast local development and a simple production build |
| Backend | Python + FastAPI | Clear API contracts, validation, and straightforward integration with local Python tools |
| Database | SQLite initially | Simple local setup; appropriate for the first single-machine milestone |
| ORM | SQLAlchemy 2.x | Explicit data-access layer and migration-friendly models |
| Migrations | Alembic | Versioned, reviewable database schema changes |
| Backend configuration | Pydantic Settings | Typed configuration sourced from environment variables |
| Testing | pytest + HTTPX; frontend tests added with the first interactive feature | Automated API and domain checks |

## Important boundaries

- The frontend never connects directly to SQLite.
- The backend owns authentication, authorization, validation, and all learner-data access.
- AI and voice integrations are optional adapters. The core app must work with both disabled.
- Do not introduce cloud AI or paid API dependencies by default.
- Keep the database, audio, uploads, backups, and secrets outside tracked source files.

## Runtime requirements

- Use a supported Node.js LTS release compatible with the selected Vite version.
- Use Python 3.12 or newer for local development.
- Install frontend and backend dependencies independently.
- Keep dependency lockfiles in Git after the first successful local install.

## Revisit criteria

Revisit these choices only when a measured product or operational requirement justifies a change. Do not change frameworks merely for novelty.
