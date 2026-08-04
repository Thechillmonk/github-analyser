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