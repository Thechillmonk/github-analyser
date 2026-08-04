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