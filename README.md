# Autonomous AI Research & Presentation Intelligence Platform

**Repository:** [github.com/abubackerfayaz-ops/pptgenerator](https://github.com/abubackerfayaz-ops/pptgenerator)

**One-line pitch:** An AI-powered multi-agent system that autonomously researches topics, verifies information, generates structured presentations with charts and speaker notes, and exports deployment-ready PPTX/PDF files.

## Features

- **Multi-agent pipeline** — Research, Summarizer, Slide Planner, Visual, Speaker, Reviewer
- **Smart PPT generation** — Title, agenda, content, charts, references, speaker notes
- **Presentation modes** — Academic, Startup, Corporate, Technical, Research Paper, Investor
- **AI theme engine** — Modern, Dark, Minimal, Academic, Corporate
- **Citation & verification** — Sources panel + reviewer flags
- **Voice practice** — Confidence, filler words, pacing analysis
- **Exports** — PPTX and PDF

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React, Vite, Tailwind CSS, Framer Motion, Recharts |
| Backend | FastAPI, python-pptx, matplotlib |
| AI | Google Gemini API |
| Search | Tavily or SerpAPI |
| Database | Supabase (optional) |
| Hosting | Vercel + Render |

## Architecture

See [docs/architecture.md](docs/architecture.md) and [docs/api-flow.md](docs/api-flow.md).

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy .env.example .env   # add GEMINI_API_KEY, TAVILY_API_KEY
python run.py
```

API: http://localhost:8000 — docs at `/docs`

### Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

App: http://localhost:3000 (Vite default; also works on :5173 if you set `PORT=5173`)

### Docker

```bash
docker compose up
```

## Environment Variables

**Backend** (`backend/.env`):

- `GEMINI_API_KEY` — Google AI Studio
- `TAVILY_API_KEY` or `SERPAPI_KEY` — web research
- `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` — optional persistence
- `CORS_ORIGINS` — default `http://localhost:5173`

**Frontend** (`frontend/.env`):

- `VITE_API_URL` — default `http://localhost:8000`

**`GEMINI_API_KEY` is required** for generation. Web search uses Tavily/SerpAPI when configured; otherwise research uses limited fallback results.

**Quick test:** `POST http://127.0.0.1:8000/generate` with body `{"topic":"Artificial Intelligence"}`.

## Deployment (separate frontend + backend)

| App | Host | Root folder |
|-----|------|-------------|
| **Frontend** | [Vercel](https://vercel.com) | `frontend/` |
| **Backend** | [Render](https://render.com) | `backend/` |

1. Deploy **backend** first → copy API URL (e.g. `https://xxx.onrender.com`)
2. Deploy **frontend** with `VITE_API_URL=<your-api-url>`
3. Set backend `CORS_ORIGINS=<your-vercel-url>`

Full step-by-step: **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)**

```bash
# Self-hosted (Docker)
docker compose -f docker-compose.prod.yml up --build -d
```

## Resume Title

> Multi-Agent AI Presentation Intelligence System

## Limitations & Responsible AI

- Verify factual claims against cited sources before academic or business use.
- Reviewer agent flags slides that may need additional citations.
- Mock mode uses sample data when API keys are not configured.

## Scalability

The platform is built for growth:

- **SQLite** (local) → **PostgreSQL** via `DATABASE_URL`
- **Embedded workers** (thread pool) → **Redis queue** + separate worker pods
- **Paginated API** — `GET /api/v1/presentations?page=1&limit=20&q=search`
- **Rate limiting** — configurable per IP
- **Frontend** — lazy-loaded routes, API retry/timeout, server-side pagination

See [docs/scaling.md](docs/scaling.md) for production deployment.

```bash
# Scaled local stack (API + Redis + worker)
docker compose up
```

## Future Scope

- Supabase Realtime collaboration
- S3-backed export storage for multi-instance APIs
- Full pptx-to-pdf via LibreOffice headless
