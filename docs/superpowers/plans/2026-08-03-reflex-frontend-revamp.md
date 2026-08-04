# Reflex Frontend Revamp Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Streamlit frontend with a pure-Python Reflex web app that consumes the existing FastAPI backend, keeping all four features, then verify end-to-end and add a Reflex Cloud deploy workflow.

**Architecture:** A new `reflex/` directory (Reflex app name `github_analyser`) with typed pydantic models in `models.py`, a shared `state.py` holding page inputs/results/loading/error (results stored as typed models), an `api.py` httpx client hitting the existing FastAPI backend (`/api/...`), reusable components in `components.py`, and one page module per feature. Pages use per-page `State` subclasses whose `@rx.var` computed properties build Plotly figures at runtime — Reflex requires figures to flow to `rx.plotly(data=...)` as state-driven Vars (verified on Reflex 0.9.7). The FastAPI backend is untouched.

**Tech Stack:** Reflex 0.9.x, httpx, Plotly, pydantic v2, pytest (+ pytest-asyncio). Backend runs at `http://127.0.0.1:8000` (existing FastAPI, SQLite). Node >= 18 required for the Reflex dev server (available: v26).

## Global Constraints

- Backend endpoints and their JSON shapes are FIXED — do not modify anything under `backend/`:
  - `GET /api/profile/{u}` → `{"profile": {..., "login","name","avatar_url","bio","followers","following","public_repos"}, "developer_score": {"repository_quality","repository_quality_detail","activity","activity_detail","stars","stars_detail","followers","followers_detail","consistency","consistency_detail","total_score","max_score"}, "repositories": [{"name","stars","forks","language","commits_count","contributors_count","quality_score",...}], "technologies": {"Lang": count}}`
  - `GET /api/repositories/{u}` → `{"repositories": [{"name","stars","forks","language","commits","contributors","quality_score"}]}`
  - `GET /api/compare/{a}/{b}` → `{"user1": {"username","profile","score","repositories"}, "user2": {...}}` (`score` is the full developer_score dict; `repositories` is a count)
  - `GET /api/improvement/{u}` → `{"user": {...,"score","technologies"}, "benchmarks": [...], "avg_benchmark": {...}, "gaps": {"followers"|"public_repos"|"total_stars"|"quality": {"user","benchmark","gap","pct"}}, "suggestions": [{"category","priority","title","current","target","tips":[...]}], "improvement_score": int}`
- `API_BASE_URL` env var controls the backend base URL; default `http://127.0.0.1:8000/api`. Read at runtime from env so Reflex Cloud can override it.
- Dark theme: bg `#0A0A0F`-style dark Radix theme, amber accent (`rx.color("amber", 9)`), fonts Space Grotesk (headings) + Inter (body).
- All new code goes under `reflex/`. No hand-authored JS/TS.
- Every page handles three states: idle (prompt), loading (spinner), error (inline message) — never crash.
- Plotly figures MUST be built inside `@rx.var` computed properties (returning `go.Figure`) and passed via `rx.plotly(data=<var>)`. Never call non-trivial Python functions on Vars at page build time.
- Reflex dict Vars support `rx.foreach(dict_var, lambda item: ...)` where `item[0]` is the key and `item[1]` the typed value — `.items()` is NOT available on Vars.
- Old `frontend/app.py` is NOT deleted until Task 10 verification passes.
- Keep commits small and per-task; no commit contains broken tests.

---

### Task 1: Scaffold the Reflex app

**Files:**
- Create: `reflex/rxconfig.py`
- Create: `reflex/requirements.txt`
- Create: `reflex/github_analyser/__init__.py`
- Create: `reflex/github_analyser/app.py`
- Create: `reflex/github_analyser/pages/__init__.py`, `pages/home.py`, `pages/profile.py`, `pages/repositories.py`, `pages/compare.py`, `pages/improve.py`
- Create: `reflex/tests/__init__.py`
- Create: `reflex/pyproject.toml`
- Modify: `requirements.txt` (repo root) — append `reflex>=0.9.7`

**Interfaces:**
- Produces: package `github_analyser` with `app = rx.App(...)` that imports `from . import pages` (empty page modules for now).

- [ ] **Step 1: Create `reflex/rxconfig.py`**

```python
import reflex as rx

config = rx.Config(
    app_name="github_analyser",
    api_url="http://127.0.0.1:8000",
)
```

- [ ] **Step 2: Create `reflex/requirements.txt`**

```
reflex>=0.9.7
httpx>=0.25
plotly>=5.18
pydantic>=2.9
```

- [ ] **Step 3: Create empty package files** — `reflex/github_analyser/__init__.py` and `reflex/github_analyser/pages/__init__.py` are empty; each page module contains only a docstring:

```python
"""Home page (filled in Task 5)."""
```

- [ ] **Step 4: Create `reflex/github_analyser/app.py`**

```python
import reflex as rx

from github_analyser import pages

app = rx.App(
    theme=rx.theme(appearance="dark", accent_color="amber", gray_color="gray"),
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap",
    ],
)
```

- [ ] **Step 5: Create `reflex/pyproject.toml`**

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
pythonpath = [".."]
```

Note: `pythonpath = [".."]` so `pytest` run from `reflex/` can import `github_analyser`.

- [ ] **Step 6: Install deps and verify import**

```bash
.venv/bin/pip install reflex httpx plotly pydantic pytest pytest-asyncio
cd reflex && ../.venv/bin/python -c "import github_analyser.app; print('app OK')"
```

Expected: prints `app OK`.

- [ ] **Step 7: Append to root `requirements.txt`**

```
reflex>=0.9.7
```

- [ ] **Step 8: Commit**

```bash
git add requirements.txt reflex && git commit -m "feat: scaffold Reflex frontend app"
```

---

### Task 2: API client + typed models with tests

**Files:**
- Create: `reflex/github_analyser/api.py`
- Create: `reflex/github_analyser/models.py`
- Test: `reflex/tests/test_api.py`, `reflex/tests/test_models.py`

**Interfaces:**
- Produces:
  - `def validate_username(name: str) -> str | None`
  - `class ApiError(Exception)`
  - `def make_client() -> httpx.AsyncClient` — base_url from env `API_BASE_URL` default `http://127.0.0.1:8000/api`, timeout 30s
  - `async def api_get(client, path: str) -> dict` — raises `ApiError`
  - `async def get_profile(client, username) -> dict`
  - `async def get_repositories(client, username) -> dict`
  - `async def get_compare(client, user1, user2) -> dict`
  - `async def get_improvement(client, username) -> dict`
  - Pydantic models, all with safe defaults (`""`/`0`/`[]`/`{}`) and `extra="ignore"` so extra GitHub fields are dropped:
    - `ProfileSchema`, `DeveloperScoreSchema`, `RepoSchema` (keys `commits_count`,`contributors_count`), `ProfilePayload` (`profile`,`developer_score`,`repositories`,`technologies`)
    - `RepoAnalyticsSchema` (keys `commits`,`contributors`), `ReposPayload`, `RepoStatsSchema` (`total`,`stars`,`languages`)
    - `CompareUserSchema`, `ComparePayload`
    - `BenchmarkSchema`, `GapSchema`, `SuggestionSchema`, `ImprovementUserSchema`, `ImprovePayload`

