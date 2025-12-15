import re
from typing import Dict, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SECTION_HEADERS = [
    "education", "experience", "work experience", "projects", "skills",
    "certifications", "summary", "leadership", "activities",
    "technical skills", "selected projects", "employment", "professional experience"
]

# Common alias/synonym normalization for better matching
ALIASES = {
    "js": ["javascript", "js"],
    "ts": ["typescript", "ts"],
    "node": ["node", "nodejs", "node.js"],
    "react": ["react", "reactjs", "react.js"],
    "next.js": ["next.js", "nextjs", "next"],
    "c++": ["c++"],
    "c#": ["c#"],
    "postgresql": ["postgresql", "postgres", "postgre"],
    "mysql": ["mysql"],
    "aws": ["aws", "amazon web services"],
    "gcp": ["gcp", "google cloud"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration", "continuous deployment"],
    "ml": ["machine learning", "ml"],
    "api": ["api", "apis", "rest", "restful"],
}


def normalize_text(t: str) -> str:
    """
    Make PDF-extracted text more consistent:
    - normalize newlines
    - remove non-breaking spaces
    - undo some hyphenated line breaks
    - collapse repeated spaces
    """
    if not t:
        return ""

    t = t.replace("\r\n", "\n").replace("\r", "\n")
    t = t.replace("\u00a0", " ")  # non-breaking space

    # Fix hyphenated line breaks: "engi-\nneering" -> "engineering"
    t = re.sub(r"(\w)-\n(\w)", r"\1\2", t)

    # Collapse spaces/tabs
    t = re.sub(r"[ \t]+", " ", t)

    # Collapse excessive blank lines
    t = re.sub(r"\n{3,}", "\n\n", t)

    return t.strip()


def extract_bullets(text: str) -> List[str]:
    """
    Extract bullets robustly from resumes:
    - Recognizes -, •, *, –, —, numbered bullets (1., 2))
    - If no bullets found, falls back to meaningful lines (not every line)
    """
    lines = [ln.strip() for ln in text.split("\n")]
    bullets: List[str] = []

    bullet_pat = re.compile(r"^(\*|•|–|—|-|\u2022)\s+")
    numbered_pat = re.compile(r"^\d+[\.\)]\s+")

    for ln in lines:
        if not ln:
            continue
        if bullet_pat.match(ln):
            bullets.append(bullet_pat.sub("", ln).strip())
        elif numbered_pat.match(ln):
            bullets.append(numbered_pat.sub("", ln).strip())

    # Fallback: take non-trivial lines (avoid headers-only / 1-word lines)
    if len(bullets) == 0:
        fallback = []
        for ln in lines:
            if not ln:
                continue
            # Skip tiny lines that are usually headers or fragments
            if len(ln.split()) < 3:
                continue
            fallback.append(ln)
        bullets = fallback

    # Trim to avoid over-weighting huge resumes
    return bullets[:80]


def detect_sections(text: str) -> List[str]:
    """
    Detect common section headers, even if formatting is messy.
    """
    t = text.lower()
    found = []

    for h in SECTION_HEADERS:
        # Match header at start of line OR followed by colon, e.g. "Skills:" or "Skills"
        if re.search(rf"(^|\n)\s*{re.escape(h)}\s*(:)?\s*($|\n)", t):
            found.append(h)

    # A few extra heuristic matches
    if re.search(r"(^|\n)\s*work\s+history\s*(:)?\s*($|\n)", t):
        found.append("work experience")

    return sorted(set(found))


def _token_present(text_lower: str, token: str) -> bool:
    """
    Check token presence with word boundary-ish behavior.
    Works better than plain substring for short tokens like 'c' or 'r'.
    """
    tok = token.lower().strip()
    if len(tok) <= 2:
        # for short tokens, require boundaries
        return re.search(rf"(^|[^a-z0-9]){re.escape(tok)}([^a-z0-9]|$)", text_lower) is not None
    return tok in text_lower


def keyword_coverage(text: str, must_have: List[str], nice: List[str]) -> Tuple[int, List[str], List[str]]:
    """
    Coverage scoring:
    - must-have contributes 0–30
    - nice-to-have contributes 0–10
    With alias matching for common tech terms.
    """
    t = text.lower()

    matched: List[str] = []
    missing: List[str] = []

    def matches_keyword(kw: str) -> bool:
        k = kw.lower().strip()
        # Alias expansion if available
        if k in ALIASES:
            return any(_token_present(t, a) for a in ALIASES[k])
        # Also try reverse: if kw isn't a key, check if it's included in any alias set
        for canon, alts in ALIASES.items():
            if k == canon:
                return any(_token_present(t, a) for a in alts)
            if k in alts:
                return any(_token_present(t, a) for a in alts)
        return _token_present(t, k)

    for kw in must_have:
        if matches_keyword(kw):
            matched.append(kw)
        else:
            missing.append(kw)

    nice_matched = [kw for kw in nice if matches_keyword(kw)]

    # scoring: must-have coverage (0–30) + nice coverage (0–10)
    if len(must_have) == 0:
        must_score = 30
    else:
        must_score = round(30 * (len(matched) / len(must_have)))

    nice_score = 0
    if len(nice) > 0:
        nice_score = min(10, round(10 * (len(nice_matched) / len(nice))))

    combined = sorted(set([m.lower() for m in matched + nice_matched]))
    # Return matched skills in clean lowercase (for consistent highlighting)
    return must_score + nice_score, combined, missing


def tfidf_similarity(resume_text: str, profile_text: str) -> int:
    """
    TF-IDF similarity between resume and profile description.
    More robust scaling so good resumes don't get crushed by PDF noise.
    """
    resume_text = normalize_text(resume_text)
    profile_text = normalize_text(profile_text)

    if not resume_text or not profile_text:
        return 0

    docs = [resume_text, profile_text]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=1,
        max_features=20000
    )

    X = vectorizer.fit_transform(docs)
    sim = float(cosine_similarity(X[0], X[1])[0][0])  # 0..1

    # Rescale:
    # - sim values on resumes can be small even when relevant
    # - boost slightly and clamp
    boosted = min(1.0, sim * 2.2)

    # Map to 0..40
    return max(0, min(40, int(round(boosted * 40))))


