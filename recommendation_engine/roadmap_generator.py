import os
import requests
from dotenv import load_dotenv

load_dotenv()

MODEL = "llama-3.3-70b-versatile"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def _call_groq(prompt: str) -> str:
    """Call Groq API — free, fast, no rate limit issues."""
    api_key = os.getenv("GROQ_API_KEY")  # read AFTER load_dotenv, not at import time
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from your .env file")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1024,
        "temperature": 0.4,
    }
    response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=30)

    if not response.ok:
        raise RuntimeError(
            f"Groq API error {response.status_code}: {response.text[:300]}"
        )

    return response.json()["choices"][0]["message"]["content"].strip()


def build_prompt(repo_data: dict, scores: dict) -> str:
    metadata = repo_data.get("metadata", {})
    languages = list(repo_data.get("languages", {}).keys())
    readme_snippet = (repo_data.get("readme", "") or "")[:800]
    dimensions = scores.get("dimensions", {})
    final_score = scores.get("final_score", 0)
    badge = scores.get("badge", "")

    commit_count = len(repo_data.get("commits", []))
    branch_count = len(repo_data.get("branches", []))
    pr_count = len(repo_data.get("pull_requests", []))
    file_count = len([f for f in repo_data.get("file_tree", []) if f.get("type") == "blob"])

    return f"""You are an expert software engineering mentor analyzing a GitHub repository for a developer.

Repository: {metadata.get('name', 'Unknown')}
Description: {metadata.get('description', 'No description')}
Primary Language: {metadata.get('language', 'Unknown')}
All Languages: {', '.join(languages) if languages else 'Unknown'}
Stars: {metadata.get('stars', 0)} | Forks: {metadata.get('forks', 0)}
Total Commits: {commit_count} | Branches: {branch_count} | Pull Requests: {pr_count}
Total Files: {file_count}
License: {metadata.get('license', 'None')}

README Excerpt:
\"\"\"
{readme_snippet if readme_snippet else 'No README found.'}
\"\"\"

Quality Scores (out of 100):
- Code Quality:         {dimensions.get('code_quality', 0):.1f}
- Documentation:        {dimensions.get('documentation', 0):.1f}
- Commit Consistency:   {dimensions.get('commit_consistency', 0):.1f}
- Project Structure:    {dimensions.get('project_structure', 0):.1f}
- Real-World Relevance: {dimensions.get('real_world_relevance', 0):.1f}
- FINAL SCORE:          {final_score}/100 ({badge})

Based on this analysis, provide your response in EXACTLY this format:

SUMMARY:
[Write 2-3 honest, specific sentences about this repo's strengths and weaknesses. Be direct and constructive.]

ROADMAP:
- Step 1: [specific actionable improvement for this repo]
- Step 2: [specific actionable improvement for this repo]
- Step 3: [specific actionable improvement for this repo]
- Step 4: [specific actionable improvement for this repo]
- Step 5: [specific actionable improvement for this repo]

Write exactly 5 steps. Each must be specific to this repo's actual gaps. Do not be generic."""


def generate_summary_and_roadmap(repo_data: dict, scores: dict) -> dict:
    """Call Groq API (free) to generate repo summary and improvement roadmap."""
    prompt = build_prompt(repo_data, scores)

    try:
        response_text = _call_groq(prompt)
    except Exception as e:
        return {
            "summary": f"Could not generate AI summary: {str(e)}",
            "roadmap": ["Check your GROQ_API_KEY in .env and try again."],
        }

    summary = ""
    roadmap = []

    if "SUMMARY:" in response_text and "ROADMAP:" in response_text:
        parts = response_text.split("ROADMAP:")
        summary = parts[0].replace("SUMMARY:", "").strip()
        roadmap_raw = parts[1].strip()

        for line in roadmap_raw.split("\n"):
            line = line.strip()
            if not line:
                continue

            # Format 1: "- Step N: text"  or  "- text"
            if line.startswith("-"):
                text = line.lstrip("-").strip()
                if text.lower().startswith("step"):
                    colon = text.find(":")
                    if colon != -1:
                        text = text[colon + 1:].strip()
                if text:
                    roadmap.append(text)

            # Format 2: "1. text"  or  "1) text"
            elif line[0].isdigit():
                text = line.lstrip("0123456789").lstrip(".").lstrip(")").strip()
                if text.lower().startswith("step"):
                    colon = text.find(":")
                    if colon != -1:
                        text = text[colon + 1:].strip()
                if text:
                    roadmap.append(text)

            # Format 3: legacy checkmark fallback
            elif line.startswith("\u2705"):
                text = line[1:].strip()
                if text:
                    roadmap.append(text)

    else:
        # Fallback: return raw response as summary
        summary = response_text

    return {
        "summary": summary,
        "roadmap": roadmap,
    }