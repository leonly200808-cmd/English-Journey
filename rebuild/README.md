# English Journey — clean rebuild

This directory contains the clean implementation. The legacy application remains untouched on this branch until the new system is verified.

## Phase 1: account foundation
- FastAPI backend
- SQLite database created from the new schema
- Argon2 password hashing
- Leon bootstrap as the sole initial super administrator
- Session-based authentication
- Super-admin account management

The initial administrator password is supplied locally through `INITIAL_ADMIN_PASSWORD`; secrets are never committed to Git.