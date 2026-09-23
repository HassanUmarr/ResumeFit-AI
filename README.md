# ResumeFit AI — ATS Resume Evaluator (Role-Based)

ResumeFit AI is a local full-stack web app that scores student resumes for different tech roles using:
- **Keyword coverage** (must-have + nice-to-have)
- **Role Fit (Similarity)** via TF-IDF + cosine similarity
- **ATS checks** (basic formatting + section heuristics)

Upload a **PDF resume**, pick a target role, and get a score + actionable suggestions.

---

## Demo Features
- PDF drag & drop upload
- Role selection (multiple tech roles)
- Score breakdown: Keywords / Role Fit / ATS
- Suggestions + ATS issue detection
- Local dev setup (FastAPI + Next.js)

---

## Tech Stack
**Backend**
- Python, FastAPI, Uvicorn
- scikit-learn (TF-IDF)
- pypdf (PDF → text)
- python-multipart (file uploads)

**Frontend**
- Next.js (App Router) + TypeScript
- Tailwind CSS (plus inline styles for consistent readability)

---

## Repo Structure
ResumeFit-AI/
backend/
app/
main.py
models.py
profiles.py
scoring.py
requirements.txt
.venv/ (ignored)
frontend/
app/
layout.tsx
page.tsx
globals.css
public/
package.json
package-lock.json
README.md

---

## Setup (Local Development)

### 1) Backend (FastAPI)
From the repo root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
pip install python-multipart

python -m uvicorn app.main:app --reload --port 8000

2) Frontend (Next.js)
cd frontend
npm install
npm run dev


Enjoy :)

