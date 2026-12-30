# Database and Data Ownership

## Implemented schema

### Identity
- `users`: unique username, optional unique email, password hash, role, active status, forced-password-change flag, timestamps.
- `learner_profiles`: one profile per user, display name, and one-time gender/story identity.
- `user_sessions`: user-owned sessions with unique token hash, expiry, and revocation timestamp.

### Learning foundation (migration 0005)
- `learning_plans`: owner, lifecycle status, title, daily target (default 60 minutes), start date.
- `assessment_sessions`: owner, placement/progress-check type, lifecycle status, current stage, start/completion timestamps.
- `learning_evidence`: owner, optional assessment, event type, skill, scenario/item keys, prompt/response, correctness, duration, optional structured details, timestamp.
- `word_review_items`: owner, unique word per learner, phonetic form, Chinese meaning, latest context, lookup count, review status, lookup/review/due timestamps.

Every learning table has an explicit owner foreign key with cascade deletion. Owner-scoped indexes support history, skill evidence, plan status, and due review queries. The learning overview, evidence capture, word lookup, and review-list API use the authenticated user ID only.

## Principles
- Every learner-owned record has an explicit owner relationship.
- Enforce ownership in backend services and repository queries; never trust client-supplied user IDs.
- Use stable keys, foreign keys, unique constraints/indexes, and indexes for owner-scoped queries.
- Store timestamps consistently in UTC.
- Version and test schema changes.
- Keep local databases, audio, uploads, and backups in runtime directories excluded from Git.
- Use synthetic test accounts and generated test content.

## Authentication and registration
- `POST /api/auth/register` creates a regular account and its learner profile in one transaction.
- Public registration accepts username, password, and optional email only. It never accepts a role or administrator flag.
- Usernames are 3–32 characters and limited to letters, numbers, underscores, and hyphens. Duplicate checks are case-insensitive.
- The reserved username `Leon` cannot be claimed through public registration.
- Passwords must contain at least 10 characters and are stored as Argon2 hashes.
- `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`, and `POST /api/auth/change-password` use server-managed sessions and an HttpOnly cookie.
- Changing a password revokes all active sessions for that account.
- Leon's account is provisioned only through the one-time local administrator script; never commit its password.

## Administrator-assisted password reset
Leon and second-level administrators can reset regular learner accounts. The server generates a one-time temporary password, revokes existing sessions, and requires the learner to change it at next sign-in. Temporary passwords are not stored or logged in plaintext.

## Learner profile and permanent story identity
- `GET /api/profile/me` returns only the authenticated learner's profile.
- `PATCH /api/profile/me` updates only the authenticated learner's profile.
- A newly registered account has `gender = NULL` until the one-time choice is confirmed.
- Male learner: Leon is protagonist; Emma is classmate and peer practice partner. Female learner: Emma is protagonist; Leon is classmate and peer practice partner.
- The gender/story identity is immutable after the first successful choice. The backend enforces this atomically.
- The obsolete independent character-preference column was removed in migration 0004.

## Deferred phone-number binding
Current registration uses username and password, with optional email. No phone verification, registration, or binding UI/API is included.