- [ ] **Step 1: Write the failing tests**

`reflex/tests/test_api.py`:

```python
import httpx
import pytest

from github_analyser.api import ApiError, api_get, get_compare, get_improvement, get_profile, get_repositories, validate_username


def make_mock_client(json_body, status_code=200):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, json=json_body)

    return httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://test/api")


def test_validate_username_ok():
    assert validate_username("torvalds") is None


@pytest.mark.parametrize("bad", ["", "a b", "a/b", "a\\b", "a@b"])
def test_validate_username_rejects(bad):
    assert validate_username(bad) is not None


async def test_api_get_success():
    client = make_mock_client({"profile": {"followers": 10}})
    data = await api_get(client, "/profile/torvalds")
    assert data["profile"]["followers"] == 10


async def test_api_get_http_error_raises():
    client = make_mock_client({"detail": "boom"}, status_code=400)
    with pytest.raises(ApiError):
        await api_get(client, "/profile/nope")


async def test_get_compare_path():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        return httpx.Response(200, json={"user1": {}, "user2": {}})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://test/api")
    await get_compare(client, "torvalds", "gaearon")
    assert seen["url"].endswith("/compare/torvalds/gaearon")


async def test_get_profile_parses():
    client = make_mock_client({"profile": {"login": "torvalds"}, "technologies": {"Python": 2}})
    data = await get_profile(client, "torvalds")
    assert data["technologies"]["Python"] == 2


async def test_get_repositories_parses():
    client = make_mock_client({"repositories": [{"name": "a", "stars": 1}]})
    data = await get_repositories(client, "torvalds")
    assert data["repositories"][0]["stars"] == 1


async def test_get_improvement_parses():
    client = make_mock_client({"improvement_score": 42})
    data = await get_improvement(client, "torvalds")
    assert data["improvement_score"] == 42
```

`reflex/tests/test_models.py`:

```python
from github_analyser.models import ComparePayload, ImprovePayload, ProfilePayload, ReposPayload


def test_profile_payload_defaults_empty():
    p = ProfilePayload()
    assert p.profile.followers == 0
    assert p.repositories == []
    assert p.developer_score.total_score == 0


def test_profile_payload_ignores_extra_keys():
    p = ProfilePayload.model_validate(
        {"profile": {"login": "x", "extra": 1}, "developer_score": {"total_score": 70}, "check_extra": True}
    )
    assert p.profile.login == "x"
    assert p.developer_score.total_score == 70


def test_repos_payload_uses_commit_keys():
    r = ReposPayload.model_validate({"repositories": [{"name": "a", "commits": 3}]})
    assert r.repositories[0].commits == 3


def test_compare_payload():
    c = ComparePayload.model_validate(
        {
            "user1": {"username": "u1", "repositories": 5, "profile": {"login": "u1"}},
            "user2": {"username": "u2", "repositories": 2, "profile": {}},
        }
    )
    assert c.user1.repositories == 5
    assert c.user2.username == "u2"


def test_improve_payload_gaps_and_suggestions():
    i = ImprovePayload.model_validate(
        {
            "user": {"username": "u"},
            "gaps": {"followers": {"pct": 50}},
            "suggestions": [{"title": "t", "tips": ["a", "b"]}],
            "improvement_score": 55,
        }
    )
    assert i.gaps["followers"].pct == 50
    assert i.suggestions[0].tips == ["a", "b"]
    assert i.improvement_score == 55
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd reflex && ../.venv/bin/python -m pytest tests/test_api.py tests/test_models.py -v
```

Expected: FAIL with `ModuleNotFoundError: github_analyser.api` / `github_analyser.models`.

- [ ] **Step 3: Write `reflex/github_analyser/api.py`**

```python
import os
import re

import httpx

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api")


class ApiError(Exception):
    pass


def validate_username(name: str) -> str | None:
    name = (name or "").strip()
    if not name:
        return "Please enter a GitHub username."
    if re.search(r"[\s/\\@]", name):
        return "Username must be a single GitHub handle (no spaces or slashes)."
    return None


def make_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=API_BASE_URL, timeout=30.0)


async def api_get(client: httpx.AsyncClient, path: str) -> dict:
    try:
        response = await client.get(path)
    except httpx.HTTPError as exc:
        raise ApiError(f"Could not reach the analytics API: {exc}") from exc
    if response.status_code != 200:
        detail = "Unknown error"
        try:
            detail = response.json().get("detail", "Unknown error")
        except Exception:
            pass
        raise ApiError(f"GitHub analysis failed: {detail}")
    return response.json()


async def get_profile(client: httpx.AsyncClient, username: str) -> dict:
    return await api_get(client, f"/profile/{username}")


async def get_repositories(client: httpx.AsyncClient, username: str) -> dict:
    return await api_get(client, f"/repositories/{username}")


async def get_compare(client: httpx.AsyncClient, user1: str, user2: str) -> dict:
    return await api_get(client, f"/compare/{user1}/{user2}")


async def get_improvement(client: httpx.AsyncClient, username: str) -> dict:
    return await api_get(client, f"/improvement/{username}")
```

- [ ] **Step 4: Write `reflex/github_analyser/models.py`**

