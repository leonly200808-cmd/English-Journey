# Development Workflow

## Repository rules
- Build the product in small, testable milestones.
- Keep secrets, local user data, recordings, uploads, and backups out of Git.
- Do not create or initialize the final database until the application is feature-complete and has passed end-to-end testing.
- Keep persistence behind the backend storage adapter so JSON development storage can later be replaced by SQLite without rewriting API routes or learning logic.
- Do not copy legacy EnglishQuest code or data into this clean project.

## Current local development stack
- Backend: Python 3.12+, FastAPI, Pydantic.
- Frontend: Node.js 20.19+ (Node 22 recommended), React, TypeScript, Vite.
- Development account storage: local JSON file, excluded from Git.
- Final database: deferred; SQLite schema, migrations, and import tooling are designed only after feature completion.

## Mac startup
From the repository root, double-click `Start-English-Journey.command` in Finder. The launcher:
- Stops only existing listeners on ports 8000/5173 whose working directories belong to this repository.
- Starts the backend explicitly as `app.main:app` from `backend/`, preventing an old or incorrectly imported module from silently serving an incomplete route table.
- Starts Vite from `frontend/`.
- Verifies `/api/auth/register` appears in the running FastAPI OpenAPI document before opening Safari.
- Writes logs to `~/Library/Logs/EnglishJourney/`.

The launcher never deletes or rewrites `backend/data/users.json`. It refuses to kill a process on either port if that process does not belong to this project.

## Quality gates
- Backend: `pytest -q` from `backend/`.
- Frontend: `npm run build` from `frontend/`.
- Every protected API must enforce server-side authorization.
- Every learner-owned resource must be scoped to the authenticated account.
- Every feature needs input validation and clear loading, empty, success, and error states.
- Test data must be isolated and must never be confused with real learner records.

## Current account API
- `POST /api/auth/register`: public learner registration; cannot grant privileged roles.
- `POST /api/auth/login`: username/password login.
- `GET /api/auth/me`: current authenticated account.
- `POST /api/auth/logout`: revoke the current session.
- `POST /api/auth/change-password`: change the current account password.
- `/api/admin/*`: server-side super-admin account operations.

## Change reporting
For each implementation batch, report changed files, tests run, remaining work, and whether changes are committed and pushed. Never describe planned work as completed.
