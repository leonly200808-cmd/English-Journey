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

## Local run workflow
Backend is started from the `backend/` directory with Uvicorn. Frontend is started from `frontend/` with Vite. The Vite development server proxies `/api` requests to the backend on port 8000. See the individual backend and frontend READMEs for setup details.

The owner account is the reserved username `Leon`. On first launch, open the app in Safari on the Mac running the server. The first-run screen creates the owner account only from a localhost request; the password is stored only as an Argon2 hash in the local JSON file. The default initial password agreed for Leon is `1234567890`. No plaintext password is committed to GitHub.

## Quality gates
- Backend: pytest from `backend/`.
- Frontend: `npm run build` from `frontend/`.
- Every protected API must enforce server-side authorization.
- Every learner-owned resource must be scoped to the authenticated account.
- Every feature needs input validation and clear loading, empty, success, and error states.
- Test data must be isolated and must never be confused with real learner records.

## Current API foundations
- `/api/health`: service health and active development persistence mode.
- `/api/auth/login`: username/password login.
- `/api/auth/me`: current authenticated account.
- `/api/auth/logout`: revoke the current session.
- `/api/auth/change-password`: change the current account password.
- `/api/admin/*`: server-side owner-only account operations.

These are account foundations, not a finished learning experience.

## Change reporting
For each implementation batch, report changed files, tests run, remaining work, and whether changes are committed and pushed. Never describe planned work as completed.
