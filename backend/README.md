# Backend

Python 3.12+, FastAPI and Pydantic.

## Development-stage storage

The application currently uses a local JSON file through `app/storage.py`. No database engine, database schema, or SQLite file is created during startup. The default account data file is `backend/data/users.json`, which is excluded from Git.

The storage adapter is deliberately isolated. API routes and authorization rules do not know whether data is stored in JSON or a future database.

## Local owner account

On first launch, open the app in Safari on the Mac running the server. If no owner exists, a localhost-only first-run screen creates Leon's super-admin account and immediately signs in. The setup endpoint checks both the client address and local host/origin, and can succeed only once. The password is stored only as an Argon2 hash. The `python bootstrap_admin.py` script remains available as a manual recovery option.

The owner username is fixed as `Leon`. Only Leon can hold the `super_admin` role. Ordinary administrators cannot grant or transfer that role.

## Final database stage

SQLite is deferred until the application features and data contracts are complete. At that stage, a migration/import tool will move the local JSON records into the final database after backup and verification.
