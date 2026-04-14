import sys
from data_fetch.github_client import fetch_all_repo_data
from nlp_module.readme_analyzer import analyze_readme
from scoring_engine.scorer import compute_all_scores
from recommendation_engine.roadmap_generator import generate_summary_and_roadmap
from utils.helper import is_valid_github_url, normalize_github_url, format_score


def analyze_repository(github_url: str) -> dict:
    """
    Full pipeline: fetch -> analyze -> score -> generate roadmap.
    Returns a complete result dict ready for display.
    """
    github_url = normalize_github_url(github_url)
    if not is_valid_github_url(github_url):
        raise ValueError(f"Invalid GitHub URL: {github_url}")

    print(f"\nAnalyzing: {github_url}\n")

    print("Fetching repository data...")
    repo_data = fetch_all_repo_data(github_url)

    print("Analyzing README...")
    readme_analysis = analyze_readme(repo_data.get("readme", ""))
    doc_score = readme_analysis["doc_score"]

    print("Computing scores...")
    scores = compute_all_scores(repo_data, doc_score)

    print("Generating AI summary and roadmap...")
    ai_output = generate_summary_and_roadmap(repo_data, scores)

    return {
        "repo_url": github_url,
        "repo_name": repo_data["metadata"].get("name", ""),
        "metadata": repo_data["metadata"],
        "languages": repo_data["languages"],
        "commit_count": len(repo_data.get("commits", [])),
        "branch_count": len(repo_data.get("branches", [])),
        "pr_count": len(repo_data.get("pull_requests", [])),
        "file_count": len([f for f in repo_data.get("file_tree", []) if f.get("type") == "blob"]),
        "readme_analysis": readme_analysis,
        "scores": scores,
        "summary": ai_output["summary"],
        "roadmap": ai_output["roadmap"],
    }


def print_results(result: dict):
    """Pretty-print results to terminal."""
    scores = result["scores"]
    dims = scores["dimensions"]

    print("\n" + "=" * 60)
    print(f"  REPO READER ANALYSIS: {result['repo_name']}")
    print("=" * 60)

    print(f"\nFinal Score : {scores['final_score']}/100  [{scores['badge']}]")
    print("\nDimension Breakdown:")
    print(f"  Code Quality         : {format_score(dims['code_quality'])}")
    print(f"  Documentation        : {format_score(dims['documentation'])}")
    print(f"  Commit Consistency   : {format_score(dims['commit_consistency'])}")
    print(f"  Project Structure    : {format_score(dims['project_structure'])}")
    print(f"  Real-World Relevance : {format_score(dims['real_world_relevance'])}")

    print(f"\nSummary:\n  {result['summary']}")

    print("\nImprovement Roadmap:")
    for i, step in enumerate(result["roadmap"], 1):
        print(f"  {i}. {step}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage  : python main.py <github_repo_url>")
        print("Example: python main.py https://github.com/pallets/flask")
        sys.exit(1)

    url = sys.argv[1]
    try:
        result = analyze_repository(url)
        print_results(result)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)