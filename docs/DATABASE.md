# Final Database Plan (Deferred)

No database is created or initialized during the current development stage.

## Current development storage
Accounts and login sessions use a local JSON file through the backend storage adapter. The runtime file is excluded from Git and is created only when a local account is provisioned. API routes do not depend on the file format.

## Final database stage
After the application features and data contracts are complete:
1. Design and review the final SQLite schema.
2. Add migrations and a SQLite storage adapter.
3. Add a verified importer from the local JSON data file.
4. Back up the source file before import.
5. Verify account counts, role assignments, password hashes, and session invalidation.
6. Switch the application to SQLite only after verification.

The final database must not be created prematurely during feature development.
