from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.config import settings
from app.database import configure_database, get_db, Base
from app.models import AnalysisHistory
from app.resume_parser import extract_pdf_text
from app.scoring import analyze_resume
from app.rag import answer_question
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="ResumeLens API", version="1.0.0")
app.mount("/static", StaticFiles(directory=ROOT/"frontend"), name="static")

class ChatRequest(BaseModel):
    analysis_id: int
    question: str = Field(min_length=2, max_length=1000)

@app.on_event("startup")
def startup():
    engine = configure_database()
    with engine.begin() as conn: conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT/"frontend"/"index.html").read_text(encoding="utf-8")

@app.get("/health")
def health():
    return {"status":"ok","service":"ResumeLens"}

@app.post("/api/analyze")
async def analyze(resume: UploadFile=File(...), job_description: str=Form(...),
                  job_title: str=Form("Not specified"), db: Session=Depends(get_db)):
    if not resume.filename or not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file.")
    if not job_description.strip() or len(job_description)>15000:
        raise HTTPException(400, "Job description is required and must be under 15,000 characters.")
    content = await resume.read(settings.MAX_UPLOAD_BYTES+1)
    if len(content)>settings.MAX_UPLOAD_BYTES: raise HTTPException(413, "PDF is larger than 2 MB.")
    if not content.startswith(b"%PDF"): raise HTTPException(400, "Uploaded file is not a valid PDF.")
    try:
        resume_text = extract_pdf_text(content)
        result = analyze_resume(resume_text, job_description)
        record = AnalysisHistory(filename=resume.filename[:255], job_title=job_title[:255] or "Not specified",
          match_score=result["match_score"], skills_score=result["skills_score"],
          responsibility_score=result["responsibility_score"], structure_score=result["structure_score"],
          matched_skills=result["matched_skills"], missing_skills=result["missing_skills"],
          resume_text=resume_text, job_description=job_description)
        db.add(record); db.commit(); db.refresh(record)
        result.update({"analysis_id":record.id, "filename":record.filename})
        return result
    except ValueError as exc: raise HTTPException(422, str(exc))
    except SQLAlchemyError:
        db.rollback(); raise HTTPException(503, "Database unavailable. Check Neon connection.")
    except Exception as exc:
        db.rollback(); raise HTTPException(500, f"Analysis failed: {str(exc)[:160]}")

@app.post("/api/chat")
def chat(payload: ChatRequest, db: Session=Depends(get_db)):
    analysis = db.get(AnalysisHistory, payload.analysis_id)
    if not analysis: raise HTTPException(404, "Analysis not found. Analyse a resume first.")
    try:
        answer, sources = answer_question(db, analysis, payload.question)
        return {"answer":answer, "sources":sources}
    except Exception as exc:
        msg = str(exc).lower()
        if "429" in msg or "quota" in msg or "resource_exhausted" in msg:
            raise HTTPException(429, "Gemini quota/rate limit reached. Wait and retry.")
        raise HTTPException(503, f"Chat service unavailable: {str(exc)[:160]}")

@app.get("/api/history")
def history(db: Session=Depends(get_db)):
    rows = db.query(AnalysisHistory).order_by(AnalysisHistory.created_at.desc()).limit(20).all()
    return [{"id":r.id,"filename":r.filename,"job_title":r.job_title,"match_score":r.match_score,
      "missing_skills":r.missing_skills,"created_at":r.created_at.isoformat() if r.created_at else ""} for r in rows]

@app.get("/api/analytics/missing-skills")
def missing_skills(db: Session=Depends(get_db)):
    rows = db.execute(text("""SELECT skill, COUNT(*) AS frequency
      FROM analysis_history, unnest(missing_skills) AS skill
      GROUP BY skill ORDER BY frequency DESC, skill ASC LIMIT 10""")).all()
    return [{"skill":r.skill,"count":r.frequency} for r in rows]
