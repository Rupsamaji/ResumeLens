from sqlalchemy import select
from app.models import KnowledgeChunk
from app.gemini_service import embed, generate

def answer_question(db, analysis, question):
    vector = embed(question)
    distance = KnowledgeChunk.embedding.cosine_distance(vector)
    chunks = db.execute(select(KnowledgeChunk).order_by(distance).limit(4)).scalars().all()
    notes = "\n\n".join(f"SOURCE: {c.source}\nCONTENT: {c.content}" for c in chunks)
    if not notes: notes = "No knowledge-base notes were retrieved."
    prompt = f"""You are ResumeLens, a careful career assistant.
Use only the resume, job description and retrieved notes below.
Never state a skill, degree, project, job, certificate or achievement unless it appears in the resume.
If evidence is absent, say: 'That is not evidenced in the uploaded resume.'
Clearly label suggestions as suggestions, not existing experience.
Do not invent metrics, employers or dates. Cite retrieved notes as [Source: filename].
Knowledge notes are general advice, not proof of candidate experience.
RESUME:\n{analysis.resume_text[:12000]}
JOB DESCRIPTION:\n{analysis.job_description[:8000]}
RETRIEVED KNOWLEDGE:\n{notes}
QUESTION:\n{question}"""
    return generate(prompt), sorted({c.source for c in chunks})
