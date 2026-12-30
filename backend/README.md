# Backend

Python 3.12+, FastAPI and Pydantic.

## Development-stage storage

The application currently uses a local JSON file through `app/storage.py`. No database engine, database schema, or SQLite file is created during startup. The default account data file is `backend/data/users.json`, which is excluded from Git.

The storage adapter is deliberately isolated. API routes and authorization rules do not know whether data is stored in JSON or a future database.

## Local owner account

Run the local bootstrap script when you are ready to create the owner account. It prompts for the password twice, stores only an Argon2 hash in the local JSON file, and never writes the password into source code or GitHub.

The owner username is fixed as `Leon`. Only Leon can hold the `super_admin` role. Ordinary administrators cannot grant or transfer that role.

## Final database stage

SQLite is deferred until the application features and data contracts are complete. At that stage, a migration/import tool will move the local JSON records into the final database after backup and verification.
