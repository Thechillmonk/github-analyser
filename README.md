# GitHub Developer Analytics Platform

Analyze GitHub profiles, repositories, contribution patterns, technology stacks, and generate developer insights.

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, Pydantic
- **Database**: PostgreSQL
- **Frontend**: Streamlit
- **Analytics**: Pandas, NumPy
- **Visualization**: Plotly
- **Deployment**: Docker

## Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure environment variables in `.env`
4. Start PostgreSQL database
5. Run backend: `uvicorn backend.main:app --reload`
6. Run frontend: `streamlit run frontend/app.py`

## API Endpoints

- `GET /api/profile/{username}` - Fetch GitHub profile analytics
- `GET /api/repositories/{username}` - Fetch repository analytics
- `GET /api/compare/{user1}/{user2}` - Compare two developers

## Features

- Developer scoring algorithm
- Repository quality analysis
- Technology stack detection
- Interactive dashboards
- Developer comparison
