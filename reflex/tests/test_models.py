from github_analyser.models import ComparePayload, ImprovePayload, ProfilePayload, ReposPayload


def test_profile_payload_defaults_empty():
    p = ProfilePayload()
    assert p.profile.followers == 0
    assert p.repositories == []
    assert p.developer_score.total_score == 0


def test_profile_payload_ignores_extra_keys():
    p = ProfilePayload.model_validate(
        {"profile": {"login": "x", "extra": 1}, "developer_score": {"total_score": 70}, "check_extra": True}
    )
    assert p.profile.login == "x"
    assert p.developer_score.total_score == 70


def test_repos_payload_uses_commit_keys():
    r = ReposPayload.model_validate({"repositories": [{"name": "a", "commits": 3}]})
    assert r.repositories[0].commits == 3


def test_compare_payload():
    c = ComparePayload.model_validate(
        {
            "user1": {"username": "u1", "repositories": 5, "profile": {"login": "u1"}},
            "user2": {"username": "u2", "repositories": 2, "profile": {}},
        }
    )
    assert c.user1.repositories == 5
    assert c.user2.username == "u2"


def test_improve_payload_gaps_and_suggestions():
    i = ImprovePayload.model_validate(
        {
            "user": {"username": "u"},
            "gaps": {"followers": {"pct": 50}},
            "suggestions": [{"title": "t", "tips": ["a", "b"]}],
            "improvement_score": 55,
        }
    )
    assert i.gaps["followers"].pct == 50
    assert i.suggestions[0].tips == ["a", "b"]
    assert i.improvement_score == 55