```python
from pydantic import BaseModel, ConfigDict


class OrmModel(BaseModel):
    model_config = ConfigDict(extra="ignore")


class ProfileSchema(OrmModel):
    login: str = ""
    name: str = ""
    avatar_url: str = ""
    bio: str = ""
    followers: int = 0
    following: int = 0
    public_repos: int = 0


class DeveloperScoreSchema(OrmModel):
    repository_quality: int = 0
    repository_quality_detail: str = ""
    activity: int = 0
    activity_detail: str = ""
    stars: int = 0
    stars_detail: str = ""
    followers: int = 0
    followers_detail: str = ""
    consistency: int = 0
    consistency_detail: str = ""
    total_score: int = 0
    max_score: int = 100


class RepoSchema(OrmModel):
    """Item in /api/profile payload (uses commits_count/contributors_count)."""

    name: str = ""
    stars: int = 0
    forks: int = 0
    language: str | None = None
    commits_count: int = 0
    contributors_count: int = 0
    quality_score: int = 0


class ProfilePayload(OrmModel):
    profile: ProfileSchema = ProfileSchema()
    developer_score: DeveloperScoreSchema = DeveloperScoreSchema()
    repositories: list[RepoSchema] = []
    technologies: dict[str, int] = {}


class RepoAnalyticsSchema(OrmModel):
    """Item in /api/repositories payload (commits/contributors)."""

    name: str = ""
    stars: int = 0
    forks: int = 0
    language: str | None = None
    commits: int = 0
    contributors: int = 0
    quality_score: int = 0


class ReposPayload(OrmModel):
    repositories: list[RepoAnalyticsSchema] = []


class RepoStatsSchema(OrmModel):
    total: int = 0
    stars: int = 0
    languages: int = 0


class CompareUserSchema(OrmModel):
    username: str = ""
    profile: ProfileSchema = ProfileSchema()
    score: DeveloperScoreSchema = DeveloperScoreSchema()
    repositories: int = 0


class ComparePayload(OrmModel):
    user1: CompareUserSchema = CompareUserSchema()
    user2: CompareUserSchema = CompareUserSchema()


class BenchmarkSchema(OrmModel):
    username: str = ""
    avatar_url: str = ""
    followers: int = 0
    public_repos: int = 0
    total_stars: int = 0
    score: int = 0


class GapSchema(OrmModel):
    user: int = 0
    benchmark: int = 0
    gap: int = 0
    pct: int = 0


class SuggestionSchema(OrmModel):
    category: str = ""
    priority: str = "info"
    title: str = ""
    current: str = ""
    target: str = ""
    tips: list[str] = []


class ImprovementUserSchema(OrmModel):
    username: str = ""
    avatar_url: str = ""
    name: str = ""
    bio: str = ""
    followers: int = 0
    following: int = 0
    public_repos: int = 0
    total_stars: int = 0
    avg_quality: int = 0
    score: int = 0
    technologies: dict[str, int] = {}


class ImprovePayload(OrmModel):
    user: ImprovementUserSchema = ImprovementUserSchema()
    benchmarks: list[BenchmarkSchema] = []
    gaps: dict[str, GapSchema] = {}
    suggestions: list[SuggestionSchema] = []
    improvement_score: int = 0
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
cd reflex && ../.venv/bin/python -m pytest tests/test_api.py tests/test_models.py -v
```

Expected: ALL PASS.

- [ ] **Step 6: Commit**

```bash
git add reflex && git commit -m "feat: add API client and typed models with tests"
```

---

### Task 3: App state with tests

**Files:**
- Create: `reflex/github_analyser/state.py`
- Test: `reflex/tests/test_state.py`

**Interfaces:**
- Consumes: `api.py` (`validate_username`, `ApiError`, `make_client`, `get_*`); `models.py`.
- Produces: `class AppState(rx.State)` with:
  - Fields: `profile_user`, `repo_user`, `compare_user1`, `compare_user2`, `improve_user` (str, `""`); `profile_data: ProfilePayload = ProfilePayload()`, `repos_data: ReposPayload = ReposPayload()`, `repo_stats: RepoStatsSchema = RepoStatsSchema()`, `compare_data: ComparePayload = ComparePayload()`, `improve_data: ImprovePayload = ImprovePayload()`; `loading: bool = False`; `error: str = ""`.
  - `async def _fetch(self, endpoint: str, args: dict) -> dict` — sets `loading=True`, `error=""`, calls the matching `api.get_*` with `make_client()`, on `ApiError` sets `self.error = str(exc)` and returns `{}`, in `finally` closes client and sets `loading=False`.
  - Handlers `load_profile`, `load_repos`, `load_compare`, `load_improve` — each validates its username(s) (set `error` and return early if invalid), calls `_fetch`, then `self.<data_field> = <Payload>.model_validate(result)`. `load_repos` additionally computes `self.repo_stats = RepoStatsSchema(total=len(...), stars=sum(r.stars ...), languages=len({r.language or "unknown" ...}))` from the validated model.

- [ ] **Step 1: Write failing tests** — `reflex/tests/test_state.py`

```python
import httpx

from github_analyser import api
from github_analyser.models import (
    ComparePayload,
    ProfilePayload,
    ReposPayload,
    RepoStatsSchema,
)
from github_analyser.state import AppState


def _patch_client(monkeypatch, json_body, status_code=200):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, json=json_body)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://test/api")
    monkeypatch.setattr(api, "make_client", lambda: client)


async def test_load_profile_success(monkeypatch):
    _patch_client(monkeypatch, {"profile": {"followers": 5}, "technologies": {"Python": 2}})
    state = AppState()
    state.profile_user = "torvalds"
    await state.load_profile()
    assert state.loading is False
    assert state.error == ""
    assert state.profile_data.profile.followers == 5
    assert state.profile_data.technologies["Python"] == 2


async def test_load_profile_invalid_username(monkeypatch):
    _patch_client(monkeypatch, {})
    state = AppState()
    state.profile_user = "bad name"
    await state.load_profile()
    assert state.error != ""
    assert state.profile_data == ProfilePayload()


async def test_load_profile_api_error(monkeypatch):
    _patch_client(monkeypatch, {"detail": "nope"}, status_code=400)
    state = AppState()
    state.profile_user = "missinguser"
    await state.load_profile()
    assert state.error != ""
    assert state.loading is False
    assert state.profile_data == ProfilePayload()


async def test_load_repos_success_and_stats(monkeypatch):
    _patch_client(
        monkeypatch,
        {
            "repositories": [
                {"name": "a", "stars": 3, "language": "Python"},
                {"name": "b", "stars": 4, "language": None},
            ]
        },
    )
    state = AppState()
    state.repo_user = "torvalds"
    await state.load_repos()
    assert state.error == ""
    assert state.repo_stats == RepoStatsSchema(total=2, stars=7, languages=2)
    assert len(state.repos_data.repositories) == 2
    assert state.repos_data.repositories[0].stars == 3
    assert state.repos_data.repositories[0].language == "Python"


async def test_load_compare_success(monkeypatch):
    _patch_client(
        monkeypatch,
        {
            "user1": {"username": "torvalds", "repositories": 3, "profile": {}, "score": {"total_score": 70}},
            "user2": {"username": "gaearon", "repositories": 2, "profile": {}, "score": {"total_score": 55}},
        },
    )
    state = AppState()
    state.compare_user1 = "torvalds"
    state.compare_user2 = "gaearon"
    await state.load_compare()
    assert state.error == ""
    assert state.compare_data.user1.repositories == 3
    assert state.compare_data.user1.username == "torvalds"
    assert state.compare_data.user2.score.total_score == 55


async def test_load_compare_missing_second_user(monkeypatch):
    _patch_client(monkeypatch, {})
    state = AppState()
    state.compare_user1 = "torvalds"
    state.compare_user2 = ""
    await state.load_compare()
    assert state.error != ""


async def test_load_improve_success(monkeypatch):
    _patch_client(monkeypatch, {"improvement_score": 55, "user": {"username": "torvalds"}})
    state = AppState()
    state.improve_user = "torvalds"
    await state.load_improve()
    assert state.error == ""
    assert state.improve_data.improvement_score == 55
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd reflex && ../.venv/bin/python -m pytest tests/test_state.py -v
```

