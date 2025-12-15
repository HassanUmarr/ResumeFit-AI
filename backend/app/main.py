from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
import io
import re
from app.models import AnalyzeRequest, AnalyzeResponse, ATSIssue
from app.profiles import load_profiles, list_fields
from app.scoring import (
    normalize_text, extract_bullets, detect_sections,
    keyword_coverage, tfidf_similarity, ats_checks,
    highlights_from_bullets, suggestions
)

app = FastAPI(title="ResumeFit AI API", version="1.0.0")

# Allow frontend local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROFILES = load_profiles()


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    parts = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")

    text = "\n".join(parts)

    # Cleanup common PDF issues
    text = text.replace("\u00a0", " ")              # non-breaking spaces
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)    # fix hyphen line breaks
    text = re.sub(r"[ \t]+", " ", text)             # collapse spaces
    text = re.sub(r"\n{3,}", "\n\n", text)          # collapse blank lines
    return text.strip()


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/fields")
def fields():
    return {"fields": list_fields(PROFILES)}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    if req.field not in PROFILES:
        return AnalyzeResponse(
            field=req.field,
            overallScore=0,
            subscores={"keywords": 0, "similarity": 0, "ats": 0},
            matchedSkills=[],
            missingSkills=[],
            atsIssues=[ATSIssue(severity="high", message="Unknown field key.")],
            highlights=[],
            suggestions=["Select a valid field."],
            debug=None
        )

    profile = PROFILES[req.field]
    field_label = profile.get("label", req.field)

    text = normalize_text(req.resumeText)
    bullets = extract_bullets(text)

    kw_score, matched, missing = keyword_coverage(
        text,
        profile.get("must_have", []),
        profile.get("nice_to_have", [])
    )

    # TF-IDF similarity against a profile description blob
    profile_blob = " ".join([
        field_label,
        " ".join(profile.get("must_have", [])),
        " ".join(profile.get("nice_to_have", [])),
        " ".join(profile.get("signals", [])),
    ])
    sim_score = tfidf_similarity(text, profile_blob)

    ats_score, issues = ats_checks(text, bullets, profile.get("sections", []))

    total = kw_score + sim_score + ats_score
    total = max(0, min(100, total))

    hl = highlights_from_bullets(bullets, matched)
    sug = suggestions(missing, issues, field_label)

    return AnalyzeResponse(
        field=field_label,
        overallScore=total,
        subscores={"keywords": kw_score, "similarity": sim_score, "ats": ats_score},
        matchedSkills=matched,
        missingSkills=missing,
        atsIssues=[ATSIssue(**i) for i in issues],
        highlights=hl,
        suggestions=sug,
        debug={
            "field_key": req.field,
            "bullets_used": len(bullets),
            "sections_detected": detect_sections(text),
        }
    )


@app.post("/analyze_pdf", response_model=AnalyzeResponse)
async def analyze_pdf(field: str = Form(...), file: UploadFile = File(...)):
    # Validate field key
    if field not in PROFILES:
        return AnalyzeResponse(
            field=field,
            overallScore=0,
            subscores={"keywords": 0, "similarity": 0, "ats": 0},
            matchedSkills=[],
            missingSkills=[],
            atsIssues=[ATSIssue(severity="high", message="Unknown field key.")],
            highlights=[],
            suggestions=["Select a valid field."],
            debug=None
        )

    # Validate file
    filename = (file.filename or "").lower()
    if not filename.endswith(".pdf"):
        return AnalyzeResponse(
            field=field,
            overallScore=0,
            subscores={"keywords": 0, "similarity": 0, "ats": 0},
            matchedSkills=[],
            missingSkills=[],
            atsIssues=[ATSIssue(severity="high", message="Please upload a PDF file.")],
            highlights=[],
            suggestions=["Upload a .pdf resume and try again."],
            debug=None
        )

    pdf_bytes = await file.read()
    text = extract_text_from_pdf(pdf_bytes)

    if not text:
        return AnalyzeResponse(
            field=PROFILES[field].get("label", field),
            overallScore=0,
            subscores={"keywords": 0, "similarity": 0, "ats": 0},
            matchedSkills=[],
            missingSkills=[],
            atsIssues=[ATSIssue(severity="high", message="Could not extract text from the PDF.")],
            highlights=[],
            suggestions=["Try a different PDF (not scanned), or paste resume text instead."],
            debug=None
        )

    # Reuse existing analyze logic
    return analyze(AnalyzeRequest(resumeText=text, field=field))
