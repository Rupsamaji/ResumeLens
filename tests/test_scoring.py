from app.scoring import analyze_resume, find_skills, structure_score

RESUME = """Rupsa Maji
rupsa@example.com
EDUCATION
B.Tech Computer Science
SKILLS
Python, SQL, Java, HTML, CSS
PROJECTS
Developed a web application using Python and SQL to analyse structured data.
EXPERIENCE
Software development intern"""
JOB = """Required skills: Python, SQL, Java, FastAPI, PostgreSQL.
Responsibilities:
Develop REST API services using Python and FastAPI.
Write SQL queries and work with PostgreSQL databases."""

def test_skill_detection():
    assert "python" in find_skills("I have used Python and SQL.")

def test_structure_range():
    assert 0 <= structure_score(RESUME) <= 100

def test_weighted_score_and_missing_skills():
    result = analyze_resume(RESUME, JOB)
    assert 0 <= result["match_score"] <= 100
    assert "python" in result["matched_skills"]
    assert "fastapi" in result["missing_skills"]
