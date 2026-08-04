import httpx
from typing import Dict, List, Optional
from ..config import get_settings

settings = get_settings()

class GitHubService:
    BASE_URL = "https://api.github.com"
    
    def __init__(self):
        self.headers = {
            "Authorization": f"token {settings.GITHUB_TOKEN}" if settings.GITHUB_TOKEN else "",
            "Accept": "application/vnd.github.v3+json"
        }

    async def get_user_profile(self, username: str) -> Dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/users/{username}", headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def get_user_repos(self, username: str) -> List[Dict]:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/users/{username}/repos", headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def get_repo_commits(self, owner: str, repo: str) -> List[Dict]:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/repos/{owner}/{repo}/commits", headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def get_repo_contributors(self, owner: str, repo: str) -> List[Dict]:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/repos/{owner}/{repo}/contributors", headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def get_all_user_data(self, username: str) -> Dict:
        profile = await self.get_user_profile(username)
        repos = await self.get_user_repos(username)
        
        repo_data = []
        for repo in repos:
            try:
                commits = await self.get_repo_commits(username, repo["name"])
            except:
                commits = []
            try:
                contributors = await self.get_repo_contributors(username, repo["name"])
            except:
                contributors = []
            repo_data.append({
                "name": repo["name"],
                "stars": repo["stargazers_count"],
                "forks": repo["forks_count"],
                "language": repo["language"],
                "commits_count": len(commits),
                "contributors_count": len(contributors)
            })
        
        return {
            "profile": profile,
            "repositories": repo_data
        }

    async def get_user_data_fast(self, username: str) -> Dict:
        """Fast version - no commits/contributors calls"""
        profile = await self.get_user_profile(username)
        repos = await self.get_user_repos(username)

        repo_data = []
        for repo in repos:
            repo_data.append({
                "name": repo["name"],
                "stars": repo["stargazers_count"],
                "forks": repo["forks_count"],
                "language": repo["language"],
                "commits_count": 0,
                "contributors_count": 0
            })

        return {
            "profile": profile,
            "repositories": repo_data
        }

github_service = GitHubService()
