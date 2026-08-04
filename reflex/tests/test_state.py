import httpx

from github_analyser import api
from github_analyser.models import (
    ProfilePayload,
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