Expected: FAIL with `ModuleNotFoundError: github_analyser.state`.

- [ ] **Step 3: Write `reflex/github_analyser/state.py`**

```python
import reflex as rx

from . import api
from .models import (
    ComparePayload,
    ImprovePayload,
    ProfilePayload,
    ReposPayload,
    RepoStatsSchema,
)


class AppState(rx.State):
    profile_user: str = ""
    repo_user: str = ""
    compare_user1: str = ""
    compare_user2: str = ""
    improve_user: str = ""

    profile_data: ProfilePayload = ProfilePayload()
    repos_data: ReposPayload = ReposPayload()
    repo_stats: RepoStatsSchema = RepoStatsSchema()
    compare_data: ComparePayload = ComparePayload()
    improve_data: ImprovePayload = ImprovePayload()

    loading: bool = False
    error: str = ""

    async def _fetch(self, endpoint: str, args: dict) -> dict:
        self.loading = True
        self.error = ""
        client = api.make_client()
        try:
            return await getattr(api, endpoint)(client, **args)
        except api.ApiError as exc:
            self.error = str(exc)
            return {}
        finally:
            await client.aclose()
            self.loading = False

    async def load_profile(self) -> None:
        issue = api.validate_username(self.profile_user)
        if issue:
            self.error = issue
            return
        payload = await self._fetch("get_profile", {"username": self.profile_user})
        self.profile_data = ProfilePayload.model_validate(payload)

    async def load_repos(self) -> None:
        issue = api.validate_username(self.repo_user)
        if issue:
            self.error = issue
            return
        payload = await self._fetch("get_repositories", {"username": self.repo_user})
        self.repos_data = ReposPayload.model_validate(payload)
        repos = self.repos_data.repositories
        self.repo_stats = RepoStatsSchema(
            total=len(repos),
            stars=sum(r.stars for r in repos),
            languages=len({r.language or "unknown" for r in repos}),
        )

    async def load_compare(self) -> None:
        issue = api.validate_username(self.compare_user1) or api.validate_username(self.compare_user2)
        if issue:
            self.error = issue
            return
        payload = await self._fetch(
            "get_compare",
            {"user1": self.compare_user1, "user2": self.compare_user2},
        )
        self.compare_data = ComparePayload.model_validate(payload)

    async def load_improve(self) -> None:
        issue = api.validate_username(self.improve_user)
        if issue:
            self.error = issue
            return
        payload = await self._fetch("get_improvement", {"username": self.improve_user})
        self.improve_data = ImprovePayload.model_validate(payload)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd reflex && ../.venv/bin/python -m pytest tests/test_state.py -v
```

Expected: ALL PASS.

- [ ] **Step 5: Commit**

```bash
git add reflex && git commit -m "feat: add app state with typed fetch handlers"
```

---

### Task 4: Shared components

**Files:**
- Create: `reflex/github_analyser/components.py`

**Interfaces:**
- Produces (all `rx.Component` factory functions; runtime values are Reflex Vars):
  - `navbar()` — sticky top bar: "GitHub Analyzer" brand (github icon) + nav links to `/`, `/profile`, `/repositories`, `/compare`, `/improve`
  - `footer()`
  - `section_header(title)` — amber-tinted section heading
  - `stat_card(label, value, sub="")`
  - `score_bar(label, value, max_value=100, detail="")` — progress bar + label + detail line
  - `user_card(avatar_url, name, username, bio, followers, following, public_repos)` — all Vars
  - `pill(text)` — amber soft badge
  - `priority_pill(priority)` — badge colored via `rx.match` on the priority string
  - `error_box(message)` — red callout
  - `loading_box()` — spinner + "Analyzing on GitHub…"
  - `empty_box(message)` — muted centered prompt
  - `page_frame(*children)` — navbar / container / footer vertical stack, `min_height="100vh"`
  - `head_to_head_rows(u1, u2)` → `list[rx.Component]` — five labeled rows of u1-vs-u2 values
  - `repo_detail_row(r)` → `rx.Component` — repo name, language, stars/forks/commits/contributors, quality badge

- [ ] **Step 1: Write `reflex/github_analyser/components.py`**

