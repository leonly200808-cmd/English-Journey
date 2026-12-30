# Development Workflow

## Repository rules
- This is the clean English Journey project. Do not copy legacy EnglishQuest code or data into it.
- Keep secrets, databases, audio, uploads, and backups out of Git.
- Make focused commits with descriptive messages.
- Do not rewrite history or change the default branch without explicit approval.

## Local setup
Exact setup commands will be added after frontend and backend dependency choices are finalized. Do not install dependencies before those decisions are documented.

## Quality gates
Each feature should include input validation, clear error handling, automated tests, authorization tests for learner-owned data, and a manual mobile/desktop verification checklist.

## Account milestone acceptance
- Registration and safe duplicate-identity handling work.
- Passwords are stored only as secure hashes.
- Login, logout, session expiry, and revocation work.
- Profile data persists.
- Two test accounts cannot access each other's private data.
- No secrets or real learner data are committed.

## Change reporting
For each implementation batch, report changed files, tests run, remaining work, and whether changes are committed and pushed. Never describe planned work as completed.
