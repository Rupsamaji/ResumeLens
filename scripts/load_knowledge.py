from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from app.database import configure_database, Base
from app.models import KnowledgeChunk
from app.gemini_service import embed

ROOT = Path(__file__).resolve().parents[1]
def main():
    engine = configure_database()
    with engine.begin() as conn: conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine); db = Session()
    try:
        count = 0
        for path in (ROOT/"knowledge_base").glob("*.md"):
            content = path.read_text(encoding="utf-8").strip()
            if not content: continue
            row = db.query(KnowledgeChunk).filter_by(source=path.name).first()
            vector = embed(content)
            if row: row.content, row.embedding = content, vector
            else: db.add(KnowledgeChunk(source=path.name, content=content, embedding=vector))
            count += 1
        db.commit()
        print(f"Loaded or updated {count} knowledge note(s).")
    finally: db.close()
if __name__ == "__main__": main()
