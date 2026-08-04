# GitHub Developer Analytics Platform

Analyze GitHub profiles, repositories, technology stacks, and developer growth — with head-to-head developer comparison and an improvement roadmap.

## Tech Stack

- **Frontend**: Next.js 16 (App Router, React 19, Tailwind CSS 4, Recharts)
- **Backend**: Python, FastAPI, SQLAlchemy
- **Database**: SQLite (dev) / PostgreSQL (production)
- **Analytics**: GitHub REST API v3

## Local Development

1. **Backend** (FastAPI on port 8000):

   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env   # set GITHUB_TOKEN (optional, avoids API rate limits)
   uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```

2. **Frontend** (Next.js on port 3000, proxies `/api` to the backend):

   ```bash
   cd web
   npm install
   npm run dev
   ```

   Open http://localhost:3000

## API Endpoints

- `GET /api/profile/{username}` — developer score, technology stack, repo quality
- `GET /api/repositories/{username}` — repository analytics and language distribution
- `GET /api/compare/{user1}/{user2}` — head-to-head developer comparison
- `GET /api/improvement/{username}` — gap analysis vs top developers and improvement roadmap

## Features

- Profile analysis with a 5-factor developer score (repo quality, activity, stars, followers, consistency)
- Repository analytics with quality scores and language breakdowns
- Side-by-side developer comparison (radar chart, verdict, shared tech stack)
- Improvement suggestions benchmarked against top GitHub profiles
- Shareable deep links (`/profile?u=name`, `/compare?a=name&b=name`)

## Deployment

- **Frontend**: Vercel (import repo, set `API_BASE_URL` to the hosted backend)
- **Backend**: Render / Railway (run `uvicorn backend.main:app`, set `GITHUB_TOKEN`)
