import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = [
    "python", "java", "c", "c++", "sql", "postgresql", "mysql",
    "mongodb", "html", "css", "javascript", "fastapi", "flask",
    "django", "react", "node.js", "spring boot", "git", "github",
    "linux", "aws", "azure", "google cloud", "docker", "kubernetes",
    "machine learning", "deep learning", "generative ai", "rag",
    "llm", "pandas", "numpy", "scikit-learn", "data structures",
    "algorithms", "rest api", "api", "excel", "power bi",
    "communication", "problem solving", "cloud computing",
    "data analysis", "operating systems", "computer networks", "dbms"
]

HEADINGS = {
    "education", "skills", "technical skills", "projects",
    "experience", "work experience", "internship",
    "certifications", "achievements", "objective",
    "summary", "professional summary", "contact",
    "personal details", "languages", "interests"
}

ACTION_VERBS = {
    "built", "developed", "created", "implemented", "designed",
    "analysed", "analyzed", "improved", "automated", "deployed",
    "managed", "programmed", "tested", "integrated", "worked",
    "engineered", "configured", "trained", "prepared"
}


def normalize(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def find_skills(text):
    low = normalize(text)

    return sorted({
        skill for skill in SKILLS
        if re.search(
            r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])",
            low
        )
    })


def is_heading(line):
    cleaned = re.sub(r"[^a-z ]", "", line.lower()).strip()
    return cleaned in HEADINGS


def is_contact_line(line):
    low = line.lower()

    patterns = [
        r"\bphone\b", r"\bemail\b", r"@",
        r"linkedin\.com", r"github\.com",
        r"\+91", r"\b\d{10}\b"
    ]

    return any(re.search(pattern, low) for pattern in patterns)


def extract_resume_bullets(text):
    candidates = []

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if not line or is_heading(line) or is_contact_line(line):
            continue

        line = re.sub(r"^[•*\-–\d.)\s]+", "", line).strip()

        words = line.split()

        if len(words) < 6 or len(words) > 60:
            continue

        if re.match(
            r"^(b\.?tech|bachelor|class|cgpa|percentage|expected graduation)",
            line.lower()
        ):
            continue

        if ACTION_VERBS.intersection(
            set(re.findall(r"[a-z]+", line.lower()))
        ):
            candidates.append(line)

    return candidates[:50]


def extract_responsibilities(job_description):
    lines = []

    for raw_line in job_description.splitlines():
        line = raw_line.strip()
        line = re.sub(r"^[•*\-–\d.)\s]+", "", line)

        if len(line.split()) >= 5:
            lines.append(line)

    if not lines and len(job_description.split()) >= 5:
        lines = [job_description.strip()]

    return lines


def structure_score(text):
    checks = [
        r"\beducation\b",
        r"\bskills\b",
        r"\bprojects?\b",
        r"\bexperience\b|\binternship\b",
        r"@|linkedin|github|phone"
    ]

    score = sum(
        bool(re.search(pattern, text, re.I))
        for pattern in checks
    )

    return round(score / len(checks) * 100, 1)


def responsibility_similarity(resume, job_description):
    resume_bullets = extract_resume_bullets(resume)
    responsibilities = extract_responsibilities(job_description)

    if not resume_bullets or not responsibilities:
        return 0.0

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True
        )

        matrix = vectorizer.fit_transform(
            resume_bullets + responsibilities
        )

        similarities = cosine_similarity(
            matrix[:len(resume_bullets)],
            matrix[len(resume_bullets):]
        )

        resume_match = similarities.max(axis=1).mean()
        job_match = similarities.max(axis=0).mean()

        score = (resume_match + job_match) / 2 * 100

        return round(float(score), 1)

    except ValueError:
        return 0.0


def suggestions(text):
    resume_bullets = extract_resume_bullets(text)
    result = []

    for bullet in resume_bullets:
        words = bullet.split()

        if len(words) < 10:
            result.append({
                "original": bullet[:240],
                "suggestion": (
                    "Explain the action you performed, the technology "
                    "you used, and the outcome. Include metrics only "
                    "when they are genuine and verifiable."
                )
            })

        if len(result) == 4:
            break

    if not result and not resume_bullets:
        result.append({
            "original": "No clear action-based project or experience bullets detected.",
            "suggestion": (
                "Add project or experience bullets describing what "
                "you personally built, the tools you used, and the "
                "results you can verify."
            )
        })

    return result


def analyze_resume(resume, jd):
    resume_skills = set(find_skills(resume))
    job_skills = set(find_skills(jd))

    if not job_skills:
        raise ValueError(
            "No recognizable skills found in the job description."
        )

    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)

    skills_score = round(
        len(matched) / len(job_skills) * 100, 1
    )

    responsibility_score = responsibility_similarity(
        resume, jd
    )

    structure = structure_score(resume)

    total = round(
        skills_score * 0.50
        + responsibility_score * 0.30
        + structure * 0.20,
        1
    )

    return {
        "match_score": total,
        "skills_score": skills_score,
        "responsibility_score": responsibility_score,
        "structure_score": structure,
        "matched_skills": matched,
        "missing_skills": missing,
        "suggestions": suggestions(resume)
    }