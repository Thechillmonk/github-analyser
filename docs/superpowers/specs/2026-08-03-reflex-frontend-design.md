# Reflex Frontend Revamp — Design

Date: 2026-08-03
Status: Approved (user)

## Goal

Replace the Streamlit frontend (`frontend/app.py`) with a Reflex-based web app written in pure Python. Keep all four existing features and the FastAPI backend unchanged. Enable hosting via GitHub + Reflex Cloud.

## Architecture

- **Backend**: untouched FastAPI at `/api` (endpoints: `/profile/{u}`, `/repositories/{u}`, `/compare/{a}/{b}`, `/improvement/{u}`).
- **Frontend**: new Reflex app in `reflex_app/`, pure Python, calling the FastAPI API via async `httpx`.
- Old `frontend/app.py` remains in the repo until the Reflex app is verified working, then removed.

## Layout

```
reflex_app/
  rxconfig.py            # app config, api_url=http://127.0.0.1:8000
  app/ (package name: github_analyser)
    __init__.py
    state.py             # shared state: username fields, fetch handlers, loading/error flags
    api.py               # httpx client wrapping the 4 backend endpoints
    pages/
      home.py            # hero, feature cards, quick links
      profile.py         # user card, score breakdown, radar (Plotly), tech stack
      repositories.py    # quality charts, stars-vs-forks, language distribution
      compare.py         # two-user head-to-head, radar comparison, table
      improve.py         # gap analysis, improvement roadmap, benchmark table
    components/
      layout.py          # navbar, footer, theme helpers
      cards.py           # stat card, score bar, section header, user card, pill badges
  requirements.txt       # reflex + httpx
```

## Pages & Data

1. **Home**: app intro, 4 feature cards linking to pages, input to jump straight to a profile.
2. **Profile**: GET `/api/profile/{u}` → avatar/name/bio, total score with breakdown bars, radar chart of score factors, repository quality list, technology stack pills.
3. **Repositories**: GET `/api/repositories/{u}` → table with quality scores, stars-vs-forks scatter, language distribution pie, quality histogram.
4. **Compare**: GET `/api/compare/{a}/{b}` → two user cards, score radar overlay, head-to-head stat table.
5. **Improve**: GET `/api/improvement/{u}` → improvement score, 4 gap bars vs benchmark, suggestions as priority cards, benchmark table of top developers.

## Behavior

- Async `httpx` calls from Reflex events with `is_loading` flags and error handling (invalid username / API error → inline error message, not a crash).
- Usernames validated (basic: non-empty, no spaces/slashes).
- State per page stored on the shared app state to survive navigation.

## Visual Design

- Dark glassmorphism theme: near-black background (`#0A0A0F`), glass cards with blur, accent amber (`#F59E0B`).
- Typography: Space Grotesk for headings, Inter for body (Google Fonts, as in current app).
- Charts via `rx.plotly` (Plotly figures built server-side in Python).
- Responsive: grid layouts that stack on narrow screens.

## Deployment

- Push repo to GitHub (must `git init` + first commit first — not yet a git repo).
- `reflex deploy` → Reflex Cloud free tier.
- Optional `.github/workflows/deploy.yml` using `reflex-dev/reflex-deploy-action@v1` with `REFLEX_AUTH_TOKEN` / `REFLEX_PROJECT_ID` secrets for auto-deploy on push to `main`.

## Out of Scope

- Auth / user accounts
- Caching / DB history UI
- Changing backend endpoints
- Mobile apps

## Testing

- Manual: run backend (`uvicorn backend.main:app`), run `reflex run`, exercise all 5 pages against real GitHub usernames and an invalid username for error states.