```python
import reflex as rx


def navbar() -> rx.Component:
    links = [
        ("Home", "/"),
        ("Profile", "/profile"),
        ("Repositories", "/repositories"),
        ("Compare", "/compare"),
        ("Improve", "/improve"),
    ]
    return rx.hstack(
        rx.hstack(
            rx.icon("github", size=22, color=rx.color("amber", 9)),
            rx.text("GitHub Analyzer", font_weight="700", font_family="Space Grotesk, sans-serif"),
            align="center",
            spacing="2",
        ),
        rx.hstack(
            *[rx.link(name, href=route, color=rx.color("gray", 11), font_size="0.9em") for name, route in links],
            spacing="5",
        ),
        justify="between",
        align="center",
        width="100%",
        padding="1rem 2rem",
        border_bottom=f"1px solid {rx.color('gray', 3)}",
        position="sticky",
        top="0",
    )


def footer() -> rx.Component:
    return rx.center(
        rx.text(
            "GitHub Developer Analytics — built with Reflex",
            color=rx.color("gray", 10),
            font_size="0.8em",
            padding="1.5rem",
        ),
    )


def section_header(title: str) -> rx.Component:
    return rx.heading(title, size="4", font_family="Space Grotesk, sans-serif", margin_bottom="1rem")


def stat_card(label: str, value, sub: str = "") -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.text(label.upper(), font_size="0.7em", letter_spacing="0.1em", color=rx.color("gray", 11)),
            rx.text(str(value), font_size="1.8em", font_weight="700", color=rx.color("amber", 9), font_family="Space Grotesk, sans-serif"),
            rx.text(sub, font_size="0.75em", color=rx.color("gray", 10)),
            align="start",
            spacing="1",
        ),
        width="100%",
    )


def score_bar(label: str, value, max_value: int = 100, detail: str = "") -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.text(label, font_size="0.9em", font_weight="600"),
            rx.spacer(),
            rx.text(str(value) + "/" + str(max_value), font_size="0.85em", color=rx.color("gray", 11)),
            width="100%",
        ),
        rx.progress(value=value, max=max_value, color_scheme="amber", width="100%"),
        rx.cond(detail != "", rx.text(str(detail), font_size="0.75em", color=rx.color("gray", 10))),
        width="100%",
        align="start",
        spacing="1",
    )


def user_card(avatar_url, name, username, bio, followers, following, public_repos) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.avatar(src=str(avatar_url), size="6", radius="full", fallback=username),
            rx.vstack(
                rx.text(name, font_size="1.4em", font_weight="700", font_family="Space Grotesk, sans-serif"),
                rx.text("@" + str(username), color=rx.color("gray", 11)),
                rx.text(str(bio), font_size="0.9em", color=rx.color("gray", 10), max_width="520px"),
                rx.hstack(
                    rx.text(str(followers) + " followers"),
                    rx.text("• " + str(following) + " following"),
                    rx.text("• " + str(public_repos) + " public repos"),
                    color=rx.color("gray", 11),
                    font_size="0.8em",
                    spacing="2",
                ),
                align="start",
                spacing="1",
            ),
            spacing="4",
            align="start",
            width="100%",
        ),
        width="100%",
    )


def pill(text) -> rx.Component:
    return rx.badge(text, variant="soft", color_scheme="amber", radius="full")


def priority_pill(priority) -> rx.Component:
    return rx.badge(
        priority,
        variant="soft",
        color_scheme=rx.match(priority, ("high", "red"), ("medium", "amber"), ("low", "gray"), ("info", "green"), "gray"),
        radius="full",
    )


def error_box(message) -> rx.Component:
    return rx.callout(str(message), variant="soft", color_scheme="red", icon="triangle_alert", width="100%", margin_y="1rem")


def loading_box() -> rx.Component:
    return rx.center(
        rx.hstack(
            rx.spinner(color_scheme="amber"),
            rx.text("Analyzing on GitHub…", color=rx.color("gray", 11)),
            spacing="3",
        ),
        padding="3rem",
    )


def empty_box(message: str) -> rx.Component:
    return rx.center(
        rx.text(message, color=rx.color("gray", 10)),
        padding="3rem",
    )


def page_frame(*children) -> rx.Component:
    return rx.vstack(
        navbar(),
        rx.container(*children, max_width="1040px"),
        rx.spacer(),
        footer(),
        spacing="0",
        min_height="100vh",
        align="stretch",
    )


def head_to_head_rows(u1, u2) -> list:
    rows = [
        ("Total Score", u1.score.total_score, u2.score.total_score),
        ("Repositories", u1.repositories, u2.repositories),
        ("Followers", u1.profile.followers, u2.profile.followers),
        ("Following", u1.profile.following, u2.profile.following),
        ("Public Repos", u1.profile.public_repos, u2.profile.public_repos),
    ]
    return [
        rx.hstack(
            rx.text(label, width="30%", font_weight="600"),
            rx.text(str(a), width="35%", color=rx.color("amber", 9)),
            rx.text(str(b), width="35%", color=rx.color("indigo", 9)),
            width="100%",
            padding_y="0.4rem",
            border_bottom=f"1px solid {rx.color('gray', 4)}",
        )
        for label, a, b in rows
    ]


def repo_detail_row(r) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(r.name, font_weight="600"),
            rx.text(r.language or "unknown", font_size="0.75em", color=rx.color("gray", 10)),
            align="start",
            spacing="0",
        ),
        rx.spacer(),
        rx.text(
            str(r.stars) + " ★  " + str(r.forks) + " forks  " + str(r.commits) + " commits  " + str(r.contributors) + " contributors",
            font_size="0.8em",
            color=rx.color("gray", 11),
        ),
        rx.badge("Q " + str(r.quality_score), variant="soft", color_scheme="amber"),
        width="100%",
        padding="0.5rem 0",
        border_bottom=f"1px solid {rx.color('gray', 4)}",
    )
```

- [ ] **Step 2: Verify import**

```bash
cd reflex && ../.venv/bin/python -c "from github_analyser import components; print('components OK')"
```

Expected: prints `components OK`.

- [ ] **Step 3: Commit**

```bash
git add reflex && git commit -m "feat: add shared UI components"
```

---

### Task 5: Home page

**Files:**
- Modify: `reflex/github_analyser/pages/home.py`

**Interfaces:**
- Consumes: `AppState.profile_user`, `AppState.load_profile`; `page_frame`, `section_header`.
- Produces: `@rx.page(route="/", title="GitHub Analyzer")` → `def home() -> rx.Component`.

- [ ] **Step 1: Write `reflex/github_analyser/pages/home.py`**

```python
import reflex as rx

from github_analyser.components import page_frame, section_header
from github_analyser.state import AppState


def feature_card(title: str, body: str, href: str, icon: str) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.icon(icon, size=28, color=rx.color("amber", 9)),
            rx.heading(title, size="4", font_family="Space Grotesk, sans-serif"),
            rx.text(body, color=rx.color("gray", 10), font_size="0.9em"),
            rx.link("Open →", href=href, color=rx.color("amber", 9)),
            align="start",
            spacing="3",
        ),
        width="100%",
        padding="1.5rem",
    )


@rx.page(route="/", title="GitHub Analyzer")
def home() -> rx.Component:
    return page_frame(
        rx.center(
            rx.vstack(
                rx.badge("Developer Analytics", variant="soft", color_scheme="amber", radius="full"),
                rx.heading(
                    "Understand any GitHub developer",
                    size="8",
                    font_family="Space Grotesk, sans-serif",
                    text_align="center",
                ),
                rx.text(
                    "Analyze profiles, repositories, technology stacks and growth — powered by real GitHub data.",
                    color=rx.color("gray", 10),
                    size="3",
                    text_align="center",
                    max_width="560px",
                ),
                rx.hstack(
                    rx.input(placeholder="e.g. torvalds", on_change=AppState.set_profile_user, width="280px"),
                    rx.button("Analyze", on_click=AppState.load_profile, color_scheme="amber"),
                    spacing="3",
                ),
                rx.text(
                    "The username you enter here is shared with the Profile page.",
                    color=rx.color("gray", 11),
                    font_size="0.75em",
                ),
                spacing="4",
                align="center",
            ),
            padding="4rem 0",
        ),
        section_header("Features"),
        rx.grid(
            feature_card(
                "Profile Analysis",
                "Developer score, score breakdown and technology stack.",
                "/profile",
                "user-round",
            ),
            feature_card(
                "Repository Analytics",
                "Quality scores, stars vs forks and language distribution.",
                "/repositories",
                "folder-git",
            ),
            feature_card(
                "Developer Comparison",
                "Head-to-head comparison of any two developers.",
                "/compare",
                "swords",
            ),
            feature_card(
                "Profile Improvement",
                "Gap analysis against top developers and a growth roadmap.",
                "/improve",
                "trending-up",
            ),
            columns="2",
            spacing="4",
            width="100%",
        ),
    )
```

- [ ] **Step 2: Verify import**

```bash
cd reflex && ../.venv/bin/python -c "import github_analyser.app; print('home OK')"
```

Expected: prints `home OK`.

- [ ] **Step 3: Commit**

```bash
git add reflex && git commit -m "feat: add home page"
```

---

### Task 6: Profile page

**Files:**
- Modify: `reflex/github_analyser/pages/profile.py`

**Interfaces:**
- Consumes: `AppState`; components; `rx.plotly(data=...)`.
- Produces: `class ProfilePageState(AppState)` with `@rx.var profile_radar_fig -> go.Figure`; `@rx.page(route="/profile", title="Profile Analysis") def profile_page()`.

