# Vibe TODO (Flask + HTMX)

Server-rendered TODO app with Tasks + Subtasks, designed to expand later (AI-generated task import via JSON, auth, etc.).

## Quickstart

Create a virtualenv and install deps (choose one):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Initialize DB and run migrations:

```bash
alembic upgrade head
```

Run the server:

```bash
export FLASK_APP=app:create_app
export FLASK_ENV=development
flask --app app:create_app run --debug
```

Then open:
- `http://127.0.0.1:5000/dashboard`

## JSON import format

```json
{
  "tasks": [
    {
      "title": "Plan week",
      "description": "Review priorities",
      "priority": "high",
      "due_date": "2025-12-20",
      "subtasks": [{ "title": "Write plan" }, { "title": "Share with team" }]
    }
  ]
}
```


