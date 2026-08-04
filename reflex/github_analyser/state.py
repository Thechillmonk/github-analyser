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