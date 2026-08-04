export class ApiError extends Error {}

export interface Profile {
  login: string;
  name: string;
  avatar_url: string;
  bio: string;
  followers: number;
  following: number;
  public_repos: number;
}

export interface DeveloperScore {
  repository_quality: number;
  repository_quality_detail: string;
  activity: number;
  activity_detail: string;
  stars: number;
  stars_detail: string;
  followers: number;
  followers_detail: string;
  consistency: number;
  consistency_detail: string;
  total_score: number;
  max_score: number;
}

export interface Repo {
  name: string;
  stars: number;
  forks: number;
  language: string | null;
  commits_count: number;
  contributors_count: number;
  quality_score: number;
}

export interface ProfilePayload {
  profile: Profile;
  developer_score: DeveloperScore;
  repositories: Repo[];
  technologies: Record<string, number>;
}

export interface RepoAnalytics {
  name: string;
  stars: number;
  forks: number;
  language: string | null;
  commits: number;
  contributors: number;
  quality_score: number;
}

export interface ReposPayload {
  repositories: RepoAnalytics[];
}

export interface RepoStats {
  total: number;
  stars: number;
  languages: number;
}

export interface CompareUser {
  username: string;
  profile: Profile;
  score: DeveloperScore;
  repositories: number;
  repo_details: Repo[];
}

export interface ComparePayload {
  user1: CompareUser;
  user2: CompareUser;
}

export interface Benchmark {
  username: string;
  avatar_url: string;
  followers: number;
  public_repos: number;
  total_stars: number;
  score: number;
}

export interface Gap {
  user: number;
  benchmark: number;
  gap: number;
  pct: number;
}

export interface Suggestion {
  category: string;
  priority: string;
  title: string;
  current: string;
  target: string;
  tips: string[];
}

export interface ImprovePayload {
  user: Profile & {
    username: string;
    total_stars: number;
    avg_quality: number;
    score: number;
    technologies: Record<string, number>;
  };
  benchmarks: Benchmark[];
  gaps: Record<string, Gap>;
  suggestions: Suggestion[];
  improvement_score: number;
}

export function validateUsername(name: string): string | null {
  const trimmed = (name ?? "").trim();
  if (!trimmed) return "Please enter a GitHub username.";
  if (/[\s/\\@]/.test(trimmed))
    return "Username must be a single GitHub handle (no spaces or slashes).";
  return null;
}

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "";

export async function apiGet<T>(path: string): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}/api${path}`, { cache: "no-store" });
  } catch {
    throw new ApiError("Could not reach the analytics API.");
  }
  if (!res.ok) {
    if (res.status === 404) {
      throw new ApiError("No GitHub user found — double-check the username spelling.");
    }
    let detail = "Unknown error";
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      /* keep default */
    }
    throw new ApiError(`GitHub analysis failed: ${detail}`);
  }
  return res.json();
}

export const getProfile = (username: string) => apiGet<ProfilePayload>(`/profile/${encodeURIComponent(username)}`);
export const getRepositories = (username: string) => apiGet<ReposPayload>(`/repositories/${encodeURIComponent(username)}`);
export const getCompare = (user1: string, user2: string) =>
  apiGet<ComparePayload>(`/compare/${encodeURIComponent(user1)}/${encodeURIComponent(user2)}`);
export const getImprovement = (username: string) => apiGet<ImprovePayload>(`/improvement/${encodeURIComponent(username)}`);

export function computeRepoStats(payload: ReposPayload): RepoStats {
  const repos = payload.repositories;
  return {
    total: repos.length,
    stars: repos.reduce((sum, r) => sum + r.stars, 0),
    languages: new Set(repos.map((r) => r.language ?? "unknown")).size,
  };
}

export const GAP_LABELS: Record<string, string> = {
  followers: "Followers",
  public_repos: "Public Repositories",
  total_stars: "Total Stars",
  quality: "Repo Quality",
};

export const SCORE_FACTORS: { key: keyof DeveloperScore; label: string; max: number }[] = [
  { key: "repository_quality", label: "Repo Quality", max: 30 },
  { key: "activity", label: "Activity", max: 20 },
  { key: "stars", label: "Stars", max: 20 },
  { key: "followers", label: "Followers", max: 15 },
  { key: "consistency", label: "Consistency", max: 15 },
];

export interface FactorComparison {
  key: string;
  label: string;
  max: number;
  value1: number;
  value2: number;
  winner: 1 | 2 | 0;
}

export function factorWinners(score1: DeveloperScore, score2: DeveloperScore): FactorComparison[] {
  return SCORE_FACTORS.map((f) => {
    const v1 = score1[f.key] as number;
    const v2 = score2[f.key] as number;
    return { key: f.key, label: f.label, max: f.max, value1: v1, value2: v2, winner: v1 > v2 ? 1 : v2 > v1 ? 2 : 0 };
  });
}

export interface CommunityStats {
  commits: number;
  contributors: number;
  avgQuality: number;
  topRepo: string;
}

export function communityStats(user: CompareUser): CommunityStats {
  const repos = user.repo_details ?? [];
  const commits = repos.reduce((sum, r) => sum + r.commits_count, 0);
  const contributors = repos.reduce((sum, r) => sum + r.contributors_count, 0);
  const avgQuality = repos.length ? Math.round(repos.reduce((sum, r) => sum + r.quality_score, 0) / repos.length) : 0;
  const top = repos.reduce((best, r) => (r.stars > (best?.stars ?? -1) ? r : best), repos[0]);
  return { commits, contributors, avgQuality, topRepo: top ? top.name : "—" };
}

export interface LanguageSets {
  shared: string[];
  onlyUser1: string[];
  onlyUser2: string[];
}

export function languageSets(user1: CompareUser, user2: CompareUser): LanguageSets {
  const collect = (user: CompareUser) => {
    const map = new Map<string, string>();
    for (const repo of user.repo_details ?? []) {
      const lang = repo.language;
      if (lang) {
        const key = lang.toLowerCase();
        if (!map.has(key)) map.set(key, lang);
      }
    }
    return map;
  };
  const m1 = collect(user1);
  const m2 = collect(user2);
  const shared: string[] = [];
  const onlyUser1: string[] = [];
  const onlyUser2: string[] = [];
  for (const [key, name] of m1) {
    if (m2.has(key)) shared.push(name);
    else onlyUser1.push(name);
  }
  for (const [key, name] of m2) {
    if (!m1.has(key)) onlyUser2.push(name);
  }
  return { shared, onlyUser1, onlyUser2 };
}
