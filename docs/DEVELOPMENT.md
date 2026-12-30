# Development Workflow

## Repository rules
- This is the clean English Journey project. Do not copy legacy EnglishQuest code or data into it.
- Keep secrets, databases, audio, uploads, and backups out of Git.
- Make focused commits with descriptive messages.
- Do not rewrite history or change the default branch without explicit approval.

## Local setup
Prerequisites: Python 3.12+, Node.js 20.19+ (Node 22 recommended), and Git.

Backend:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Leon is the reserved owner account and signs in without a password, as explicitly requested by the project owner. All learner and secondary-admin accounts continue to use password authentication.
In a second terminal, frontend:
```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0
```

The Vite development server proxies `/api` requests to the backend on port 8000. Local runtime database files are stored under the repository `data/database/` directory. Apply migrations from `backend/` with:
```bash
alembic upgrade head
```

## Quality gates
- Backend: `pytest` from `backend/`.
- Database: `alembic upgrade head` against a clean test database.
- Frontend: `npm run build` from `frontend/`.
- Every learner-owned API requires authentication and an owner-isolation test.
- Every feature needs input validation, clear error handling, and loading/empty/success/error UI states.

## Current API foundations
- `/api/health`: service health.
- `/api/auth/*`: registration, login (password-free for the reserved Leon owner account), logout, current account, password change.
- `/api/profile/me`: learner profile and permanent story identity.
- `/api/admin/*`: restricted account administration.
- `/api/learning/overview`: owner-scoped learning summary.
- `/api/learning/evidence`: append learning evidence.
- `/api/learning/words/lookup`: record word lookups and context.
- `/api/learning/reviews`: owner-scoped review queue.

The learning endpoints are data foundations, not a finished lesson or assessment experience.

## Change reporting
For each implementation batch, report changed files, tests run, remaining work, and whether changes are committed and pushed. Never describe planned work as completed.
