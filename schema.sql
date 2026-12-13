CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS analysis_history (
 id SERIAL PRIMARY KEY, filename VARCHAR(255) NOT NULL,
 job_title VARCHAR(255) NOT NULL DEFAULT 'Not specified',
 match_score DOUBLE PRECISION NOT NULL, skills_score DOUBLE PRECISION NOT NULL,
 responsibility_score DOUBLE PRECISION NOT NULL, structure_score DOUBLE PRECISION NOT NULL,
 matched_skills TEXT[] NOT NULL DEFAULT '{}', missing_skills TEXT[] NOT NULL DEFAULT '{}',
 resume_text TEXT NOT NULL, job_description TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS knowledge_chunks (
 id SERIAL PRIMARY KEY, source VARCHAR(255) NOT NULL, content TEXT NOT NULL,
 embedding VECTOR(768) NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_analysis_created_at ON analysis_history(created_at DESC);
