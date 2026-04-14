import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.github.com"


def _headers() -> dict:
    """Build headers fresh each call so token is always read after load_dotenv."""
    token = os.getenv("GITHUB_TOKEN")
    return {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
    }


def parse_repo_path(url: str) -> str:
    """Extract 'owner/repo' from a GitHub URL."""
    url = url.rstrip("/")
    url = url.replace("https://github.com/", "").replace("http://github.com/", "")
    return url


def get_repo_metadata(repo_path: str) -> dict:
    """Fetch basic repo metadata."""
    response = requests.get(f"{BASE_URL}/repos/{repo_path}", headers=_headers())
    response.raise_for_status()
    data = response.json()
    return {
        "name": data.get("name"),
        "description": data.get("description", ""),
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "open_issues": data.get("open_issues_count", 0),
        "default_branch": data.get("default_branch", "main"),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
        "language": data.get("language", ""),
        "size": data.get("size", 0),
        "has_wiki": data.get("has_wiki", False),
        "license": data.get("license", {}).get("name", "None") if data.get("license") else "None",
    }


def get_languages(repo_path: str) -> dict:
    """Fetch languages used in the repo."""
    response = requests.get(f"{BASE_URL}/repos/{repo_path}/languages", headers=_headers())
    response.raise_for_status()
    return response.json()


def get_commits(repo_path: str, max_pages: int = 5) -> list:
    """Fetch commit history (up to max_pages * 100 commits)."""
    commits = []
    for page in range(1, max_pages + 1):
        url = f"{BASE_URL}/repos/{repo_path}/commits?per_page=100&page={page}"
        response = requests.get(url, headers=_headers())
        if response.status_code != 200:
            break
        data = response.json()
        if not data:
            break
        commits.extend(data)
    return commits


def get_file_tree(repo_path: str, branch: str = "main") -> list:
    """Fetch the full file tree of the repo."""
    url = f"{BASE_URL}/repos/{repo_path}/git/trees/{branch}?recursive=1"
    response = requests.get(url, headers=_headers())
    if response.status_code == 404:
        url = f"{BASE_URL}/repos/{repo_path}/git/trees/master?recursive=1"
        response = requests.get(url, headers=_headers())
    if response.status_code != 200:
        return []
    return response.json().get("tree", [])


def get_readme(repo_path: str) -> str:
    """Fetch README content (decoded)."""
    response = requests.get(f"{BASE_URL}/repos/{repo_path}/readme", headers=_headers())
    if response.status_code != 200:
        return ""
    content = response.json().get("content", "")
    try:
        return base64.b64decode(content).decode("utf-8", errors="ignore")
    except Exception:
        return ""


def get_branches(repo_path: str) -> list:
    """Fetch list of branches."""
    response = requests.get(f"{BASE_URL}/repos/{repo_path}/branches", headers=_headers())
    if response.status_code != 200:
        return []
    return response.json()


def get_pull_requests(repo_path: str, state: str = "all") -> list:
    """Fetch pull requests."""
    url = f"{BASE_URL}/repos/{repo_path}/pulls?state={state}&per_page=100"
    response = requests.get(url, headers=_headers())
    if response.status_code != 200:
        return []
    return response.json()


def fetch_all_repo_data(github_url: str) -> dict:
    """Master function: fetch all data for a given GitHub repo URL."""
    repo_path = parse_repo_path(github_url)
    print(f"[github_client] Fetching data for: {repo_path}")

    metadata = get_repo_metadata(repo_path)
    languages = get_languages(repo_path)
    commits = get_commits(repo_path)
    file_tree = get_file_tree(repo_path, branch=metadata.get("default_branch", "main"))
    readme = get_readme(repo_path)
    branches = get_branches(repo_path)
    pull_requests = get_pull_requests(repo_path)

    return {
        "repo_path": repo_path,
        "metadata": metadata,
        "languages": languages,
        "commits": commits,
        "file_tree": file_tree,
        "readme": readme,
        "branches": branches,
        "pull_requests": pull_requests,
    }