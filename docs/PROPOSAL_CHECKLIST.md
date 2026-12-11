# Proposal checklist

Where each thing promised in the proposal lives in the code.

## Objectives (Section 4)

| Proposal | Where |
|---|---|
| Secure sign up and login | `backend/app/routes/auth.py`, `backend/app/security.py` |
| Upload a PDF resume | `backend/app/routes/resumes.py`, My resume screen |
| Extract personal details, education, experience, projects, certifications, skills | `workflow/nodes/resume_parser.py`, `schemas.py` |
| AI resume summary | `ParsedResume.summary`, My resume screen |
| Correct wrongly extracted fields | `frontend/src/components/ProfileEditor.jsx` |
| Multiple resume versions (optional) | My resume screen |
| Paste a job description | Match a job screen |
| Search by keyword, location and job type with Adzuna (optional) | `services/adzuna.py`, `JobSearch.jsx` |
| Extract required and preferred skills, level, education, responsibilities | `workflow/nodes/jd_analyzer.py`, Job details tab |
| Normalize skills | `services/skills.py`, `data/skill_dictionary.json` |
| Exact plus semantic matching | `services/scoring.py`, `services/embeddings.py` |
| Matched, Partially Matched, Missing | `MarkSheet.jsx`, Score tab |
| Ranked missing and weak skills | `workflow/nodes/skill_gap.py`, Skill gaps tab |
| What to learn first and what to highlight | `workflow/nodes/resume_improvement.py`, Skill gaps tab |
| Bullet rewrites using only resume facts | `services/fact_check.py`, Resume fixes tab |
| Cover letter from resume, job and match | `workflow/nodes/cover_letter.py`, Cover letter tab |
| Tone, length, edit, regenerate, copy | `CoverLetter.jsx` |
| Export to PDF or DOCX (optional) | `services/letter_export.py` |
| Save jobs with company, title, link, deadline, notes | `routes/applications.py`, Tracker |
| Dates and five statuses | Tracker |
| Dashboard: total, status breakdown, average score | `DashboardPage.jsx` |
| Worked example scores 60% | `tests/test_scoring.py` |

## System (Section 5)

| Proposal | Where |
|---|---|
| Seven-node LangGraph with shared state | `workflow/graph.py`, `workflow/state.py` |
| Conditional edge for the cover letter | `workflow/graph.py` |
| Pydantic validation with one retry and the error in the prompt | `services/llm.py` |
| Weights 2 and 1, credits 1, 0.5 and 0 | `services/scoring.py` |
| Overall similarity shown but not scored | Score tab |
| MongoDB collections and indexes | `database.py` |
| Original PDF not stored | `routes/resumes.py` |
| Embedding cache | `services/embeddings.py` |
| All six evaluation measures | `evaluation/` |

## Risks and security (Sections 6 and 7)

| Proposal | Where |
|---|---|
| Invented facts caught | `services/fact_check.py` |
| Model name in configuration | `GROQ_MODEL` in `backend/.env` |
| Scanned PDFs detected | `services/pdf_text.py` |
| JWT, bcrypt, per-user access | `security.py`, `database.find_owned` |
| Rate limit on AI endpoints | `security.ai_rate_limit` |
| Consent and anonymisation | `evaluation/CONSENT_FORM.md`, `evaluation/README.md` |
| Postman and pytest | `postman/`, `backend/tests/` |
| Vercel and Render | `frontend/vercel.json`, `render.yaml` |

## Left out on purpose

The proposal lists these as out of scope or future work: OCR, automatic submission, WhatsApp and Gmail, admin panel, browser extension, mock interviews, email reminders, Urdu.

## Added beyond the proposal

Only what was needed: `fpdf2` and `python-docx` for the export, `setup_project.py`, VS Code tasks, and the How it was made tab that shows node timings and tokens.

## Still for the team to do

1. Collect real resumes, reviewer scores and ratings (`evaluation/README.md`).
2. Run `tune_thresholds.py --save`.
3. Create the GitHub repository and Projects board.
