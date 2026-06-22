from typing import Dict, List
from datetime import datetime, timedelta

class AnalyticsService:
    
    def calculate_repository_quality(self, stars: int, forks: int, commits: int, contributors: int) -> int:
        return int((stars * 2) + (forks * 3) + (commits * 0.5) + (contributors * 5))

    def calculate_developer_score(self, repos_data: List[Dict], profile: Dict = None, commits_data: List[Dict] = None) -> Dict:
        total_quality = sum([
            self.calculate_repository_quality(
                repo.get("stars", 0),
                repo.get("forks", 0),
                repo.get("commits_count", 0),
                repo.get("contributors_count", 0)
            ) for repo in repos_data
        ])

        avg_quality = total_quality / len(repos_data) if repos_data else 0
        total_stars = sum(repo.get("stars", 0) for repo in repos_data)

        followers = (profile or {}).get("followers", 0)
        if followers >= 1000:
            followers_score = 15
        elif followers >= 500:
            followers_score = 12
        elif followers >= 100:
            followers_score = 9
        elif followers >= 50:
            followers_score = 6
        elif followers >= 10:
            followers_score = 3
        else:
            followers_score = 1

        consistency_score = 0
        if commits_data:
            consistency = self.calculate_consistency_score(commits_data)
            streak = consistency.get("longest_streak", 0)
            monthly = consistency.get("monthly_commits", 0)
            if streak >= 30:
                consistency_score = 15
            elif streak >= 14:
                consistency_score = 12
            elif streak >= 7:
                consistency_score = 9
            elif streak >= 3:
                consistency_score = 6
            elif streak >= 1:
                consistency_score = 3
            else:
                consistency_score = 0

            if monthly >= 100:
                consistency_score = min(15, consistency_score + 3)
            elif monthly >= 30:
                consistency_score = min(15, consistency_score + 2)
            elif monthly >= 10:
                consistency_score = min(15, consistency_score + 1)

        repository_quality = min(30, int(avg_quality / 100))
        activity = min(20, len(repos_data) * 2)
        stars = min(20, total_stars // 10)

        total_score = repository_quality + activity + stars + followers_score + consistency_score

        return {
            "repository_quality": repository_quality,
            "repository_quality_detail": f"{int(avg_quality)} avg quality across {len(repos_data)} repos",
            "activity": activity,
            "activity_detail": f"{len(repos_data)} public repositories",
            "stars": stars,
            "stars_detail": f"{total_stars} total stars across all repos",
            "followers": followers_score,
            "followers_detail": f"{followers} GitHub followers",
            "consistency": consistency_score,
            "consistency_detail": self._get_consistency_detail(commits_data),
            "total_score": total_score,
            "max_score": 100
        }

    def _get_consistency_detail(self, commits_data: List[Dict] = None) -> str:
        if not commits_data:
            return "No commit data available"
        consistency = self.calculate_consistency_score(commits_data)
        streak = consistency.get("longest_streak", 0)
        monthly = consistency.get("monthly_commits", 0)
        return f"{streak} day longest streak, {monthly} commits in last 30 days"

    def calculate_consistency_score(self, commits_data: List[Dict]) -> Dict:
        if not commits_data:
            return {
                "daily_commits": 0,
                "monthly_commits": 0,
                "current_streak": 0,
                "longest_streak": 0
            }
        
        commit_dates = []
        for commit in commits_data:
            if "commit" in commit and "author" in commit["commit"]:
                date_str = commit["commit"]["author"].get("date")
                if date_str:
                    try:
                        date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                        commit_dates.append(date.date())
                    except:
                        pass
        
        if not commit_dates:
            return {
                "daily_commits": 0,
                "monthly_commits": 0,
                "current_streak": 0,
                "longest_streak": 0
            }
        
        unique_dates = sorted(set(commit_dates), reverse=True)
        today = datetime.now().date()
        
        current_streak = 0
        for i, date in enumerate(unique_dates):
            if i == 0 and (today - date).days <= 1:
                current_streak = 1
            elif i > 0 and (unique_dates[i-1] - date).days == 1:
                current_streak += 1
            else:
                break
        
        longest_streak = 1
        streak = 1
        for i in range(1, len(unique_dates)):
            if (unique_dates[i-1] - unique_dates[i]).days == 1:
                streak += 1
                longest_streak = max(longest_streak, streak)
            else:
                streak = 1
        
        return {
            "daily_commits": len([d for d in commit_dates if d == today]),
            "monthly_commits": len([d for d in commit_dates if (today - d).days <= 30]),
            "current_streak": current_streak,
            "longest_streak": longest_streak
        }

    def detect_technologies(self, repos_data: List[Dict]) -> Dict[str, int]:
        tech_count = {}
        for repo in repos_data:
            lang = repo.get("language")
            if lang:
                tech_count[lang] = tech_count.get(lang, 0) + 1
        return dict(sorted(tech_count.items(), key=lambda x: x[1], reverse=True))

analytics_service = AnalyticsService()
