# ResumeLens

ResumeLens is a beginner-friendly resume analyser with a retrieval-augmented generation (RAG) chatbot.

## Features
- PDF upload, maximum 2 MB (text-based PDFs; scanned PDFs need OCR, not included yet).
- Python score: 50% required skills, 30% resume/job responsibility similarity, 20% resume structure.
- Matched/missing skills and conservative bullet improvement suggestions.
- Gemini chatbot with retrieved knowledge notes and source filenames.
- Neon PostgreSQL score history and SQL missing-skill analytics.
- Responsive HTML/CSS/vanilla JavaScript frontend served by FastAPI.

## Stack
Python, FastAPI, pypdf, SQLAlchemy, PostgreSQL, pgvector, Google Gemini API, HTML, CSS, JavaScript.

## Setup
1. Install Python 3.10+ and create a free Neon PostgreSQL project.
2. In Neon SQL Editor run `schema.sql`.
3. Create a Gemini API key at https://aistudio.google.com/apikey.
4. Copy `.env.example` to `.env`, then set DATABASE_URL and GEMINI_API_KEY. Never commit .env.
5. Windows PowerShell:
   ```powershell
   py -m venv .venv
   .venv\\Scripts\\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   uvicorn app.main:app --reload
   ```
6. Open http://127.0.0.1:8000 and API docs at http://127.0.0.1:8000/docs.
7. Load the RAG notes after configuring keys:
   ```powershell
   python scripts/load_knowledge.py
   ```
8. Run tests with `pytest -q`. Scoring tests need no database or Gemini key.

## Deploy on Render
Push to GitHub, create a Render Web Service from this repository, choose Free, use build command `pip install -r requirements.txt` and start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Set DATABASE_URL, GEMINI_API_KEY, GEMINI_CHAT_MODEL and GEMINI_EMBEDDING_MODEL in Render Environment. Run the knowledge loader locally against the same Neon database. Verify /health.

Render free services may sleep when idle and cold-start. Use Neon for persistence; do not rely on local disk.

## API
- GET /health
- POST /api/analyze (multipart: resume, job_description, optional job_title)
- POST /api/chat (JSON: analysis_id, question)
- GET /api/history
- GET /api/analytics/missing-skills

## Score methodology
Skills are matched against a transparent built-in vocabulary. Responsibility similarity uses TF-IDF and cosine similarity. Structure checks contact, education, skills, projects and experience headings. This is a transparent heuristic, not a real employer ATS score.

## RAG flow
Markdown knowledge notes are embedded with Gemini and stored in pgvector. At chat time, the question is embedded, nearest chunks are retrieved by cosine distance, and Gemini receives those notes plus the saved resume and job description. The prompt instructs Gemini not to invent candidate qualifications and to cite knowledge-note filenames. Prompting reduces but cannot guarantee zero hallucinations; verify advice.

## Privacy and limitations
Resume text and job descriptions are stored in Neon to support history and follow-up chat. Upload only documents you have permission to process. API keys remain in environment variables. The skill vocabulary is intentionally basic and should be expanded for different job families. Free-tier quotas/model availability can change.