- [ ] **Step 1: Write `reflex/github_analyser/pages/profile.py`**

```python
import plotly.graph_objects as go
import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    loading_box,
    page_frame,
    pill,
    section_header,
    score_bar,
    stat_card,
    user_card,
)
from github_analyser.state import AppState

FACTOR_KEYS = ["repository_quality", "activity", "stars", "followers", "consistency"]
FACTOR_LABELS = ["Repo Quality", "Activity", "Stars", "Followers", "Consistency"]


class ProfilePageState(AppState):
    @rx.var
    def profile_radar_fig(self) -> go.Figure:
        score = self.profile_data.developer_score
        values = [getattr(score, key) or 0 for key in FACTOR_KEYS]
        fig = go.Figure(go.Scatterpolar(r=values, theta=FACTOR_LABELS, fill="toself", line_color="#f59e0b"))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 30])),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=40, r=40, t=20, b=20),
        )
        return fig


@rx.page(route="/profile", title="Profile Analysis")
def profile_page() -> rx.Component:
    state = ProfilePageState
    data = state.profile_data
    score = data.developer_score
    profile = data.profile
    return page_frame(
        section_header("Profile Analysis"),
        rx.hstack(
            rx.input(placeholder="GitHub username", on_change=state.set_profile_user, width="280px"),
            rx.button("Analyze", on_click=state.load_profile, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                data.repositories == [],
                empty_box("No analysis yet — enter a username and hit Analyze."),
                rx.vstack(
                    user_card(
                        profile.avatar_url,
                        profile.name or profile.login,
                        profile.login,
                        profile.bio,
                        profile.followers,
                        profile.following,
                        profile.public_repos,
                    ),
                    rx.grid(
                        stat_card("Total Score", score.total_score, "out of " + str(score.max_score)),
                        stat_card("Repositories", len(data.repositories)),
                        stat_card("Languages", len(data.technologies)),
                        columns="3",
                        spacing="3",
                        width="100%",
                    ),
                    rx.grid(
                        rx.card(
                            rx.vstack(
                                section_header("Score Breakdown"),
                                score_bar("Repository Quality", score.repository_quality, 30, score.repository_quality_detail),
                                score_bar("Activity", score.activity, 20, score.activity_detail),
                                score_bar("Stars", score.stars, 20, score.stars_detail),
                                score_bar("Followers", score.followers, 15, score.followers_detail),
                                score_bar("Consistency", score.consistency, 15, score.consistency_detail),
                                spacing="3",
                                width="100%",
                            ),
                            width="100%",
                        ),
                        rx.card(
                            rx.vstack(
                                section_header("Score Radar"),
                                rx.plotly(data=state.profile_radar_fig, width="100%", height=330),
                                width="100%",
                            ),
                            width="100%",
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Technology Stack"),
                            rx.flex(
                                *[pill(str(lang) + " · " + str(count)) for lang, count in data.technologies.items()],
                                wrap="wrap",
                                gap="0.5rem",
                            ),
                            align="start",
                            width="100%",
                        ),
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Repository Quality Scores"),
                            *[
                                score_bar(
                                    repo.name,
                                    repo.quality_score,
                                    100,
                                    str(repo.stars) + " stars · " + str(repo.forks) + " forks · " + (repo.language or "unknown"),
                                )
                                for repo in data.repositories
                            ],
                            spacing="2",
                            width="100%",
                        ),
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
        ),
    )
```

Note: `data.technologies` is `dict[str, int]` and `data.repositories` is `list[RepoSchema]`; the page function runs server-side, so list comprehensions over model attributes produce literal components. `len(Var)` works on list Vars in Reflex.

- [ ] **Step 2: Verify import and figure**

```bash
cd reflex && ../.venv/bin/python -c "
from github_analyser.pages.profile import ProfilePageState
fig = ProfilePageState().profile_radar_fig
assert len(fig.data) == 1
print('profile page OK')
"
```

Expected: prints `profile page OK`.

- [ ] **Step 3: Commit**

```bash
git add reflex && git commit -m "feat: add profile analysis page"
```

---

### Task 7: Repositories page

**Files:**
- Modify: `reflex/github_analyser/pages/repositories.py`

**Interfaces:**
- Consumes: `AppState` (repo_user, repos_data, repo_stats, load_repos, loading, error); components (`repo_detail_row`).
- Produces: `class ReposPageState(AppState)` with `@rx.var repos_fig -> go.Figure` (grouped Stars/Forks bars) and `@rx.var lang_fig -> go.Figure` (donut); `@rx.page(route="/repositories", title="Repository Analytics") def repositories_page()`.

- [ ] **Step 1: Write `reflex/github_analyser/pages/repositories.py`**

```python
import plotly.graph_objects as go
import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    loading_box,
    page_frame,
    repo_detail_row,
    section_header,
    stat_card,
)
from github_analyser.state import AppState


class ReposPageState(AppState):
    @rx.var
    def repos_fig(self) -> go.Figure:
        repos = self.repos_data.repositories
        names = [r.name or "?" for r in repos]
        fig = go.Figure(
            data=[
                go.Bar(name="Stars", x=names, y=[r.stars for r in repos], marker_color="#f59e0b"),
                go.Bar(name="Forks", x=names, y=[r.forks for r in repos], marker_color="#6366f1"),
            ]
        )
        fig.update_layout(
            barmode="group",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=40, r=20, t=20, b=50),
        )
        return fig

    @rx.var
    def lang_fig(self) -> go.Figure:
        counts: dict[str, int] = {}
        for r in self.repos_data.repositories:
            lang = r.language or "unknown"
            counts[lang] = counts.get(lang, 0) + 1
        fig = go.Figure(go.Pie(labels=list(counts.keys()), values=list(counts.values()), hole=0.4))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=20, r=20, t=20, b=20),
        )
        return fig


@rx.page(route="/repositories", title="Repository Analytics")
def repositories_page() -> rx.Component:
    state = ReposPageState
    repos = state.repos_data.repositories
    return page_frame(
        section_header("Repository Analytics"),
        rx.hstack(
            rx.input(placeholder="GitHub username", on_change=state.set_repo_user, width="280px"),
            rx.button("Analyze", on_click=state.load_repos, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                repos == [],
                empty_box("No analysis yet — enter a username and hit Analyze."),
                rx.vstack(
                    rx.grid(
                        stat_card("Repositories", state.repo_stats.total),
                        stat_card("Total Stars", state.repo_stats.stars),
                        stat_card("Languages", state.repo_stats.languages),
                        columns="3",
                        spacing="3",
                        width="100%",
                    ),
                    rx.grid(
                        rx.card(
                            rx.vstack(
                                section_header("Stars vs Forks"),
                                rx.plotly(data=state.repos_fig, width="100%", height=320),
                                width="100%",
                            ),
                            width="100%",
                        ),
                        rx.card(
                            rx.vstack(
                                section_header("Language Distribution"),
                                rx.plotly(data=state.lang_fig, width="100%", height=320),
                                width="100%",
                            ),
                            width="100%",
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Repository Details"),
                            *[repo_detail_row(r) for r in repos],
                            spacing="0",
                            width="100%",
                        ),
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
        ),
    )
```

