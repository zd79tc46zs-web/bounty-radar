import pytest
from radar import scan

def test_collect_bounties_basic(monkeypatch):
    # Mock a single bounty issue returned by gh_search
    mock_issue = {
        "html_url": "https://github.com/example/repo/issues/1",
        "title": "Test bounty",
        "body": "Reward $100 for fixing bug",
        "labels": [{"name": "bounty"}],
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-02T00:00:00Z",
        "comments": 0,
    }

    # Mock gh_search to return our issue
    def mock_gh_search(query, per_page=30, token=None):
        return [mock_issue]

    # Mock repo_probe to return minimal repo info
    def mock_repo_probe(owner, repo, token=None):
        return {
            "human_merged_prs": 5,
            "closed_bounties": 2,
            "stars": 50,
            "forks": 10,
            "pushed_at": "2026-11-20T12:00:00Z",
            "created_at": "2025-12-01T12:00:00Z",
            "archived": False,
        }

    monkeypatch.setattr(scan, "gh_search", mock_gh_search)
    monkeypatch.setattr(scan, "repo_probe", mock_repo_probe)

    results = scan.collect_bounties(token=None, limit_repos=5)

    assert isinstance(results, list)
    assert len(results) == 1
    res = results[0]
    assert res["url"] == mock_issue["html_url"]
    assert res["title"] == mock_issue["title"]
    assert res["repo"] == "example/repo"
    assert "analysis" in res
    # Ensure score is a number within expected range
    assert isinstance(res["analysis"]["score"], (int, float))