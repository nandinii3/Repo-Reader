import re
from datetime import datetime


def is_valid_github_url(url: str) -> bool:
    """Validate that the URL looks like a GitHub repo URL."""
    pattern = r"^https?://github\.com/[\w\-\.]+/[\w\-\.]+/?$"
    return bool(re.match(pattern, url.strip()))


def normalize_github_url(url: str) -> str:
    """Strip trailing slashes and .git suffix."""
    url = url.strip().rstrip("/")
    if url.endswith(".git"):
        url = url[:-4]
    return url


def format_score(score: float) -> str:
    """Format a float score as 'XX.X/100'."""
    return f"{score:.1f}/100"


def commits_per_week(commits: list) -> float:
    """Calculate average commits per week from commit list."""
    if not commits:
        return 0.0
    dates = []
    for c in commits:
        try:
            date_str = c["commit"]["author"]["date"]
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            dates.append(dt)
        except Exception:
            continue
    if len(dates) < 2:
        return float(len(dates))
    dates.sort()
    span_days = max(1, (dates[-1] - dates[0]).days)
    return round(len(dates) / (span_days / 7), 2)


def top_languages(languages: dict, top_n: int = 3) -> list:
    """Return top N languages by bytes."""
    sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)
    return [lang for lang, _ in sorted_langs[:top_n]]


def truncate_text(text: str, max_chars: int = 500) -> str:
    """Truncate text to max_chars, appending ellipsis if needed."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "..."


def safe_get(d, *keys, default=None):
    """Safely navigate nested dicts."""
    for key in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(key, default)  # type: ignore[union-attr]
    return d