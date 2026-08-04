from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..database.models import User, Repository, Analytics
from ..services.github_service import github_service
from ..services.analytics_service import analytics_service

router = APIRouter()

@router.get("/profile/{username}")
async def get_profile_analytics(username: str, db: Session = Depends(get_db)):
    try:
        user_data = await github_service.get_all_user_data(username)
        profile = user_data["profile"]
        repos = user_data["repositories"]

        all_commits = []
        for repo in repos:
            try:
                commits = await github_service.get_repo_commits(username, repo["name"])
                all_commits.extend(commits)
            except:
                pass

        developer_score = analytics_service.calculate_developer_score(repos, profile, all_commits)
        technologies = analytics_service.detect_technologies(repos)
        
        db_user = db.query(User).filter(User.github_username == username).first()
        if not db_user:
            db_user = User(
                github_username=username,
                followers=profile.get("followers", 0),
                following=profile.get("following", 0),
                public_repos=profile.get("public_repos", 0),
                developer_score=developer_score["total_score"]
            )
            db.add(db_user)
            db.flush()
        
        for repo in repos:
            db_repo = Repository(
                user_id=db_user.id,
                repo_name=repo["name"],
                stars=repo["stars"],
                forks=repo["forks"],
                language=repo["language"],
                commits=repo["commits_count"],
                contributors=repo["contributors_count"],
                quality_score=analytics_service.calculate_repository_quality(
                    repo["stars"], repo["forks"], repo["commits_count"], repo["contributors_count"]
                )
            )
            db.add(db_repo)
        
        db.commit()

        for repo in repos:
            repo["quality_score"] = analytics_service.calculate_repository_quality(
                repo["stars"], repo["forks"], repo["commits_count"], repo["contributors_count"]
            )

        return {
            "profile": profile,
            "developer_score": developer_score,
            "repositories": repos,
            "technologies": technologies
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/repositories/{username}")
async def get_repository_analytics(username: str, db: Session = Depends(get_db)):
    try:
        repos = await github_service.get_user_repos(username)
        repo_analytics = []
        
        for repo in repos:
            try:
                commits = await github_service.get_repo_commits(username, repo["name"])
            except:
                commits = []
            try:
                contributors = await github_service.get_repo_contributors(username, repo["name"])
            except:
                contributors = []
            
            quality_score = analytics_service.calculate_repository_quality(
                repo["stargazers_count"],
                repo["forks_count"],
                len(commits),
                len(contributors)
            )
            
            repo_analytics.append({
                "name": repo["name"],
                "stars": repo["stargazers_count"],
                "forks": repo["forks_count"],
                "language": repo["language"],
                "commits": len(commits),
                "contributors": len(contributors),
                "quality_score": quality_score
            })
        
        return {"repositories": repo_analytics}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/compare/{user1}/{user2}")
async def compare_developers(user1: str, user2: str):
    try:
        user1_data = await github_service.get_all_user_data(user1)
        user2_data = await github_service.get_all_user_data(user2)

        user1_commits = []
        for repo in user1_data["repositories"]:
            try:
                commits = await github_service.get_repo_commits(user1, repo["name"])
                user1_commits.extend(commits)
            except:
                pass

        user2_commits = []
        for repo in user2_data["repositories"]:
            try:
                commits = await github_service.get_repo_commits(user2, repo["name"])
                user2_commits.extend(commits)
            except:
                pass

        user1_score = analytics_service.calculate_developer_score(user1_data["repositories"], user1_data["profile"], user1_commits)
        user2_score = analytics_service.calculate_developer_score(user2_data["repositories"], user2_data["profile"], user2_commits)

        user1_repos = []
        for repo in user1_data["repositories"]:
            repo["quality_score"] = analytics_service.calculate_repository_quality(
                repo.get("stars", 0),
                repo.get("forks", 0),
                repo.get("commits_count", 0),
                repo.get("contributors_count", 0)
            )
            user1_repos.append(repo)

        user2_repos = []
        for repo in user2_data["repositories"]:
            repo["quality_score"] = analytics_service.calculate_repository_quality(
                repo.get("stars", 0),
                repo.get("forks", 0),
                repo.get("commits_count", 0),
                repo.get("contributors_count", 0)
            )
            user2_repos.append(repo)
        
        return {
            "user1": {
                "username": user1,
                "profile": user1_data["profile"],
                "score": user1_score,
                "repositories": len(user1_data["repositories"]),
                "repo_details": user1_repos
            },
            "user2": {
                "username": user2,
                "profile": user2_data["profile"],
                "score": user2_score,
                "repositories": len(user2_data["repositories"]),
                "repo_details": user2_repos
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Pre-calculated benchmark data from top GitHub profiles (no API calls needed)
BENCHMARK_DATA = {
    "profiles": [
        {"username": "torvalds", "avatar_url": "https://avatars.githubusercontent.com/u/1024025", "followers": 210000, "public_repos": 7, "total_stars": 185000, "score": 95, "top_repos": [{"name": "linux", "stars": 180000, "language": "C"}, {"name": "subsurface", "stars": 4500, "language": "C"}, {"name": "dotfiles", "stars": 280, "language": "Shell"}]},
        {"username": "gaearon", "avatar_url": "https://avatars.githubusercontent.com/u/63648", "followers": 105000, "public_repos": 15, "total_stars": 92000, "score": 92, "top_repos": [{"name": "react", "stars": 88000, "language": "JavaScript"}, {"name": "redux", "stars": 60000, "language": "JavaScript"}, {"name": "dan Abramov blog", "stars": 1200, "language": "MDX"}]},
        {"username": "sindresorhus", "avatar_url": "https://avatars.githubusercontent.com/u/170270", "followers": 88000, "public_repos": 1200, "total_stars": 280000, "score": 98, "top_repos": [{"name": "awesome", "stars": 320000, "language": "Markdown"}, {"name": "electron", "stars": 115000, "language": "JavaScript"}, {"name": "got", "stars": 14000, "language": "JavaScript"}]},
        {"username": "addyosmani", "avatar_url": "https://avatars.githubusercontent.com/u/115635", "followers": 75000, "public_repos": 85, "total_stars": 15000, "score": 88, "top_repos": [{"name": "puppeteer", "stars": 88000, "language": "JavaScript"}, {"name": "workbox", "stars": 4500, "language": "JavaScript"}, {"name": "Lighthouse", "stars": 28000, "language": "JavaScript"}]},
        {"username": "getify", "avatar_url": "https://avatars.githubusercontent.com/u/150330", "followers": 68000, "public_repos": 45, "total_stars": 85000, "score": 85, "top_repos": [{"name": "You-Dont-Know-JS", "stars": 140000, "language": "JavaScript"}, {"name": "FP-JS", "stars": 2500, "language": "JavaScript"}, {"name": "Knockout", "stars": 1000, "language": "JavaScript"}]}
    ],
    "averages": {
        "followers": 89200,
        "public_repos": 274,
        "total_stars": 116100,
        "avg_quality": 85
    }
}

@router.get("/improvement/{username}")
async def get_profile_improvement(username: str):
    try:
        user_data = await github_service.get_user_data_fast(username)
        profile = user_data["profile"]
        repos = user_data["repositories"]

        user_score = analytics_service.calculate_developer_score(repos, profile)
        technologies = analytics_service.detect_technologies(repos)

        # Use pre-calculated benchmarks (instant)
        benchmark_profiles = BENCHMARK_DATA["profiles"]
        avg_benchmark = BENCHMARK_DATA["averages"]

        # User's actual stats
        user_total_stars = sum(r.get("stars", 0) for r in repos)
        user_avg_quality = sum(r.get("quality_score", 0) for r in repos) // max(len(repos), 1)

        # Calculate gaps
        gaps = {
            "followers": {
                "user": profile.get("followers", 0),
                "benchmark": avg_benchmark["followers"],
                "gap": max(0, avg_benchmark["followers"] - profile.get("followers", 0)),
                "pct": min(100, int((profile.get("followers", 0) / max(avg_benchmark["followers"], 1)) * 100))
            },
            "public_repos": {
                "user": profile.get("public_repos", 0),
                "benchmark": avg_benchmark["public_repos"],
                "gap": max(0, avg_benchmark["public_repos"] - profile.get("public_repos", 0)),
                "pct": min(100, int((profile.get("public_repos", 0) / max(avg_benchmark["public_repos"], 1)) * 100))
            },
            "total_stars": {
                "user": user_total_stars,
                "benchmark": avg_benchmark["total_stars"],
                "gap": max(0, avg_benchmark["total_stars"] - user_total_stars),
                "pct": min(100, int((user_total_stars / max(avg_benchmark["total_stars"], 1)) * 100))
            },
            "quality": {
                "user": user_avg_quality,
                "benchmark": avg_benchmark["avg_quality"],
                "gap": max(0, avg_benchmark["avg_quality"] - user_avg_quality),
                "pct": min(100, int((user_avg_quality / max(avg_benchmark["avg_quality"], 1)) * 100))
            }
        }

        # Generate improvement suggestions
        suggestions = []

        if gaps["followers"]["pct"] < 50:
            suggestions.append({
                "category": "Visibility",
                "priority": "high",
                "title": "Grow your follower count",
                "current": f"{profile.get('followers', 0)} followers",
                "target": f"{avg_benchmark['followers']}+ followers",
                "tips": [
                    "Contribute to popular open-source projects",
                    "Write technical blog posts or tutorials",
                    "Share your work on social media (Twitter/X, LinkedIn)",
                    "Engage with other developers' work through stars and issues",
                    "Speak at meetups or conferences"
                ]
            })

        if gaps["public_repos"]["pct"] < 50:
            suggestions.append({
                "category": "Portfolio",
                "priority": "high",
                "title": "Increase your public repositories",
                "current": f"{profile.get('public_repos', 0)} repos",
                "target": f"{avg_benchmark['public_repos']}+ repos",
                "tips": [
                    "Create portfolio projects showcasing different skills",
                    "Build side projects and make them public",
                    "Contribute to open-source projects",
                    "Share utility libraries or tools you've built",
                    "Create learning projects and document your journey"
                ]
            })

        if gaps["total_stars"]["pct"] < 30:
            suggestions.append({
                "category": "Impact",
                "priority": "high",
                "title": "Build projects that earn stars",
                "current": f"{user_total_stars} total stars",
                "target": f"{avg_benchmark['total_stars']}+ total stars",
                "tips": [
                    "Solve a real problem that developers face",
                    "Create well-documented README with screenshots",
                    "Build something unique or better than existing tools",
                    "Share on Hacker News, Reddit, and dev communities",
                    "Maintain and update your projects regularly"
                ]
            })

        if gaps["quality"]["pct"] < 60:
            suggestions.append({
                "category": "Code Quality",
                "priority": "medium",
                "title": "Improve repository quality",
                "current": f"{user_avg_quality} avg quality score",
                "target": f"{avg_benchmark['avg_quality']}+ avg quality score",
                "tips": [
                    "Add comprehensive documentation and README files",
                    "Include tests with good coverage",
                    "Set up CI/CD pipelines",
                    "Use meaningful commit messages",
                    "Add contributing guidelines and license files"
                ]
            })

        # Check for missing essential profile elements
        if not profile.get("bio"):
            suggestions.append({
                "category": "Profile",
                "priority": "medium",
                "title": "Add a compelling bio",
                "current": "No bio",
                "target": "Professional bio",
                "tips": [
                    "Write a clear description of what you do",
                    "Include your tech stack and interests",
                    "Add a call-to-action or current focus",
                    "Keep it under 160 characters for impact"
                ]
            })

        if not profile.get("blog") and not profile.get("twitter_username"):
            suggestions.append({
                "category": "Networking",
                "priority": "low",
                "title": "Add external links",
                "current": "No blog or social links",
                "target": "At least one external presence",
                "tips": [
                    "Add your personal website or blog URL",
                    "Link your Twitter/X profile",
                    "Include LinkedIn for professional networking",
                    "Add links to your portfolio projects"
                ]
            })

        # Language diversity suggestion
        if len(technologies) < 3:
            suggestions.append({
                "category": "Skills",
                "priority": "medium",
                "title": "Diversify your technology stack",
                "current": f"{len(technologies)} languages",
                "target": "3+ languages",
                "tips": [
                    "Learn a new programming language each quarter",
                    "Explore different domains (web, mobile, data, ML)",
                    "Build projects using different tech stacks",
                    "Contribute to projects in unfamiliar languages"
                ]
            })

        # If everything is good
        if not suggestions:
            suggestions.append({
                "category": "Excellence",
                "priority": "info",
                "title": "You're doing great!",
                "current": "Strong profile",
                "target": "Maintain momentum",
                "tips": [
                    "Keep contributing to open-source",
                    "Mentor other developers",
                    "Share your knowledge through content",
                    "Consider speaking at events"
                ]
            })

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2, "info": 3}
        suggestions.sort(key=lambda x: priority_order.get(x["priority"], 99))

        # Calculate overall improvement score
        improvement_score = (
            gaps["followers"]["pct"] * 0.25 +
            gaps["public_repos"]["pct"] * 0.20 +
            gaps["total_stars"]["pct"] * 0.35 +
            gaps["quality"]["pct"] * 0.20
        )

        return {
            "user": {
                "username": username,
                "avatar_url": profile.get("avatar_url", ""),
                "name": profile.get("name", username),
                "bio": profile.get("bio", ""),
                "followers": profile.get("followers", 0),
                "following": profile.get("following", 0),
                "public_repos": profile.get("public_repos", 0),
                "total_stars": user_total_stars,
                "avg_quality": user_avg_quality,
                "score": user_score["total_score"],
                "technologies": technologies
            },
            "benchmarks": benchmark_profiles,
            "avg_benchmark": avg_benchmark,
            "gaps": gaps,
            "suggestions": suggestions,
            "improvement_score": int(improvement_score)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
