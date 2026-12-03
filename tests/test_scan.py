import builtins
import types

def test_collect_bounties_handles_empty_search(monkeypatch):
    # Patch gh_search to return no items, avoiding network calls.
    import radar.scan as scan

    monkeypatch.setattr(scan, "gh_search", lambda *args, **kwargs: [])
    # Also patch repo_probe to avoid actual API calls if ever invoked.
    monkeypatch.setattr(scan, "repo_probe", lambda *args, **kwargs: {})

    # Call collect_bounties; should return an empty list without raising.
    result = scan.collect_bounties(token=None, limit_repos=5)
    assert isinstance(result, list)
    assert result == []
import unittest
from unittest.mock import patch

from radar.scan import collect_bounties


class TestCollectBounties(unittest.TestCase):
    def test_collect_bounties_returns_url(self):
        # Mock issue data returned by gh_search
        mock_issue = {
            "html_url": "https://github.com/example/repo/issues/1",
            "title": "Test bounty",
            "labels": [],
            "created_at": "2026-01-01T00:00:00Z",
            "updated_at": "2026-01-02T00:00:00Z",
            "body": "Reward $100",
            "comments": 0,
        }

        # Mock gh_search to return our single issue
        with patch("radar.scan.gh_search", return_value=[mock_issue]):
            # Mock repo_probe to return minimal repo info
            with patch("radar.scan.repo_probe", return_value={"human_merged_prs": 5, "stars": 50, "forks": 10}):
                results = collect_bounties(token="dummy-token", limit_repos=1)

        # Verify we got a result and the URL field is correctly set
        self.assertEqual(len(results), 1)
        self.assertIn("url", results[0])
        self.assertEqual(results[0]["url"], mock_issue["html_url"])


if __name__ == "__main__":
    unittest.main()
