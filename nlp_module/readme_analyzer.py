import textstat  # type: ignore[attr-defined]

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except Exception:
    SPACY_AVAILABLE = False


# ---------------------------------------------------------------------------
# SECTION DETECTION
# ---------------------------------------------------------------------------
EXPECTED_SECTIONS = {
    "installation": ["install", "getting started", "setup", "prerequisites", "requirements"],
    "usage":        ["usage", "how to use", "examples", "quickstart", "quick start", "run"],
    "features":     ["features", "what it does", "capabilities", "about", "overview"],
    "license":      ["license", "licensing", "mit", "apache", "gpl"],
    "contributing": ["contributing", "contribution", "pull request", "how to contribute"],
    "description":  ["description", "introduction", "about", "what is"],
}


def detect_sections(readme: str) -> dict:
    readme_lower = readme.lower()
    return {
        section: any(kw in readme_lower for kw in keywords)
        for section, keywords in EXPECTED_SECTIONS.items()
    }


def section_score(found_sections: dict) -> float:
    if not found_sections:
        return 0.0
    present = sum(1 for v in found_sections.values() if v)
    return round((present / len(found_sections)) * 40, 2)


# ---------------------------------------------------------------------------
# READABILITY
# ---------------------------------------------------------------------------
def readability_score(readme: str) -> float:
    if not readme or len(readme.split()) < 20:
        return 0.0
    try:
        flesch = textstat.flesch_reading_ease(readme)  # type: ignore[attr-defined]
        return round(min(30, max(0, (flesch / 100) * 30)), 2)
    except Exception:
        return 0.0


# ---------------------------------------------------------------------------
# LENGTH
# ---------------------------------------------------------------------------
def length_score(readme: str) -> float:
    word_count = len(readme.split())
    if word_count < 50:
        return 0.0
    elif word_count < 150:
        return 5.0
    elif word_count < 300:
        return 10.0
    elif word_count < 600:
        return 15.0
    return 20.0


# ---------------------------------------------------------------------------
# CLARITY (spaCy optional)
# ---------------------------------------------------------------------------
def clarity_score(readme: str) -> float:
    if not SPACY_AVAILABLE or not readme:
        return 5.0
    try:
        doc = nlp(readme[:5000])
        sentences = list(doc.sents)
        if not sentences:
            return 5.0
        avg_len = sum(len(sent) for sent in sentences) / len(sentences)
        if avg_len <= 25:
            return 10.0
        elif avg_len <= 40:
            return 7.0
        return 4.0
    except Exception:
        return 5.0


# ---------------------------------------------------------------------------
# MASTER FUNCTION
# ---------------------------------------------------------------------------
def analyze_readme(readme: str) -> dict:
    if not readme:
        return {
            "doc_score": 0.0,
            "sections_found": {},
            "section_score": 0.0,
            "readability_score": 0.0,
            "length_score": 0.0,
            "clarity_score": 0.0,
            "word_count": 0,
        }

    found_sections = detect_sections(readme)
    s_score = section_score(found_sections)
    r_score = readability_score(readme)
    l_score = length_score(readme)
    c_score = clarity_score(readme)

    total = round(min(100, s_score + r_score + l_score + c_score), 2)

    return {
        "doc_score": total,
        "sections_found": found_sections,
        "section_score": s_score,
        "readability_score": r_score,
        "length_score": l_score,
        "clarity_score": c_score,
        "word_count": len(readme.split()),
    }