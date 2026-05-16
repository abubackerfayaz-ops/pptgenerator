# Scaling Guide

## Architecture

```
                    ┌─────────────┐
                    │   Vercel    │
                    │  (Frontend) │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │  FastAPI    │  ← stateless, scale horizontally
                    │  (N replicas)│
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──────┐ ┌───▼───┐ ┌─────▼─────┐
       │   Redis     │ │ SQLite│ │  Workers  │
       │   (queue)   │ │ / PG  │ │  (M pods) │
       └─────────────┘ └───────┘ └───────────┘
```

## Layers

| Layer | Local dev | Production scale |
|-------|-----------|------------------|
| **Storage** | SQLite (WAL mode) | PostgreSQL via `DATABASE_URL` |
| **Job queue** | Thread pool (`WORKER_MODE=embedded`) | Redis + worker pods |
| **API** | Single uvicorn process | Multiple workers / replicas |
| **Frontend** | Vite dev | Vercel CDN + lazy-loaded routes |
| **Rate limit** | 60 req/min per IP | Tune `RATE_LIMIT_PER_MINUTE` |

## Environment variables

```env
DATABASE_URL=postgresql://user:pass@host/db
REDIS_URL=redis://redis:6379/0
WORKER_MODE=external
MAX_WORKERS=4
RATE_LIMIT_PER_MINUTE=120
```

## Run scaled stack locally

```bash
docker compose up
```

- API: http://localhost:8000
- Worker consumes Redis queue
- SQLite/Postgres persists jobs

## API pagination

```
GET /api/v1/presentations?page=1&limit=20&q=quantum
```

Response: `{ items, total, page, limit, pages }`

## Horizontal scaling checklist

1. Set `DATABASE_URL` to PostgreSQL (Supabase/Neon).
2. Set `REDIS_URL` and `WORKER_MODE=external`.
3. Deploy API with `--workers 2` or multiple Render instances.
4. Deploy `python -m app.worker` as separate service (scale replicas).
5. Mount shared storage (S3) for PPTX exports instead of local disk.
6. Point `VITE_API_URL` to load-balanced API URL.

## Frontend optimizations

- Route-level code splitting (`React.lazy`)
- API client with timeout + retry
- Server-side pagination + debounced search
- Short cache headers on list endpoints