- [ ] **Step 2: Verify import and figures**

```bash
cd reflex && ../.venv/bin/python -c "
from github_analyser.pages.repositories import ReposPageState
s = ReposPageState()
assert len(s.repos_fig.data) == 2
assert len(s.lang_fig.data) == 1
print('repos page OK')
"
```

Expected: prints `repos page OK`.

- [ ] **Step 3: Commit**

```bash
git add reflex && git commit -m "feat: add repository analytics page"
```

---

### Task 8: Compare page

**Files:**
- Modify: `reflex/github_analyser/pages/compare.py`

**Interfaces:**
- Consumes: `AppState` (compare fields, compare_data, load_compare, loading, error); components (`head_to_head_rows`).
- Produces: `class ComparePageState(AppState)` with `@rx.var compare_radar_fig -> go.Figure` (two-trace Scatterpolar); `@rx.page(route="/compare", title="Developer Comparison") def compare_page()`.

- [ ] **Step 1: Write `reflex/github_analyser/pages/compare.py`**

```python
import plotly.graph_objects as go
import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    head_to_head_rows,
    loading_box,
    page_frame,
    section_header,
    user_card,
)
from github_analyser.state import AppState

FACTOR_KEYS = ["repository_quality", "activity", "stars", "followers", "consistency"]
FACTOR_LABELS = ["Repo Quality", "Activity", "Stars", "Followers", "Consistency"]


class ComparePageState(AppState):
    @rx.var
    def compare_radar_fig(self) -> go.Figure:
        fig = go.Figure()
        for label, score, color in [
            ("User 1", self.compare_data.user1.score, "#f59e0b"),
            ("User 2", self.compare_data.user2.score, "#6366f1"),
        ]:
            values = [getattr(score, key) or 0 for key in FACTOR_KEYS]
            fig.add_trace(go.Scatterpolar(r=values, theta=FACTOR_LABELS, fill="toself", name=label, line_color=color))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 30])),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=40, r=40, t=30, b=20),
        )
        return fig


@rx.page(route="/compare", title="Developer Comparison")
def compare_page() -> rx.Component:
    state = ComparePageState
    data = state.compare_data
    return page_frame(
        section_header("Developer Comparison"),
        rx.hstack(
            rx.input(placeholder="Developer I", on_change=state.set_compare_user1, width="220px"),
            rx.text("vs", color=rx.color("gray", 10), margin_x="0.2rem"),
            rx.input(placeholder="Developer II", on_change=state.set_compare_user2, width="220px"),
            rx.button("Compare", on_click=state.load_compare, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                data.user1.username == "",
                empty_box("Enter two usernames to compare developers."),
                rx.vstack(
                    rx.grid(
                        user_card(
                            data.user1.profile.avatar_url,
                            data.user1.profile.name or data.user1.username,
                            data.user1.username,
                            data.user1.profile.bio,
                            data.user1.profile.followers,
                            data.user1.profile.following,
                            data.user1.profile.public_repos,
                        ),
                        user_card(
                            data.user2.profile.avatar_url,
                            data.user2.profile.name or data.user2.username,
                            data.user2.username,
                            data.user2.profile.bio,
                            data.user2.profile.followers,
                            data.user2.profile.following,
                            data.user2.profile.public_repos,
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Radar Comparison"),
                            rx.plotly(data=state.compare_radar_fig, width="100%", height=340),
                            width="100%",
                        ),
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Head-to-Head"),
                            *head_to_head_rows(data.user1, data.user2),
                            width="100%",
                        ),
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
        ),
    )
```

- [ ] **Step 2: Verify import and figure**

```bash
cd reflex && ../.venv/bin/python -c "
from github_analyser.pages.compare import ComparePageState
fig = ComparePageState().compare_radar_fig
assert len(fig.data) == 2
print('compare page OK')
"
```

Expected: prints `compare page OK`.

- [ ] **Step 3: Commit**

```bash
git add reflex && git commit -m "feat: add developer comparison page"
```

---

### Task 9: Profile Improvement page

**Files:**
- Modify: `reflex/github_analyser/pages/improve.py`

**Interfaces:**
- Consumes: `AppState` (improve_user, improve_data, load_improve, loading, error); components (`priority_pill`, `pill`, `user_card`, `stat_card`, `page_frame`, `section_header`, `loading_box`, `error_box`, `empty_box`).
- Produces: `@rx.page(route="/improve", title="Profile Improvement") def improve_page()`.

- [ ] **Step 1: Write `reflex/github_analyser/pages/improve.py`**

