# Database and Data Ownership

## Implemented foundation
The initial schema contains:
- `users`: unique username, optional unique email, password hash, administrator flag, forced-password-change flag, active status, timestamps, and explicit role.
- `learner_profiles`: one profile per user, display name, and a one-time gender/story-identity choice limited to `male` or `female`.
- `user_sessions`: user-owned sessions with a unique token hash, expiry, and revocation timestamp.

The reserved first administrator is username `Leon`, with role `super_admin`. It is provisioned only by the one-time local administrator script and must change its initial password. The three roles are `super_admin`, `admin`, and `learner`. The legacy `is_admin` flag is retained only for compatibility; authorization uses the explicit `role` field.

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
Leon and second-level administrators can reset regular learner accounts:
1. Enter the learner's exact username.
2. The server generates a random one-time temporary password and returns it only in that reset response.
3. The learner's existing sessions are revoked immediately.
4. The account is marked `must_change_password=true`; the learner must set a new password after signing in with the temporary one.

Security boundaries:
- The endpoint requires an authenticated administrator session.
- Regular users cannot reset passwords for themselves or other users through this endpoint.
- Administrator accounts cannot be targeted by the regular-learner reset function.
- Passwords are stored as Argon2 hashes; temporary passwords are never stored or logged in plaintext.
- The temporary password is displayed once in the admin UI and should be delivered privately.

## Learner profile and permanent story identity
- `GET /api/profile/me` returns only the authenticated learner's profile.
- `PATCH /api/profile/me` updates only the authenticated learner's profile.
- The API derives the owner from the validated session. Client-supplied `user_id` values are never used for ownership.
- A newly registered account has `learner_profiles.gender = NULL` until the one-time choice is confirmed.
- Male learner: Leon is the permanent story protagonist; Emma is his classmate and peer English-practice partner.
- Female learner: Emma is the permanent story protagonist; Leon is her classmate and peer English-practice partner.
- Leon and Emma are classmates of equal status, not teacher/student.
- The gender/story identity is immutable after the first successful choice. The backend must enforce this atomically; subsequent attempts to change, repeat, or clear it are rejected.
- The frontend explains the permanent choice and obtains explicit confirmation before saving. The saved identity is read-only afterward; there is no switching UI or API.
- Migration `0004_remove_separate_experience_character` removes the obsolete independent character-preference column. Migration `0003` remains in migration history only.

## Deferred phone-number binding
- Current registration uses username and password, with optional email; phone numbers are not requested or stored.
- No phone verification, phone registration, or phone binding UI/API is implemented in this version.
- Keep account identity extensible so a separately verified phone-number binding can be added later without making phone numbers mandatory.
