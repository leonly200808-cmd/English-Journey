# Backend

Python 3.12+, FastAPI, SQLAlchemy and SQLite.

Setup:

    python3 -m venv .venv
    .venv/bin/pip install -e ".[dev]"

Initialize the first administrator locally:

    .venv/bin/python bootstrap_admin.py

The script prompts twice for the agreed initial password and stores only its Argon2 hash.

Run:

    .venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
