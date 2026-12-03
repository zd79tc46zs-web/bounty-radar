import pytest
from radar import scan

def test_collect_bounties_no_results(monkeypatch):
    # Mock gh_search to return no items and repo_probe to return empty dicts
    monkeypatch.setattr(scan, "gh_search", lambda q, per_page=30, token=None: [])
    monkeypatch.setattr(scan, "repo_probe", lambda owner, repo, token=None: {})
    result = scan.collect_bounties(token=None, limit_repos=5)
    assert isinstance(result, list)
    assert result == []