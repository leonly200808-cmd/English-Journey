# Database and Data Ownership

## Implemented foundation
The initial schema contains:
- `users`: unique username, optional unique email, password hash, administrator flag, forced-password-change flag, active status, timestamps.
- `learner_profiles`: one profile per user, display name, and a one-time gender/story-identity choice limited to `male` or `female`.
- `user_sessions`: user-owned sessions with a unique token hash, expiry, and revocation timestamp.

The reserved first administrator is username `Leon`, with role `super_admin`. It is provisioned only by the one-time local script and must change its initial password. The three roles are `super_admin`, `admin`, and `learner`. The legacy `is_admin` flag remains a compatibility field; backend authorization uses the explicit `role` field.

SQLAlchemy 2.x models live in `backend/app/models`. The database engine and request-scoped session dependency live in `backend/app/db`. Alembic migrations live in `backend/migrations`.

## Principles
- Every learner-owned record has an explicit owner relationship.
- Enforce ownership in backend services and repository queries; never trust client-supplied user IDs.
- Use stable keys, foreign keys, unique constraints/indexes, and indexes for owner-scoped queries.
- Store timestamps consistently in UTC.
- Version and test schema changes.

## Isolation and authorization
- Leon is the only `super_admin`; administrator roles are stored server-side and never accepted from public registration input.
- Only Leon can create learner or second-level administrator accounts and delete second-level administrator accounts.
- Leon and second-level administrators can reset learner passwords. Second-level administrators cannot create users, delete accounts, or manage other administrators.
- The username `Leon` is reserved case-insensitively.
- A user may access only their own profile, sessions, learning records, and uploads.
- Scope every private-data query to the authenticated user.
- Never accept a client-provided owner ID or role as proof of ownership.
- Add automated tests proving one account cannot access another account's records.

## Privacy
Local databases, audio, uploads, and backups belong in runtime data directories excluded from Git. Use synthetic test accounts and generated test content.

## Implemented authentication and registration
- `POST /api/auth/register` creates a regular account and its learner profile in one transaction.
- Public registration accepts username, password, and optional email only. It never accepts a role or administrator flag.
- Usernames are 3–32 characters, limited to letters, numbers, underscores, and hyphens; duplicate checks are case-insensitive.
- The reserved username `Leon` cannot be claimed through public registration.
- Passwords must contain at least 10 characters and are stored as Argon2 hashes.
- `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`, and `POST /api/auth/change-password` use server-managed sessions and an HttpOnly cookie.
- Changing a password revokes all active sessions for that account.
- Leon's account is provisioned only through the one-time local administrator script; never commit its password.


## Administrator-assisted password reset
Leon can reset a regular learner account from **我的 → 重置普通用户密码**:
1. Enter the learner's exact username.
2. The server generates a random one-time temporary password and returns it only in that reset response.
3. The learner's existing sessions are revoked immediately.
4. The account is marked `must_change_password=true`; the learner must set a new password after signing in with the temporary one.

Security boundaries:
- The endpoint requires an authenticated administrator session.
- Regular users cannot reset passwords for themselves or other users through this endpoint.
- Administrator accounts cannot be targeted by the regular-user reset function.
- Passwords are stored as Argon2 hashes; temporary passwords are never stored or logged in plaintext.
- The temporary password is displayed once in the admin UI. Deliver it to the friend through a private channel.

## Learner profile and character preference
Migration `0003_profile_preferences` adds nullable `experience_character` to `learner_profiles`, constrained to `male` or `female`. This is intentionally separate from the optional `gender` field: selecting a story protagonist does not assert the learner's real-world gender.

- `GET /api/profile/me` returns only the authenticated learner's profile.
- `PATCH /api/profile/me` updates only the authenticated learner's profile.
- The API derives the owner from the validated session. Client-supplied `user_id` values are ignored and are never used for ownership.
- A male-character preference maps to protagonist Leon and teacher Emma.
- A female-character preference maps to protagonist Emma and teacher Leon.
- A missing preference means onboarding is not complete; the frontend must ask once before entering the main app.


## One-time gender selection
- A newly registered account has `learner_profiles.gender = NULL` until the user chooses a value during account setup.
- The first valid selection (`male` or `female`) is permanent for that account.
- `PATCH /api/profile/me` rejects any subsequent attempt to set, replace, or clear gender with HTTP 409 (or validation error for a null first selection).
- The frontend displays an explicit warning and confirmation before the first selection, and shows the saved value as read-only afterward.
- This rule is separate from `experience_character`, which remains changeable by the learner.
