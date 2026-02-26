# Financial Document Analyzer

## Implemented Bonus Features

1. Queue worker model (concurrent request handling)
- Added Celery + Redis queueing for async analysis jobs.
- `/analyze` now enqueues work instead of blocking on a long LLM call.
- Added dedicated worker process in `worker.py` to process jobs concurrently.

2. Database integration (results + user data)
- Added SQLAlchemy + SQLite persistence in `db.py`.
- Stores job metadata and user data (`user_id`, query, filename, timestamps, status, result, errors).
- Added APIs to fetch job result/status and list jobs by user.

## Core Fixes Already Included

- Deterministic bug fixes across agent/task/tool/api wiring.
- Prompt quality improvements for grounded and efficient responses.
- Better upstream error mapping for quota/auth/provider failures.

## Setup

```bash
pip install -r requirements.txt
```

Use a single `.env` file with:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=openai/gpt-4o-mini
SERPER_API_KEY=your_serper_key_here
REDIS_URL=redis://localhost:6379/0
DATABASE_URL=sqlite:///./analysis.db
```

`SERPER_API_KEY` is optional.

## Run

1. Start Redis (example with Docker):

```bash
docker run --name fin-redis -p 6379:6379 -d redis:7
```

2. Start API server:

```bash
uvicorn main:app --reload
```

3. Start Celery worker:

```bash
celery -A worker.celery_app worker --loglevel=info --pool=solo
```

## API Documentation

### `GET /`
Health check.

### `POST /analyze`
Enqueue an async analysis job.

Form fields:
- `file` (required): PDF
- `query` (optional): analysis query
- `user_id` (optional): user identifier for grouping jobs

Response:

```json
{
  "status": "queued",
  "job_id": "uuid",
  "query": "...",
  "user_id": "optional-user-id"
}
```

### `GET /jobs/{job_id}`
Get full status/result for one job.

Response includes:
- `status`: `queued | processing | completed | failed`
- `analysis` when completed
- `error` when failed
- timestamps

### `GET /users/{user_id}/jobs`
List all jobs for a user (newest first).

## Quick Test

Submit:

```bash
curl -X POST "http://127.0.0.1:8000/analyze" -F "file=@data/TSLA-Q2-2025-Update.pdf" -F "query=Top risks and margins" -F "user_id=user-123"
```

Check status:

```bash
curl "http://127.0.0.1:8000/jobs/<job_id>"
```
