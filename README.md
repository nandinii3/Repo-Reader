# 🔍 Repo Reader

### AI-based GitHub Repository Quality Analyzer with Developer Profiling and Improvement Recommendations

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square&logo=streamlit)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3-orange?style=flat-square)
![GitHub API](https://img.shields.io/badge/GitHub_API-REST_v3-black?style=flat-square&logo=github)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## 📌 Overview

**Repo Reader** is an intelligent system that evaluates any public GitHub repository and converts it into a meaningful **Score + Summary + Personalized Roadmap**. It acts as a *Repository Mirror* reflecting the real strengths and weaknesses of a developer's project exactly as a recruiter or technical mentor would see it.

---

## 🖥️ Demo


---

## ✨ Features

- **Multi-Dimensional Scoring** — Evaluates 5 dimensions with a research-backed weighted model
- **Behavioral Commit Analysis** — Detects commit consistency, bursts vs. steady work, and message quality
- **NLP README Analysis** — Checks section completeness, readability, and clarity using spaCy + textstat
- **Real-World Relevance Detection** — Scans for industry keywords (Docker, CI/CD, APIs, cloud, auth)
- **AI-Powered Summary & Roadmap** — Groq (LLaMA 3.3 70B) generates honest feedback and actionable steps
- **Light / Dark Mode Toggle** — Smooth theme switching built into the dashboard
- **Clean Streamlit Dashboard** — Professional UI with score bars, language chips, stat cards, and roadmap cards

---

## 🏗️ System Architecture

```
GitHub Repo URL
      │
      ▼
┌─────────────────────┐
│  data_fetch/        │  ← GitHub REST API (metadata, commits,
│  github_client.py   │    file tree, README, branches, PRs)
└─────────┬───────────┘
          │
      ┌───┴───┐
      │       │
      ▼       ▼
┌──────────┐  ┌────────────────────┐
│ nlp_     │  │ scoring_engine/    │
│ module/  │  │ scorer.py          │
│ readme_  │  │                    │
│ analyzer │  │ • Code Quality     │
│ .py      │  │ • Commit Consistency│
│          │  │ • Project Structure│
│ • Sections│  │ • Real-World Score │
│ • Readab.│  └────────┬───────────┘
│ • Clarity│           │
└────┬─────┘           │
     │    doc_score    │
     └────────┬────────┘
              │
              ▼
   ┌──────────────────────┐
   │ Weighted Scoring     │
   │                      │
   │ Score =              │
   │  0.25 × Code Quality │
   │  0.20 × Docs         │
   │  0.15 × Commits      │
   │  0.20 × Structure    │
   │  0.20 × Real-World   │
   └──────────┬───────────┘
              │
              ▼
   ┌──────────────────────┐
   │ recommendation_      │
   │ engine/              │
   │ roadmap_generator.py │
   │                      │
   │  Groq API            │
   │  (LLaMA 3.3 70B)     │
   │  → Summary           │
   │  → Roadmap (5 steps) │
   └──────────┬───────────┘
              │
              ▼
   ┌──────────────────────┐
   │  dashboard/app.py    │
   │  Streamlit UI        │
   │                      │
   │  Score Card          │
   │  Dimension Bars      │
   │  AI Summary          │
   │  README Coverage     │
   │  Improvement Roadmap │
   └──────────────────────┘
```

---

## 📊 Scoring Model

| Dimension | Weight | What It Measures |
|---|---|---|
| Code Quality | 25% | File variety, config files, nesting depth, linting configs |
| Documentation | 20% | README sections, readability (Flesch), length, spaCy clarity |
| Commit Consistency | 15% | Volume, frequency/week, message quality |
| Project Structure | 20% | Key files (.gitignore, tests, Dockerfile), folder organization |
| Real-World Relevance | 20% | Industry keywords: Docker, CI/CD, API, auth, cloud, DB |

**Badge Levels:**
- 🟡 `Beginner` — 0 to 40
- 🔵 `Intermediate` — 41 to 70
- 🟢 `Advanced` — 71 to 100

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| **Language** | Python 3.10+ |
| **Frontend / UI** | Streamlit |
| **GitHub Data** | GitHub REST API v3 via `requests` |
| **NLP** | spaCy (`en_core_web_sm`), `textstat`, `nltk` |
| **Scoring / ML** | `scikit-learn`, custom weighted model |
| **AI Summary & Roadmap** | Groq API — LLaMA 3.3 70B Versatile |
| **Environment** | `python-dotenv` |
| **HTTP Client** | `requests`, `httpx` |
| **Git Analysis** | `gitpython` |
| **Data Handling** | `pandas` |

---

## 📁 Project Structure

```
repo_reader/
│
├── dashboard/
│   └── app.py                  # Streamlit UI — full dashboard
│
├── data_fetch/
│   └── github_client.py        # GitHub API — all data fetching
│
├── nlp_module/
│   └── readme_analyzer.py      # README NLP analysis
│
├── recommendation_engine/
│   └── roadmap_generator.py    # Groq AI summary + roadmap
│
├── scoring_engine/
│   └── scorer.py               # Weighted scoring engine
│
├── utils/
│   └── helper.py               # Shared utilities
│
├── main.py                     # CLI entry point + pipeline wiring
├── .env                        # API keys (not committed)
├── .gitignore
└── requirements.txt
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/repo-reader.git
cd repo-reader
```

### 2. Create and activate virtual environment

```bash
# Create
python -m venv venv

# Activate — Windows
venv\Scripts\activate

# Activate — Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
GITHUB_TOKEN=ghp_your_github_personal_access_token
GROQ_API_KEY=gsk_your_groq_api_key
```

### 5. Run the app

```bash
# Streamlit dashboard
streamlit run dashboard/app.py

# OR CLI mode
python main.py https://github.com/owner/repository
```

---

## 🚀 Usage

1. Open the app at `http://localhost:8501`
2. Paste any **public** GitHub repository URL into the input field
3. Click **Analyze**
4. View your Score, Dimension Breakdown, AI Summary, README Coverage, and Improvement Roadmap

### CLI Usage

```bash
python main.py https://github.com/pallets/flask
```

**Example output:**

```
Analyzing: https://github.com/pallets/flask

Fetching repository data...
Analyzing README...
Computing scores...
Generating AI summary and roadmap...

============================================================
  REPO READER ANALYSIS: flask
============================================================

Final Score : 84.3/100  [Advanced]

Dimension Breakdown:
  Code Quality         : 91.0/100
  Documentation        : 78.5/100
  Commit Consistency   : 88.0/100
  Project Structure    : 95.0/100
  Real-World Relevance : 60.0/100

Summary:
  Flask demonstrates excellent project structure and commit
  discipline. Documentation is solid but could expand usage
  examples. Real-world keyword coverage is moderate.

Improvement Roadmap:
  1. Add Docker and deployment configuration files
  2. Expand README with a quickstart code example
  3. Add CONTRIBUTING.md with PR guidelines
  4. Introduce GitHub Actions CI workflow
  5. Add issue templates for bug reports and features
============================================================
```

---

## 🔬 Research Depth

What sets Repo Reader apart from a simple rule-based checker:

**Behavioral Commit Insights** — Instead of just counting commits, the system measures commit frequency over time, detects contribution bursts vs. steady work, and scores message quality using regex pattern matching.

**NLP README Analysis** — Uses spaCy for sentence-level clarity scoring and textstat for Flesch readability — not just keyword matching.

**Real-World Relevance Score** — Scans across description, README, and file paths for 24 industry-grade keywords to estimate how production-ready a project is.

**Smart Weighted Scoring** — Each dimension contributes a calibrated weight to the final score, making results interpretable and reproducible.

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

---

## 📄 License

This project is licensed under the MIT License.

---

## 👤 Author

Built for the **GitGrade Hackathon** — UnsaidTalks  
Theme: AI + Code Analysis + Developer Profiling

---

> *"A GitHub repository is a developer's tangible work. Repo Reader makes that work speak for itself."*