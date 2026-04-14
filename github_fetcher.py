"""GitHub URL validation and Python file fetching utilities."""

from __future__ import annotations

from urllib.parse import urlparse

import requests

from exceptions import GitHubFetchError, InvalidGitHubURLError


_ALLOWED_HOSTS = {"github.com", "www.github.com", "raw.githubusercontent.com"}


def normalize_raw_github_url(url: str) -> str:
    """Convert a GitHub file URL into a raw GitHub URL."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme not in {"http", "https"}:
        raise InvalidGitHubURLError("URL must start with http:// or https://")
    if parsed.netloc not in _ALLOWED_HOSTS:
        raise InvalidGitHubURLError("Only github.com links are supported")

    clean_path = parsed.path.strip("/")
    if not clean_path.endswith(".py"):
        raise InvalidGitHubURLError("Only .py files can be analyzed")

    if parsed.netloc == "raw.githubusercontent.com":
        return f"https://raw.githubusercontent.com/{clean_path}"

    parts = clean_path.split("/")
    # github.com/{user}/{repo}/blob/{branch}/{path}.py
    if len(parts) < 5 or parts[2] != "blob":
        raise InvalidGitHubURLError("Use a GitHub file URL in /blob/ format")

    user, repo, branch = parts[0], parts[1], parts[3]
    file_path = "/".join(parts[4:])
    return f"https://raw.githubusercontent.com/{user}/{repo}/{branch}/{file_path}"


def fetch_github_python_file(url: str, timeout: int = 12) -> str:
    """Fetch Python source code from a GitHub URL."""
    raw_url = normalize_raw_github_url(url)

    try:
        response = requests.get(raw_url, timeout=timeout)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise GitHubFetchError(f"Failed to fetch GitHub file: {exc}") from exc

    content = response.text
    if not content.strip():
        raise GitHubFetchError("Fetched file is empty")

    return content