```python
import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    loading_box,
    page_frame,
    pill,
    priority_pill,
    section_header,
    stat_card,
    user_card,
)
from github_analyser.state import AppState

GAP_LABELS = {
    "followers": "Followers",
    "public_repos": "Public Repositories",
    "total_stars": "Total Stars",
    "quality": "Repo Quality",
}


def gap_label(key: str) -> str:
    return GAP_LABELS.get(key, key.replace("_", " ").title())


def suggestion_card(s) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.hstack(pill(s.category), priority_pill(s.priority), spacing="2"),
            rx.heading(s.title, size="3", font_family="Space Grotesk, sans-serif"),
            rx.text("Current: " + s.current, font_size="0.85em", color=rx.color("gray", 10)),
            rx.text("Target: " + s.target, font_size="0.85em", color=rx.color("amber", 9)),
            rx.vstack(
                rx.text("Tips", font_weight="600", font_size="0.9em"),
                rx.foreach(
                    s.tips,
                    lambda tip: rx.hstack(
                        rx.icon("check-circle", size=16, color=rx.color("green", 9)),
                        rx.text(str(tip), font_size="0.85em"),
                        align="start",
                        spacing="2",
                    ),
                ),
                align="start",
                spacing="1",
            ),
            align="start",
            spacing="2",
            width="100%",
        ),
        width="100%",
    )


@rx.page(route="/improve", title="Profile Improvement")
def improve_page() -> rx.Component:
    state = AppState
    data = state.improve_data
    user = data.user
    return page_frame(
        section_header("Profile Improvement"),
        rx.hstack(
            rx.input(placeholder="GitHub username", on_change=state.set_improve_user, width="280px"),
            rx.button("Analyze", on_click=state.load_improve, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                user.username == "",
                empty_box("No analysis yet — enter a username to see improvement opportunities."),
                rx.vstack(
                    rx.grid(
                        user_card(
                            user.avatar_url,
                            user.name or user.username,
                            user.username,
                            user.bio,
                            user.followers,
                            user.following,
                            user.public_repos,
                        ),
                        stat_card("Improvement Score", data.improvement_score, "vs top-developer benchmarks"),
                        stat_card("Developer Score", user.score),
                        columns="3",
                        spacing="3",
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Gap Analysis vs Top Developers"),
                            rx.foreach(
                                data.gaps,
                                lambda item: rx.vstack(
                                    rx.hstack(
                                        rx.text(gap_label(item[0]), font_size="0.9em", font_weight="600"),
                                        rx.spacer(),
                                        rx.text(str(item[1].pct) + "% of benchmark", font_size="0.8em", color=rx.color("gray", 11)),
                                        width="100%",
                                    ),
                                    rx.progress(value=item[1].pct, max=100, color_scheme="amber", width="100%"),
                                    rx.text(
                                        "You: " + str(item[1].user)
                                        + " · Benchmark: " + str(item[1].benchmark)
                                        + " · Gap: " + str(item[1].gap),
                                        font_size="0.75em",
                                        color=rx.color("gray", 10),
                                    ),
                                    spacing="1",
                                    width="100%",
                                ),
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        width="100%",
                    ),
                    rx.grid(
                        rx.card(
                            rx.vstack(
                                section_header("Top Developer Benchmarks"),
                                rx.foreach(
                                    data.benchmarks,
                                    lambda b: rx.hstack(
                                        rx.avatar(src=b.avatar_url, size="2", radius="full", fallback=b.username),
                                        rx.vstack(
                                            rx.text(b.username, font_weight="600", font_size="0.9em"),
                                            rx.text(str(b.followers) + " followers · " + str(b.score) + " score", font_size="0.75em", color=rx.color("gray", 10)),
                                            align="start",
                                            spacing="0",
                                        ),
                                        rx.spacer(),
                                        rx.badge(str(b.score), variant="soft", color_scheme="amber"),
                                        width="100%",
                                        padding_y="0.3rem",
                                    ),
                                ),
                                spacing="1",
                                width="100%",
                            ),
                            width="100%",
                        ),
                        rx.vstack(
                            section_header("Improvement Roadmap"),
                            *[suggestion_card(s) for s in data.suggestions],
                            spacing="3",
                            width="100%",
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
        ),
    )
```

Note: `data.gaps` is `dict[str, GapSchema]`; `rx.foreach` over a dict Var yields entry Vars where `item[0]` is the key (str) and `item[1]` the typed `GapSchema` (verified pattern on Reflex 0.9.7). `gap_label` is a plain Python function called on the Var's runtime string — supported inside foreach callbacks.

- [ ] **Step 2: Verify import**

```bash
cd reflex && ../.venv/bin/python -c "import github_analyser.app; print('improve page OK')"
```

Expected: prints `improve page OK`.

- [ ] **Step 3: Commit**

```bash
git add reflex && git commit -m "feat: add profile improvement page"
```

---

### Task 10: End-to-end verification, README, deploy workflow

**Files:**
- Modify: `README.md`
- Create: `.github/workflows/deploy.yml`
- Modify: `.gitignore`
- Delete: `frontend/app.py`, `docker/frontend/app.py` — only after the checklist passes.

- [ ] **Step 1: Run the full suite**

```bash
cd reflex && ../.venv/bin/python -m pytest tests/ -v
```

Expected: ALL PASS.

- [ ] **Step 2: Start backend (restart if not running)**

```bash
cd /home/barath/Downloads/github-analyser-main && (.venv/bin/uvicorn backend.main:app --host 127.0.0.1 --port 8000 > /tmp/opencode/backend.log 2>&1 &) && sleep 3 && curl -s http://127.0.0.1:8000/health
```

Expected: `{"status":"healthy"}`.

- [ ] **Step 3: Run the Reflex dev server**

```bash
cd reflex && ../.venv/bin/reflex run
```

Wait for "App running at: http://localhost:3000".

- [ ] **Step 4: Manual verification checklist** (http://localhost:3000):
- [ ] Home renders hero, feature grid, input + button
- [ ] Profile: `torvalds` → Analyze → user card, 3 stat cards, 5 score bars, radar, tech pills, repo quality list
- [ ] Profile: nonexistent user → inline error callout, app stays stable
- [ ] Repositories: `facebook` → 3 stat cards, stars-vs-forks bars, language donut, detail rows
- [ ] Compare: `torvalds` vs `gaearon` → two user cards, radar overlay, head-to-head table
- [ ] Improve: own username → stat cards, 4 gap bars with % of benchmark, suggestions with tips, benchmarks with avatars
- [ ] Navbar links to all 5 pages work; theme dark/amber
- [ ] Dev server console shows no Python errors during the above

- [ ] **Step 5: Iterate on any failures** — fix, re-run suite, repeat until the checklist fully passes

- [ ] **Step 6: Remove old Streamlit frontend**

```bash
git rm frontend/app.py docker/frontend/app.py
```

- [ ] **Step 7: Update README.md run instructions**

```markdown
## Run locally

1. Create a venv and install: `pip install -r requirements.txt`
2. Start the backend: `uvicorn backend.main:app --reload` (API at http://127.0.0.1:8000)
3. Start the frontend: `cd reflex && ../.venv/bin/reflex run` (app at http://localhost:3000)
4. (Optional) Add `GITHUB_TOKEN=...` to `.env` for higher GitHub API rate limits
```

- [ ] **Step 8: Add `.github/workflows/deploy.yml`**

```yaml
name: Deploy Reflex App

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: reflex
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install Reflex
        run: pip install reflex
      - name: Deploy to Reflex Cloud
        uses: reflex-dev/reflex-deploy-action@v1
        with:
          auth_token: ${{ secrets.REFLEX_AUTH_TOKEN }}
          project_id: ${{ secrets.REFLEX_PROJECT_ID }}
          app_directory: "reflex"
```

- [ ] **Step 9: Append to `.gitignore`**

```
reflex/.web/
reflex/.venv/
__pycache__/
*.py[cod]
```

- [ ] **Step 10: Commit**

```bash
git add -A && git commit -m "feat: complete Reflex frontend, remove Streamlit app, add deploy workflow"
```

---

### Task 11: First production deploy (manual, needs user credentials)

**Files:** none

- [ ] **Step 1: Deploy the FastAPI backend** somewhere reachable by the deployed Reflex app (Render/Railway/HuggingFace Spaces, using the repo's existing Dockerfile). The default `localhost` backend is unreachable from Reflex Cloud.
- [ ] **Step 2: Run `cd reflex && ../.venv/bin/reflex deploy`** and follow the interactive prompts (GitHub sign-in, create project).
- [ ] **Step 3: Set env var in Reflex Cloud UI:** `API_BASE_URL=https://<your-backend-host>/api` (e.g. `https://ghanalyser-backend.onrender.com/api`).
- [ ] **Step 4: Verify the deployed app loads and analyzes a real username end-to-end.**
- [ ] **Step 5: Report the deployed public URL to the user.**
