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