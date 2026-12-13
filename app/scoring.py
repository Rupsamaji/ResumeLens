import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = ["python","java","c","c++","sql","postgresql","mysql","mongodb","html","css",
"javascript","fastapi","flask","django","react","node.js","spring boot","git","github",
"linux","aws","azure","google cloud","docker","kubernetes","machine learning","deep learning",
"generative ai","rag","llm","pandas","numpy","scikit-learn","data structures","algorithms",
"rest api","api","excel","power bi","communication","problem solving","cloud computing",
"data analysis","operating systems","computer networks","dbms"]

def normalize(s):
    return re.sub(r"\s+", " ", s.lower()).strip()

def find_skills(text):
    low = normalize(text)
    return sorted({s for s in SKILLS if re.search(r"(?<![a-z0-9])"+re.escape(s)+r"(?![a-z0-9])", low)})

def bullets(text):
    lines = [x.strip(" •-*–\t") for x in text.splitlines()]
    result = [x for x in lines if len(x.split()) >= 5]
    if len(result) < 2:
        result = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if len(x.split()) >= 5]
    return result[:80]

def structure_score(text):
    checks = [r"\beducation\b", r"\bskills\b", r"\bprojects?\b",
              r"\bexperience\b|\binternship\b", r"@|linkedin|github|phone"]
    return round(sum(bool(re.search(p, text, re.I)) for p in checks)/len(checks)*100, 1)

def responsibility_similarity(resume, jd):
    b = bullets(resume)
    responsibilities = [x.strip(" •-*–") for x in jd.splitlines() if len(x.split()) >= 5]
    if not responsibilities: responsibilities = [jd]
    if not b: return 0.0
    try:
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1,2)).fit_transform(b+responsibilities)
        sims = cosine_similarity(matrix[:len(b)], matrix[len(b):])
        return round(((float(sims.max(axis=1).mean())+float(sims.max(axis=0).mean()))/2)*100, 1)
    except ValueError:
        return 0.0

def suggestions(text):
    result = []
    action_verbs = {"built","developed","created","implemented","designed","analysed","analyzed","improved","automated"}
    for bullet in bullets(text):
        if len(bullet.split()) < 9 or not action_verbs.intersection(set(bullet.lower().split())):
            result.append({"original": bullet[:240],
              "suggestion": "Rewrite with an action verb, the technology used, what you delivered, and a measurable result only if you can verify it."})
        if len(result) == 4: break
    return result

def analyze_resume(resume, jd):
    rs, js = set(find_skills(resume)), set(find_skills(jd))
    if not js:
        raise ValueError("No recognizable skills found in the job description. Include explicit skills.")
    matched, missing = sorted(rs & js), sorted(js-rs)
    skill_score = round(len(matched)/len(js)*100, 1)
    responsibility = responsibility_similarity(resume, jd)
    structure = structure_score(resume)
    total = round(skill_score*.5 + responsibility*.3 + structure*.2, 1)
    return {"match_score":total, "skills_score":skill_score,
      "responsibility_score":responsibility, "structure_score":structure,
      "matched_skills":matched, "missing_skills":missing, "suggestions":suggestions(resume)}
