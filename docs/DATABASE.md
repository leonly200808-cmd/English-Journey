# Database and Data Ownership

## Implemented foundation
The initial schema contains:
- `users`: unique email identity, password hash, active status, timestamps.
- `learner_profiles`: one profile per user, display name, optional gender limited to `male` or `female`.
- `user_sessions`: user-owned sessions with a unique token hash, expiry, and revocation timestamp.

SQLAlchemy 2.x models live in `backend/app/models`. The database engine and request-scoped session dependency live in `backend/app/db`. Alembic migrations live in `backend/migrations`.

## Principles
- Every learner-owned record has an explicit owner relationship.
- Enforce ownership in backend services and repository queries; never trust client-supplied user IDs.
- Use stable keys, foreign keys, unique constraints/indexes, and indexes for owner-scoped queries.
- Store timestamps consistently in UTC.
- Version and test schema changes.

## Isolation requirements
- A user may access only their own profile, sessions, learning records, and uploads.
- Scope every private-data query to the authenticated user.
- Never accept a client-provided owner ID as proof of ownership.
- Add automated tests proving one account cannot access another account's records.

## Privacy
Local databases, audio, uploads, and backups belong in runtime data directories excluded from Git. Use synthetic test accounts and generated test content.

## Not implemented yet
Registration, login, logout, cookie issuance, token hashing/verification, authorization dependencies, and learner-facing API routes are not implemented yet. The session table is a schema foundation, not a working authentication system.
