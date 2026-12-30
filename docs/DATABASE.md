# Database and Data Ownership

## Principles
- Every learner-owned record has an explicit owner relationship.
- Enforce ownership in backend services and repository queries; never trust client-supplied user IDs.
- Use stable keys, foreign keys, unique constraints, and indexes for owner-scoped queries.
- Store timestamps consistently in UTC.
- Version and test schema changes.

## Initial entities
- User: login identity, password hash, account status, timestamps.
- LearnerProfile: user reference, display name, optional gender, preferences, timestamps.
- Session: protected session identifier, user reference, expiry, revocation and creation timestamps.

Future entities may include assessments, ability estimates, activities, task attempts, learning evidence, word lookups, review items, and progress snapshots. Add them only when their use cases are implemented.

## Isolation requirements
- A user may access only their own profile, sessions, learning records, and uploads.
- Scope every private-data query to the authenticated user.
- Never accept a client-provided owner ID as proof of ownership.
- Add automated tests proving one account cannot access another account's records.

## Privacy
Local databases, audio, uploads, and backups belong in runtime data directories excluded from Git. Use synthetic test accounts and generated test content.
