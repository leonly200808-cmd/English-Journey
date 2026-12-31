# Backend

Python 3.12+, FastAPI and Pydantic.

## Development-stage storage

The application uses a local JSON file through `app/storage.py`. The default account data file is `backend/data/users.json`, which is excluded from Git. No database migration or data reset is performed when the server starts.

## Accounts

- Leon is the reserved `super_admin` account.
- New learners can register from the login screen. Public registration always creates the `learner` role.
- Leon can create and manage additional accounts from the in-app user management panel.
- Passwords are stored as Argon2 hashes. Never commit credentials or local account data.

## Start and restart

From the repository root, double-click `Start-English-Journey.command` in Finder. It restarts only English Journey processes already using this repository's backend/frontend directories, starts the API and Vite client, checks that the public registration route is loaded, and opens Safari.

Logs are written to `~/Library/Logs/EnglishJourney/`. If a different application is using port 8000 or 5173, the launcher stops safely instead of terminating an unrelated process.

For manual development, run Uvicorn from this directory with:

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