def ats_checks(text: str, bullets: List[str], required_sections: List[str]) -> Tuple[int, List[Dict[str, str]]]:
    issues: List[Dict[str, str]] = []
    t = text.strip()

    # columns/ATS warning heuristics
    if "\t" in t:
        issues.append({"severity": "medium", "message": "Resume contains tab characters; ATS parsers can misread columns."})

    # length heuristics
    word_count = len(re.findall(r"\w+", t))
    if word_count < 180:
        issues.append({"severity": "medium", "message": "Resume seems short; add more detail and impact in Experience/Projects."})
    if word_count > 950:
        issues.append({"severity": "medium", "message": "Resume seems long; consider trimming to strongest, most relevant content."})

    # bullets impact check (numbers)
    numeric_bullets = sum(1 for b in bullets if re.search(r"\d", b))
    if len(bullets) > 0 and numeric_bullets / len(bullets) < 0.25:
        issues.append({"severity": "medium", "message": "Few bullets include metrics. Add numbers (%, $, time, scale) where possible."})

    # section presence check (looser than before)
    lower_text = text.lower()
    missing_sections = []
    for sec in required_sections:
        if sec.lower() not in lower_text:
            missing_sections.append(sec)

    if missing_sections:
        issues.append({"severity": "high", "message": f"Missing recommended sections: {', '.join(missing_sections)}."})

    # score 0–20 (fewer issues = higher)
    penalty = 0
    for it in issues:
        if it["severity"] == "high":
            penalty += 8
        elif it["severity"] == "medium":
            penalty += 5
        else:
            penalty += 2

    score = max(0, 20 - penalty)
    return score, issues


def highlights_from_bullets(bullets: List[str], matched_skills: List[str]) -> List[str]:
    highlights = []
    ms = [m.lower() for m in matched_skills]

    for b in bullets:
        bl = b.lower()
        if any(k in bl for k in ms):
            highlights.append(b)
        if len(highlights) >= 8:
            break
    return highlights


def suggestions(missing_skills: List[str], ats_issues: List[Dict[str, str]], field_label: str) -> List[str]:
    tips: List[str] = []

    if missing_skills:
        top = missing_skills[:8]
        tips.append(f"Add or emphasize these {field_label}-relevant skills/tools: {', '.join(top)}.")

    for issue in ats_issues:
        msg = issue["message"]
        if "metrics" in msg.lower():
            tips.append("Rewrite 2–3 bullets to include measurable impact (e.g., reduced runtime by X%, served Y users, improved accuracy by Z%).")
        if "missing recommended sections" in msg.lower():
            tips.append("Add a clear 'Projects' section (2–3 projects) and a structured 'Skills' section grouped by category.")
        if "tab" in msg.lower():
            tips.append("Avoid multi-column layouts; use simple headings and consistent spacing for ATS compatibility.")

    if not tips:
        tips.append("Strong baseline. Next step: tailor keywords and projects to the exact job posting for higher match.")

    return tips[:6]
