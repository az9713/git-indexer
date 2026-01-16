"""
GitHub API client for fetching repo metadata.

Requires GITHUB_TOKEN environment variable for higher rate limits.
"""

import os
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import urllib.request
import urllib.error
import json


@dataclass
class RepoData:
    """Repository data from GitHub API."""
    github_id: int
    full_name: str
    owner: str
    name: str
    description: Optional[str]
    url: str
    homepage_url: Optional[str]
    language: Optional[str]
    license: Optional[str]
    stars: int
    forks: int
    open_issues: int
    last_commit_at: Optional[datetime]
    created_at: Optional[datetime]
    default_branch: str
    topics: list[str]
    readme_content: Optional[str] = None


class GitHubClient:
    """Simple GitHub API client using urllib (no dependencies)."""

    BASE_URL = "https://api.github.com"

    def __init__(self, token: Optional[str] = None):
        self.token = token or os.environ.get("GITHUB_TOKEN")
        self._rate_limit_remaining = 60
        self._rate_limit_reset = 0

    def _headers(self) -> dict:
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "capability-index-bot",
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        return headers

    def _request(self, url: str) -> dict:
        """Make a request to GitHub API with rate limiting."""
        # Check rate limit
        if self._rate_limit_remaining <= 1:
            wait_time = self._rate_limit_reset - time.time()
            if wait_time > 0:
                print(f"Rate limited. Waiting {wait_time:.0f}s...")
                time.sleep(wait_time + 1)

        req = urllib.request.Request(url, headers=self._headers())

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                # Update rate limit info
                self._rate_limit_remaining = int(
                    response.headers.get("X-RateLimit-Remaining", 60)
                )
                self._rate_limit_reset = int(
                    response.headers.get("X-RateLimit-Reset", 0)
                )
                return json.loads(response.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise ValueError(f"Repository not found: {url}")
            elif e.code == 403:
                # Rate limited
                self._rate_limit_remaining = 0
                self._rate_limit_reset = int(
                    e.headers.get("X-RateLimit-Reset", time.time() + 60)
                )
                raise RuntimeError(f"Rate limited until {self._rate_limit_reset}")
            else:
                raise RuntimeError(f"GitHub API error {e.code}: {e.reason}")

    def get_repo(self, owner: str, name: str) -> RepoData:
        """Fetch repository metadata."""
        url = f"{self.BASE_URL}/repos/{owner}/{name}"
        data = self._request(url)

        # Parse dates
        last_commit = None
        if data.get("pushed_at"):
            last_commit = datetime.fromisoformat(data["pushed_at"].replace("Z", "+00:00"))

        created = None
        if data.get("created_at"):
            created = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))

        # Extract license
        license_name = None
        if data.get("license"):
            license_name = data["license"].get("spdx_id")

        return RepoData(
            github_id=data["id"],
            full_name=data["full_name"],
            owner=data["owner"]["login"],
            name=data["name"],
            description=data.get("description"),
            url=data["html_url"],
            homepage_url=data.get("homepage"),
            language=data.get("language"),
            license=license_name,
            stars=data.get("stargazers_count", 0),
            forks=data.get("forks_count", 0),
            open_issues=data.get("open_issues_count", 0),
            last_commit_at=last_commit,
            created_at=created,
            default_branch=data.get("default_branch", "main"),
            topics=data.get("topics", []),
        )

    def get_readme(self, owner: str, name: str, max_chars: int = 4000) -> Optional[str]:
        """Fetch README content (truncated)."""
        url = f"{self.BASE_URL}/repos/{owner}/{name}/readme"

        try:
            req = urllib.request.Request(url, headers={
                **self._headers(),
                "Accept": "application/vnd.github.v3.raw",
            })
            with urllib.request.urlopen(req, timeout=30) as response:
                content = response.read().decode("utf-8", errors="ignore")
                return content[:max_chars]
        except urllib.error.HTTPError:
            return None

    def get_file_tree(self, owner: str, name: str, branch: str = "main") -> list[str]:
        """Get list of files in repo (top-level only for now)."""
        url = f"{self.BASE_URL}/repos/{owner}/{name}/git/trees/{branch}"

        try:
            data = self._request(url)
            return [item["path"] for item in data.get("tree", []) if item["type"] == "blob"]
        except (ValueError, RuntimeError):
            return []

    def search_repos(
        self,
        query: str,
        sort: str = "stars",
        order: str = "desc",
        per_page: int = 30,
        page: int = 1,
    ) -> list[dict]:
        """Search for repositories."""
        import urllib.parse
        encoded_query = urllib.parse.quote(query)
        url = f"{self.BASE_URL}/search/repositories?q={encoded_query}&sort={sort}&order={order}&per_page={per_page}&page={page}"

        data = self._request(url)
        return data.get("items", [])


# Quick test
if __name__ == "__main__":
    client = GitHubClient()

    # Test with a known repo
    repo = client.get_repo("Textualize", "rich")
    print(f"Repo: {repo.full_name}")
    print(f"Stars: {repo.stars}")
    print(f"Language: {repo.language}")
    print(f"Topics: {repo.topics}")
    print(f"Description: {repo.description}")

    readme = client.get_readme("Textualize", "rich")
    if readme:
        print(f"\nREADME preview ({len(readme)} chars):")
        print(readme[:500] + "...")
