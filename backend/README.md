# Backend

Python API service for English Journey.

## Development

Use Python 3.12 or newer. Create a virtual environment in this directory, install the project with its development extra, then run the API with Uvicorn.

Setup commands:
- python3 -m venv .venv
- source .venv/bin/activate
- python -m pip install -e ".[dev]"
- uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Health endpoint: GET /api/health.

Run tests with pytest. Do not place local databases or secrets in this directory or commit them.
