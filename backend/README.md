# Backend

Python 3.12+, FastAPI and Pydantic.

## Development-stage storage

The application currently uses a local JSON file through `app/storage.py`. No database engine, database schema, or SQLite file is created during startup. The default account data file is `backend/data/users.json`, which is excluded from Git.

The storage adapter is deliberately isolated. API routes and authorization rules do not know whether data is stored in JSON or a future database.

## Local owner account

The owner username is fixed as `Leon`. Only Leon can hold the `super_admin` role. Ordinary administrators cannot grant or transfer that role.

When an existing `backend/data/users.json` is present, the rebuilt authentication system reads the existing account records in place. It preserves user IDs, password hashes, learning evidence, diagnostic results, vocabulary lookup history, preferences, and story identity; it does not reset Leon's password or create a replacement account store.

For a genuinely new installation with no Leon account, run `python bootstrap_admin.py` from the backend directory in the local terminal. The script prompts for a new password, creates Leon only if the account does not already exist, and refuses to reset an existing owner. The password is stored only as an Argon2 hash. There is no first-run browser setup screen in the current authentication UI.

## Final database stage

SQLite is deferred until the application features and data contracts are complete. At that stage, a migration/import tool will move the local JSON records into the final database after backup and verification.
