# Deployment Guide

Frontend and backend are **separate apps** deployed independently.

```
┌─────────────────────┐         ┌─────────────────────┐
│  Vercel (Frontend)  │  HTTPS  │  Render (Backend)   │
│  React static SPA   │ ──────► │  FastAPI + SQLite   │
│  your-app.vercel.app│         │  api.onrender.com   │
└─────────────────────┘         └─────────────────────┘
```

---

## 1. Deploy backend (Render — recommended)

### Option A: Blueprint (Docker)

1. Push repo to GitHub.
2. [Render Dashboard](https://dashboard.render.com) → **New** → **Blueprint** → connect repo.
3. Uses root [`render.yaml`](../render.yaml) — builds [`backend/Dockerfile`](../backend/Dockerfile).

### Option B: Manual web service

| Setting | Value |
|---------|--------|
| Root Directory | `backend` |
| Runtime | Docker *or* Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 2` |
| Health Check | `/health` |

### Backend environment variables

```env
GEMINI_API_KEY=your_key
TAVILY_API_KEY=your_key
CORS_ORIGINS=https://your-frontend.vercel.app
WORKER_MODE=embedded
STORAGE_PATH=/app/storage
```

> **Important:** `CORS_ORIGINS` must include your exact Vercel URL (no trailing slash).

Copy your Render URL, e.g. `https://research-ppt-api.onrender.com`.

---

## 2. Deploy frontend (Vercel)

1. [Vercel](https://vercel.com) → **Add New Project** → import GitHub repo.
2. **Root Directory:** `frontend`
3. Framework: Vite (auto-detected from `vercel.json`)
4. **Environment variable (Production):**

   | Name | Value |
   |------|--------|
   | `VITE_API_URL` | `https://research-ppt-api.onrender.com` |

5. Deploy.

The SPA talks to the API using `VITE_API_URL` (set at **build time** — redeploy after changing).

---

## 3. Docker (self-hosted / VPS)

### Production stack (nginx + API + worker + Redis)

```bash
cp backend/.env.example backend/.env
# Edit: API keys, CORS_ORIGINS=http://YOUR_SERVER_IP

docker compose -f docker-compose.prod.yml up --build -d
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost |
| API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |

Build frontend with custom API URL:

```bash
docker compose -f docker-compose.prod.yml build \
  --build-arg VITE_API_URL=https://api.yourdomain.com frontend
```

### Dev only (hot reload)

```bash
docker compose -f docker-compose.dev.yml up
```

---

## 4. Checklist before going live

- [ ] `CORS_ORIGINS` on backend includes frontend URL
- [ ] `VITE_API_URL` on Vercel points to backend URL (https)
- [ ] `GEMINI_API_KEY` and `TAVILY_API_KEY` set on Render
- [ ] Hit `https://your-api.onrender.com/health` → `"status": "ok"`
- [ ] Generate a test deck from production frontend
- [ ] Render free tier: service sleeps after inactivity (cold start ~30s)

---

## 5. Optional: separate worker (scale)

For heavy load, enable Redis + worker in `docker-compose.prod.yml` or Render:

```env
REDIS_URL=redis://...
WORKER_MODE=external
```

Deploy a second Render **Background Worker** with start command:

```bash
python -m app.worker
```

API service sets `WORKER_MODE=external` and only enqueues jobs.

---

## 6. Database at scale

Default: SQLite file in `STORAGE_PATH` (fine for demos).

Production:

```env
DATABASE_URL=postgresql://user:pass@host:5432/dbname
```

Use Supabase or Neon PostgreSQL — no code changes required.

---

## Project layout (deployment)

```
ppt-generator/
├── frontend/          → Deploy to Vercel (root: frontend)
│   ├── Dockerfile     → Optional: nginx static image
│   ├── vercel.json
│   └── .env.production.example
├── backend/           → Deploy to Render (root: backend)
│   ├── Dockerfile
│   └── .env.example
├── render.yaml        → Render blueprint (backend)
├── docker-compose.prod.yml
└── docker-compose.dev.yml
```

Frontend and backend **never share a process** in production — only HTTPS API calls connect them.
