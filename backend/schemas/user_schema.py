from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserProfile(BaseModel):
    github_username: str
    followers: int = 0
    following: int = 0
    public_repos: int = 0
    developer_score: int = 0

class RepositoryData(BaseModel):
    name: str
    stars: int = 0
    forks: int = 0
    language: Optional[str] = None
    commits: int = 0
    contributors: int = 0
    quality_score: int = 0

class DeveloperScore(BaseModel):
    repository_quality: int = 0
    activity: int = 0
    stars: int = 0
    followers: int = 0
    consistency: int = 0
    total_score: int = 0

class AnalyticsResponse(BaseModel):
    profile: UserProfile
    developer_score: DeveloperScore
    repositories: List[RepositoryData]
    technologies: dict

class CompareResponse(BaseModel):
    user1: dict
    user2: dict
