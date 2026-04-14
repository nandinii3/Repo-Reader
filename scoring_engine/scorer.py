from datetime import datetime
import re


# ---------------------------------------------------------------------------
# REAL-WORLD RELEVANCE
# ---------------------------------------------------------------------------
INDUSTRY_KEYWORDS = [
    "api", "docker", "deployment", "authentication", "database",
    "ci/cd", "cloud", "aws", "jwt", "redis", "kubernetes", "nginx",
    "postgresql", "mongodb", "oauth", "rest", "graphql", "microservice",
    "terraform", "github actions", "azure", "gcp", "s3", "lambda",
]


def score_real_world_relevance(repo_data: dict) -> float:
    text = " ".join([
        repo_data["metadata"].get("description", "") or "",
        repo_data.get("readme", "") or "",
        " ".join(repo_data.get("languages", {}).keys()),
    ]).lower()

    matched = sum(1 for kw in INDUSTRY_KEYWORDS if kw in text)
    score = min(100, (matched / len(INDUSTRY_KEYWORDS)) * 100 * 2.5)
    return round(score, 2)


# ---------------------------------------------------------------------------
# PROJECT STRUCTURE
# ---------------------------------------------------------------------------
GOOD_FILES = [
    ".gitignore", "readme", "license", "requirements.txt",
    "setup.py", "setup.cfg", "pyproject.toml", "dockerfile",
    "docker-compose.yml", ".env.example", "makefile",
    "contributing.md", "changelog.md", ".github",
]

TEST_PATTERNS = ["test_", "_test", "/tests/", "/test/", "spec.js", ".test.js", ".spec.ts"]


def score_project_structure(file_tree: list) -> float:
    if not file_tree:
        return 10.0

    all_paths = [f["path"].lower() for f in file_tree if "path" in f]
    all_names = [p.split("/")[-1] for p in all_paths]

    found_good = sum(
        1 for gf in GOOD_FILES
        if any(gf in name or gf in path for name, path in zip(all_names, all_paths))
    )
    structure_score = min(50, (found_good / len(GOOD_FILES)) * 100)

    has_tests = any(any(pat in path for pat in TEST_PATTERNS) for path in all_paths)
    test_score = 30 if has_tests else 0

    num_dirs = len(set("/".join(p.split("/")[:-1]) for p in all_paths if "/" in p))
    org_score = min(20, num_dirs * 2)

    return round(structure_score + test_score + org_score, 2)


# ---------------------------------------------------------------------------
# CODE QUALITY
# ---------------------------------------------------------------------------
def score_code_quality(file_tree: list) -> float:
    if not file_tree:
        return 10.0

    all_paths = [f["path"].lower() for f in file_tree if "path" in f]
    blobs = [f for f in file_tree if f.get("type") == "blob"]
    total_files = len(blobs)

    if total_files == 0:
        return 10.0

    file_variety_score = min(40, total_files * 1.5)

    quality_files = [
        ".eslintrc", ".prettierrc", "pylintrc", ".flake8", "mypy.ini",
        "pytest.ini", "tox.ini", ".editorconfig", "sonar-project.properties",
    ]
    config_found = sum(1 for qf in quality_files if any(qf in p for p in all_paths))
    config_score = min(30, config_found * 10)

    single_file_penalty = 20 if total_files == 1 else 0

    nested = sum(1 for p in all_paths if p.count("/") >= 2)
    nesting_score = min(30, nested * 2)

    raw = file_variety_score + config_score + nesting_score - single_file_penalty
    return round(min(100, max(0, raw)), 2)


# ---------------------------------------------------------------------------
# COMMIT CONSISTENCY
# ---------------------------------------------------------------------------
def score_commit_consistency(commits: list) -> float:
    if not commits:
        return 0.0

    total_commits = len(commits)
    volume_score = min(30, total_commits * 0.5)

    dates = []
    for c in commits:
        try:
            date_str = c["commit"]["author"]["date"]
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            dates.append(dt)
        except Exception:
            continue

    if dates:
        dates.sort()
        span_days = max(1, (dates[-1] - dates[0]).days)
        weeks = max(1, span_days / 7)
        avg_per_week = total_commits / weeks
        frequency_score = min(30, avg_per_week * 5)
    else:
        frequency_score = 0

    bad_patterns = re.compile(
        r"^(fix|update|commit|test|wip|misc|temp|changes|stuff|edit|work)\.?$",
        re.IGNORECASE,
    )
    messages = [c["commit"]["message"].strip().split("\n")[0] for c in commits[:50]]
    good_messages = sum(1 for m in messages if len(m) > 10 and not bad_patterns.match(m))
    message_score = min(40, (good_messages / max(1, len(messages))) * 40)

    return round(min(100, volume_score + frequency_score + message_score), 2)


# ---------------------------------------------------------------------------
# WEIGHTED FINAL SCORE
# ---------------------------------------------------------------------------
WEIGHTS = {
    "code_quality": 0.25,
    "documentation": 0.20,
    "commit_consistency": 0.15,
    "project_structure": 0.20,
    "real_world_relevance": 0.20,
}


def get_badge(score: float) -> str:
    if score <= 40:
        return "Beginner"
    elif score <= 70:
        return "Intermediate"
    else:
        return "Advanced"


def compute_all_scores(repo_data: dict, doc_score: float) -> dict:
    code_quality = score_code_quality(repo_data.get("file_tree", []))
    commit_consistency = score_commit_consistency(repo_data.get("commits", []))
    project_structure = score_project_structure(repo_data.get("file_tree", []))
    real_world_relevance = score_real_world_relevance(repo_data)

    dimensions = {
        "code_quality": code_quality,
        "documentation": doc_score,
        "commit_consistency": commit_consistency,
        "project_structure": project_structure,
        "real_world_relevance": real_world_relevance,
    }

    final_score = sum(dimensions[k] * WEIGHTS[k] for k in WEIGHTS)
    final_score = round(final_score, 1)

    return {
        "dimensions": dimensions,
        "final_score": final_score,
        "badge": get_badge(final_score),
    }