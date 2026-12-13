from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings

class Base(DeclarativeBase):
    pass

engine = None
SessionLocal = None

def configure_database():
    global engine, SessionLocal
    if not settings.DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing. Configure your .env file.")
    url = settings.DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    engine = create_engine(url, pool_pre_ping=True, pool_recycle=300)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    return engine

def get_db():
    if SessionLocal is None:
        configure_database()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
