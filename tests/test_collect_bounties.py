import builtins
import json
import types
import pytest

# Import the module under test
import radar.scan as scan

def test_collect_bounties_basic(monkeypatch):
    # Mock gh_search to return a single bounty issue
    mock_issue = {
        "html_url": "https://github.com/example/repo/issues/1",
        "title": "Add feature X",
        "body": "Implement feature X. $100 reward.",
        "labels": [{"name": "bounty"}],
        "created_at": "2026-10-01T12:00:00Z",
        "updated_at": "2026-10-02T12:00:00Z",
        "comments": 0,
        "assignee": None,
    }

    def mock_gh_search(query, per_page=30, token=None):
        # Return the mock issue regardless of query
        return [mock_issue]

    # Mock repo_probe to return minimal repo info
    mock_repo_info = {
        "human_merged_prs": 5,
        "closed_bounties": 2,
        "stars": 50,
        "forks": 10,
        "pushed_at": "2026-11-20T12:00:00Z",
        "created_at": "2025-01-01T00:00:00Z",
        "archived": False,
    }

    def mock_repo_probe(owner, repo, token=None):
        assert owner == "example"
        assert repo == "repo"
        return mock_repo_info

    # Patch the functions in the scan module
    monkeypatch.setattr(scan, "gh_search", mock_gh_search)
    monkeypatch.setattr(scan, "repo_probe", mock_repo_probe)

    # Run the function under test
    results = scan.collect_bounties(token="dummy-token", limit_repos=5)

    # Verify that results contain the expected structure
    assert isinstance(results, list)
    assert len(results) == 1
    result = results[0]
    assert result["number"] == "1"
    assert result["title"] == "Add feature X"
    assert result["url"] == "https://github.com/example/repo/issues/1"
    assert result["repo"] == "example/repo"
    # Ensure analysis contains a score and amount extracted from the body
    analysis = result["analysis"]
    assert isinstance(analysis, dict)
    assert "score" in analysis
    assert "amount" in analysis
    # Amount should be extracted as 100.0 from the body text
    assert analysis["amount"] == 100.0