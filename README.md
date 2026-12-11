# RESUMATE

AI-powered job search and application assistant. Upload a resume, paste a job post, and get an explainable score, skill gaps, honest resume rewrites, a cover letter and an application tracker.

AI semester project, FCIT, University of the Punjab. Supervised by Irfana Bibi.

| Member | Roll number | Module |
|---|---|---|
| Hafsa Ahmad | BSEF23A007 | AI workflow |
| Minahil Fatima | BSEF23A028 | Backend |
| Maryam Faryad | BSEF23A030 | Resume parsing and extraction |
| Fatima Riaz | BSEF23A033 | Frontend and dashboard |
| Areeba Saghir | BSEF23A017 | Matching and skill gaps |
| Noor Fatima | BSEF23A012 | Suggestions, cover letters, job search |

## Run it in VS Code

**You need:** Python 3.11 to 3.13, Node.js 22 or newer, about 3 GB of free disk space.

**1. Open the folder.** Unzip, then in VS Code choose File, Open Folder and pick `resumate`.

**2. Install everything.** Open the terminal (Ctrl + `) and run:

```
python setup_project.py
```

The first run downloads PyTorch, so it takes a few minutes. On macOS or Linux use `python3`.

**3. Add your keys.** Open `backend/.env`. `JWT_SECRET` is already filled in.

| Key | Needed? | Where to get it |
|---|---|---|
| `MONGODB_URI` | Yes | cloud.mongodb.com: create a free cluster, add a database user, allow your IP under Network Access, then Connect, Drivers. Or install MongoDB locally and keep the default. |
| `GROQ_API_KEY` | Yes | console.groq.com/keys |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | No | developer.adzuna.com. Only for job search. |

**4. Start it.** Press **Ctrl + Shift + B**. The backend and frontend open in two terminals.

Or start them by hand:

```
cd backend
.venv\Scripts\python -m uvicorn app.main:app --reload --reload-dir app --port 8000
```

```
cd frontend
npm run dev
```

**5. Open** http://localhost:5173. The API docs are at http://localhost:8000/docs.

The Sentence Transformer model (about 90 MB) downloads the first time the backend starts, so keep the internet on.

**No resume to hand?** Upload `evaluation/dataset/resumes/R01.pdf` and paste the text of `evaluation/dataset/jobs/J01.txt`.

## If something goes wrong

| You see | Do this |
|---|---|
| MongoDB could not be reached | Check `MONGODB_URI`. In Atlas, allow your IP under Network Access. |
| Groq rejected the API key | Check `GROQ_API_KEY`, then restart the backend. |
| The Groq model was not found | Put a current model from console.groq.com/docs/models in `GROQ_MODEL`. |
| The AI reply was not in the expected format | If you changed the model, set `GROQ_STRUCTURED_METHOD=json_mode`. |
| Port 5173 or 8000 is in use | Close the other program using it, then start again. |

## How it works

```mermaid
flowchart TD
  F[React + Tailwind frontend] <-->|REST, JSON| B[FastAPI backend]
  B --> W[LangGraph AI workflow]
  B <--> M[(MongoDB)]
  B --> A[Adzuna job API]
  W <--> M
  W --> G[Groq LLM]
  W --> S[Sentence Transformers]
```

### The seven LangGraph nodes

```mermaid
flowchart LR
  P[1 Resume Parser] --> J[2 Job Analyzer] --> N[3 Skill Normalizer] --> X[4 Matching] --> K[5 Skill Gap] --> I[6 Resume Improvement]
  I -.only on request.-> C[7 Cover Letter]
```

All nodes read and write one shared state (`backend/app/workflow/state.py`). The resume is parsed once and reused.

### How the score is worked out

1. Every job skill is checked for an exact match with the resume, after both are normalized. Exact match: credit 1.
2. Otherwise the closest resume skill is found with Sentence Transformer embeddings. At or above the upper threshold: credit 1. Between the two thresholds: 0.5. Below the lower one: 0.
3. Required skills weigh 2, preferred skills weigh 1.
4. Score = sum of (weight x credit) / sum of weights x 100.

The LLM never decides the score, so the same resume and the same analysed job always give the same number.

## Folders

```
backend/app/workflow/     LangGraph graph, shared state, prompts and the seven nodes
backend/app/services/     LLM, embeddings, scoring, skill dictionary, fact check, PDF, Adzuna
backend/app/routes/       REST API
backend/tests/            pytest suite
frontend/src/pages/       One file per screen
frontend/src/components/  Shared interface parts
evaluation/               Dataset, metrics and threshold tuning
postman/                  Import this collection into Postman
docs/                     Proposal checklist
```

## Tests

```
cd backend
.venv\Scripts\python -m pytest
```

Tests use a fake LLM and an in-memory database, so they need no keys.

## Evaluation

See `evaluation/README.md`. The included dataset is a made-up sample. Replace it with your real one before you report results.

## Deploy

**Backend on Render:** push to GitHub, choose New, Blueprint, and pick the repo. `render.yaml` does the rest. Fill in the keys it asks for and set `FRONTEND_ORIGINS` to your Vercel address. In Atlas, allow access from Render.

PyTorch needs more memory than Render's free 512 MB, so `render.yaml` uses the paid Standard plan. For a free demo, run the backend on a laptop.

**Frontend on Vercel:** import the repo, set the root directory to `frontend`, and add `VITE_API_URL` with your Render address, such as `https://resumate-api.onrender.com`.
