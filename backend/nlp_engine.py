import re
import logging

logger = logging.getLogger(__name__)

import spacy
from spacy.matcher import PhraseMatcher

# Load spaCy
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    logger.error("spaCy model 'en_core_web_sm' not found. Please run: python -m spacy download en_core_web_sm")
    raise

# Initialize PhraseMatcher for skill extraction
skill_matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

# Extensive dictionary mapping of key industries, roles, and skills
SKILLS_DICTIONARY = {
    # 1. Languages
    "python": {"name": "Python", "category": "languages", "synonyms": ["python", "py", "python3"]},
    "javascript": {"name": "JavaScript", "category": "languages", "synonyms": ["javascript", "js", "es6", "ecmascript"]},
    "typescript": {"name": "TypeScript", "category": "languages", "synonyms": ["typescript", "ts"]},
    "html": {"name": "HTML", "category": "languages", "synonyms": ["html", "html5", "xhtml"]},
    "css": {"name": "CSS", "category": "languages", "synonyms": ["css", "css3"]},
    "sql": {"name": "SQL", "category": "languages", "synonyms": ["sql", "mysql", "postgresql", "sqlite", "plsql"]},
    "java": {"name": "Java", "category": "languages", "synonyms": ["java", "jdk", "jre"]},
    "cpp": {"name": "C++", "category": "languages", "synonyms": ["c++", "cpp"]},
    "csharp": {"name": "C#", "category": "languages", "synonyms": ["c#", "csharp", "net"]},
    "ruby": {"name": "Ruby", "category": "languages", "synonyms": ["ruby", "rails"]},
    "r": {"name": "R", "category": "languages", "synonyms": ["r"]},

    # 2. Frameworks
    "react": {"name": "React", "category": "frameworks", "synonyms": ["react", "reactjs", "react.js"]},
    "angular": {"name": "Angular", "category": "frameworks", "synonyms": ["angular", "angularjs", "angular.js"]},
    "vue": {"name": "Vue.js", "category": "frameworks", "synonyms": ["vue", "vuejs", "vue.js"]},
    "nextjs": {"name": "Next.js", "category": "frameworks", "synonyms": ["nextjs", "next.js"]},
    "django": {"name": "Django", "category": "frameworks", "synonyms": ["django"]},
    "flask": {"name": "Flask", "category": "frameworks", "synonyms": ["flask"]},
    "express": {"name": "Express.js", "category": "frameworks", "synonyms": ["express", "expressjs", "express.js"]},
    "nodejs": {"name": "Node.js", "category": "frameworks", "synonyms": ["node", "nodejs", "node.js"]},
    "spring": {"name": "Spring Boot", "category": "frameworks", "synonyms": ["spring", "springboot", "spring boot"]},
    "laravel": {"name": "Laravel", "category": "frameworks", "synonyms": ["laravel"]},
    "fastapi": {"name": "FastAPI", "category": "frameworks", "synonyms": ["fastapi"]},
    "wordpress": {"name": "WordPress", "category": "frameworks", "synonyms": ["wordpress", "wp"]},

    # 3. Databases
    "mongodb": {"name": "MongoDB", "category": "databases", "synonyms": ["mongodb", "mongo"]},
    "postgresql": {"name": "PostgreSQL", "category": "databases", "synonyms": ["postgres", "postgresql"]},
    "mysql": {"name": "MySQL", "category": "databases", "synonyms": ["mysql"]},
    "redis": {"name": "Redis", "category": "databases", "synonyms": ["redis"]},
    "sqlite": {"name": "SQLite", "category": "databases", "synonyms": ["sqlite"]},
    "oracle": {"name": "Oracle", "category": "databases", "synonyms": ["oracle", "pl-sql"]},

    # 4. Tools & Cloud
    "git": {"name": "Git", "category": "tools", "synonyms": ["git", "github", "gitlab", "bitbucket"]},
    "docker": {"name": "Docker", "category": "tools", "synonyms": ["docker", "containerization"]},
    "kubernetes": {"name": "Kubernetes", "category": "tools", "synonyms": ["kubernetes", "k8s"]},
    "aws": {"name": "AWS", "category": "tools", "synonyms": ["aws", "amazon web services", "s3", "ec2"]},
    "azure": {"name": "Azure", "category": "tools", "synonyms": ["azure", "microsoft azure"]},
    "gcp": {"name": "GCP", "category": "tools", "synonyms": ["gcp", "google cloud", "firebase"]},
    "powerbi": {"name": "PowerBI", "category": "tools", "synonyms": ["powerbi", "power bi", "dax"]},
    "tableau": {"name": "Tableau", "category": "tools", "synonyms": ["tableau"]},
    "excel": {"name": "Excel", "category": "tools", "synonyms": ["excel", "xlsx", "spreadsheets"]},
    "jira": {"name": "Jira", "category": "tools", "synonyms": ["jira", "confluence"]},
    "figma": {"name": "Figma", "category": "tools", "synonyms": ["figma", "ui/ux design"]},

    # 5. Soft Skills
    "communication": {"name": "Communication", "category": "soft_skills", "synonyms": ["communication", "public speaking", "presentation"]},
    "teamwork": {"name": "Teamwork", "category": "soft_skills", "synonyms": ["teamwork", "collaboration", "team player"]},
    "problem_solving": {"name": "Problem Solving", "category": "soft_skills", "synonyms": ["problem solving", "analytical", "critical thinking"]},
    "leadership": {"name": "Leadership", "category": "soft_skills", "synonyms": ["leadership", "management", "mentoring"]},
    "agile": {"name": "Agile Methodologies", "category": "soft_skills", "synonyms": ["agile", "scrum", "kanban"]}
}

# Industry standard requirements for pre-defined job roles
ROLE_REQUIREMENTS = {
    "Python Developer": {
        "required": ["python", "flask", "django", "sql", "git", "sqlite"],
        "recommended": ["fastapi", "docker", "redis", "problem_solving"]
    },
    "Data Analyst": {
        "required": ["sql", "excel", "powerbi", "python", "tableau"],
        "recommended": ["r", "problem_solving", "communication", "postgresql"]
    },
    "Frontend Developer": {
        "required": ["javascript", "react", "html", "css", "git", "figma"],
        "recommended": ["typescript", "nextjs", "vue", "communication"]
    },
    "Full Stack Developer": {
        "required": ["javascript", "react", "nodejs", "mongodb", "sql", "git"],
        "recommended": ["typescript", "docker", "aws", "agile"]
    },
    "AI/ML Intern": {
        "required": ["python", "sql", "problem_solving", "r"],
        "recommended": ["git", "docker", "excel", "communication"]
    },
    "Web Developer": {
        "required": ["html", "css", "javascript", "git", "mysql"],
        "recommended": ["react", "nodejs", "wordpress", "communication"]
    }
}

# Populate PhraseMatcher
for key, info in SKILLS_DICTIONARY.items():
    patterns = [nlp.make_doc(syn) for syn in info["synonyms"]]
    skill_matcher.add(key, patterns)


# ──────────────────────────────────────────────────────────────────────
# RESUME SECTION PARSER — Extracts structured data from raw resume text
# ──────────────────────────────────────────────────────────────────────

def parse_resume_sections(text):
    """
    Parses raw resume text and extracts structured fields:
    Name, Email, Phone, Skills, Education, Experience,
    Certifications, Projects, and Keywords.
    Uses spaCy NER when available, falls back to regex patterns.
    """
    result = {
        "name": "",
        "email": "",
        "phone": "",
        "skills": [],
        "education": "",
        "experience": "",
        "certifications": "",
        "projects": "",
        "keywords": []
    }

    if not text or not text.strip():
        return result

    lines = text.strip().split('\n')
    text_lower = text.lower()

    # ── 1. Extract Email ──
    email_pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    email_match = re.search(email_pattern, text)
    if email_match:
        result["email"] = email_match.group(0)

    # ── 2. Extract Phone ──
    phone_patterns = [
        r'(?:\+?\d{1,3}[\s\-]?)?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{4}',
        r'\+?\d{1,3}[\s\-]\d{4,5}[\s\-]\d{4,5}',
        r'\d{10,12}',
    ]
    for pp in phone_patterns:
        phone_match = re.search(pp, text)
        if phone_match:
            candidate = phone_match.group(0).strip()
            # Ensure it's long enough to be a phone number
            digits = re.sub(r'\D', '', candidate)
            if len(digits) >= 10:
                result["phone"] = candidate
                break

    # ── 3. Extract Name ──
    # Try spaCy NER first
    if nlp:
        try:
            # Process only the first 500 chars for name detection (name is usually at the top)
            doc = nlp(text[:500])
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    candidate_name = ent.text.strip()
                    # Validate: name should be 2-5 words, not an email, not a URL
                    if 1 < len(candidate_name.split()) <= 5 and '@' not in candidate_name and '.' not in candidate_name.split()[0]:
                        result["name"] = candidate_name
                        break
        except Exception as e:
            logger.warning(f"spaCy name extraction failed: {e}")

    # Fallback: first non-empty line that looks like a name (2-4 capitalized words, no special chars)
    if not result["name"]:
        for line in lines[:5]:
            cleaned = line.strip()
            if not cleaned:
                continue
            # Skip lines that are emails, phones, URLs, or section headers
            if '@' in cleaned or re.search(r'https?://', cleaned):
                continue
            if re.match(r'^(education|experience|skills|projects|summary|objective|profile|contact)', cleaned.lower()):
                continue
            # Check if it looks like a name: 2-4 words, mostly alphabetic
            words = cleaned.split()
            if 1 < len(words) <= 5:
                alpha_ratio = sum(1 for w in words if w[0].isupper() or w[0].isalpha()) / len(words)
                if alpha_ratio >= 0.8:
                    result["name"] = cleaned
                    break

    # ── 4. NER-based Experience & Education Extraction ──
    # Instead of regex headers, we use spaCy to extract entities and build profiles
    doc = nlp(text)
    
    education_orgs = []
    experience_orgs = []
    
    # Simple heuristic: "University", "College" -> Education ORG
    # Others -> Experience ORG
    for ent in doc.ents:
        if ent.label_ == "ORG":
            ent_text = ent.text.replace('\n', ' ').strip()
            if any(word in ent_text.lower() for word in ['university', 'college', 'institute', 'school']):
                if ent_text not in education_orgs:
                    education_orgs.append(ent_text)
            else:
                if ent_text not in experience_orgs:
                    experience_orgs.append(ent_text)
                    
    result["education"] = "\n".join([f"• {org}" for org in education_orgs])
    result["experience"] = "\n".join([f"• {org}" for org in experience_orgs])
    
    # Note: Keep the old section pattern extraction for raw text if needed by the frontend
    # but we populate the primary fields with our intelligent NER extraction
    
    # ── 5. Extract Keywords ──
    extracted_skills = extract_skills_nlp(text)
    result["skills"] = [s["name"] for s in extracted_skills]

    # Extract additional keywords using POS tagging (Verbs and Nouns) instead of hardcoded regex
    keywords = set(result["skills"])
    for token in doc:
        # Extract meaningful action verbs (past tense) and core technical nouns
        if token.pos_ == "VERB" and token.tag_ == "VBD" and len(token.text) > 4:
            keywords.add(token.text.capitalize())
        elif token.pos_ == "NOUN" and len(token.text) > 4:
            # Only add top nouns if they aren't common stop words
            if not token.is_stop:
                keywords.add(token.text.capitalize())
                
    # Limit keywords to top 20 to avoid bloat
    result["keywords"] = list(keywords)[:20]

    logger.info(f"Parsed resume: name={result['name']}, email={result['email']}, "
                f"skills={len(result['skills'])}, keywords={len(result['keywords'])}")

    return result


def extract_skills_nlp(text):
    """
    Extracts skills from text using spaCy PhraseMatcher.
    """
    extracted = []
    
    # Process text
    doc = nlp(text)
    
    # Run matcher
    matches = skill_matcher(doc)
    
    # Get unique matched skill keys
    matched_keys = set()
    for match_id, start, end in matches:
        key = nlp.vocab.strings[match_id]
        matched_keys.add(key)
        
    for key in matched_keys:
        if key in SKILLS_DICTIONARY:
            extracted.append(SKILLS_DICTIONARY[key])

    return extracted


def match_skills_for_role(extracted_skills, role_name):
    """
    Compares the user's skills to the requirements of the target career role.
    Calculates percentage matches, categorizes matched vs missing skills,
    and returns scores.
    """
    reqs = ROLE_REQUIREMENTS.get(role_name, {
        "required": ["python", "javascript", "git", "sql"],
        "recommended": ["problem_solving", "communication"]
    })

    extracted_names_lower = [s["name"].lower() for s in extracted_skills]
    extracted_keys = []
    for s_name in extracted_names_lower:
        for k, v in SKILLS_DICTIONARY.items():
            if v["name"].lower() == s_name:
                extracted_keys.append(k)
                break

    matched = []
    missing = []
    
    # Calculate required skill status
    for req in reqs["required"]:
        if req in extracted_keys:
            matched.append(SKILLS_DICTIONARY[req]["name"])
        else:
            missing.append(SKILLS_DICTIONARY[req]["name"])

    # Calculate recommended skill status
    recommended_matched = []
    recommended_missing = []
    for rec in reqs["recommended"]:
        if rec in extracted_keys:
            recommended_matched.append(SKILLS_DICTIONARY[rec]["name"])
        else:
            recommended_missing.append(SKILLS_DICTIONARY[rec]["name"])

    # Score percentages
    total_required = len(reqs["required"])
    matched_required = len(matched)
    
    match_percentage = round((matched_required / total_required) * 100, 1) if total_required > 0 else 100.0
    
    # Recruiter Readiness Score calculation
    # Heavy base on matching skills + bonus for soft skills & tools
    base_readiness = match_percentage * 0.7
    soft_skills_count = len([s for s in extracted_skills if s["category"] == "soft_skills"])
    tool_skills_count = len([s for s in extracted_skills if s["category"] == "tools"])
    
    readiness_score = min(round(base_readiness + (soft_skills_count * 5) + (tool_skills_count * 3), 1), 100.0)

    return {
        "role": role_name,
        "match_percentage": match_percentage,
        "recruiter_readiness_score": readiness_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "recommended_matched": recommended_matched,
        "recommended_missing": recommended_missing
    }

def generate_custom_roadmap(missing_skills, role_name):
    """
    Takes missing skills for a job role and constructs a step-by-step
    visual milestones learning path with recommended projects and certifications.
    """
    # Group missing skills into 3 chronological phases
    phase_1 = [] # Foundations (Languages)
    phase_2 = [] # Frameworks & Databases
    phase_3 = [] # Advanced, Tools & Cloud

    for skill_name in missing_skills:
        # Find matching skill category
        category = "languages"
        for k, v in SKILLS_DICTIONARY.items():
            if v["name"].lower() == skill_name.lower():
                category = v["category"]
                break
        
        if category == "languages":
            phase_1.append(skill_name)
        elif category in ["frameworks", "databases"]:
            phase_2.append(skill_name)
        else:
            phase_3.append(skill_name)

    # Compile default nodes if everything is matched
    if not missing_skills:
        return [
            {
                "step_number": 1,
                "title": "Establish Industry Mastery",
                "description": "You possess all basic core and recommended requirements for this role! Expand your depth by diving into state-of-the-art production methodologies.",
                "skills_to_learn": "Microservices, System Design",
                "recommended_projects": [{"name": "Enterprise High-Load Architecture", "desc": "Design and simulate an API gateway handling 10k requests per second."}],
                "recommended_certifications": ["AWS Solutions Architect", "Google Cloud Professional Developer"]
            }
        ]

    steps = []
    step_num = 1

    if phase_1:
        steps.append({
            "step_number": step_num,
            "title": "Phase 1: Core Coding Foundations",
            "description": f"Kickstart your career path by mastering the primary language foundations needed for {role_name}.",
            "skills_to_learn": ", ".join(phase_1),
            "recommended_projects": [
                {"name": f"Dynamic Command-Line application in {phase_1[0]}", "desc": "Build a modular tool parsing and analyzing file operations locally."}
            ],
            "recommended_certifications": ["HackerRank Coding Certification"]
        })
        step_num += 1

    if phase_2:
        steps.append({
            "step_number": step_num,
            "title": "Phase 2: Architectural Stack & Databases",
            "description": f"Integrate data storage with responsive logic. Master the principal frameworks and data models required for {role_name} developers.",
            "skills_to_learn": ", ".join(phase_2),
            "recommended_projects": [
                {"name": "Dynamic CRUD Core platform", "desc": f"Create a full-scale backend linking database states with modern frontend elements using {phase_2[0]}."}
            ],
            "recommended_certifications": [f"MongoDB Associate Practitioner or {phase_2[0]} developer badge"]
        })
        step_num += 1

    if phase_3 or step_num <= 2:
        skills = phase_3 if phase_3 else ["Git", "Deployment"]
        steps.append({
            "step_number": step_num,
            "title": f"Phase {step_num}: Cloud, DevOps & Production",
            "description": "Package, test, and host your system in cloud production environments. Ensure proper CI/CD pipelines and teamwork controls.",
            "skills_to_learn": ", ".join(skills),
            "recommended_projects": [
                {"name": "Dockerized Portfolio Server", "desc": "Deploy a multi-container application on AWS/GCP with automated GitHub Actions testing."}
            ],
            "recommended_certifications": ["AWS Certified Cloud Practitioner", "Docker Certified Associate"]
        })

    return steps

def evaluate_ats_score(text, matched_skills, missing_skills):
    """
    Measures resume's ATS compatibility:
    1. Keyword Optimization (matches against required skills)
    2. Section Completeness (detects standard section blocks)
    3. Readability & Structure (scans length, formatting flags)
    """
    text_lower = text.lower()
    
    # 1. Keyword density
    total_relevant = len(matched_skills) + len(missing_skills)
    keyword_score = round((len(matched_skills) / total_relevant * 100), 1) if total_relevant > 0 else 85.0
    
    # 2. Section detection using robust keyword structures
    sections = {
        "Education": r'\beducation\b|\bacademics\b|\bqualifications\b',
        "Experience": r'\bexperience\b|\bwork history\b|\bemployment\b|\bprofessional experience\b',
        "Projects": r'\bprojects\b|\baccomplishments\b|\bacademic projects\b',
        "Skills": r'\bskills\b|\btechnical skills\b|\bcore competencies\b',
        "Certifications": r'\bcertifications\b|\bcertificates\b|\bcredentials\b|\badditional training\b'
    }
    
    section_results = {}
    found_count = 0
    for sec, pattern in sections.items():
        found = bool(re.search(pattern, text_lower))
        section_results[sec] = found
        if found:
            found_count += 1
            
    formatting_score = round((found_count / len(sections)) * 100, 1)

    # 3. Readability calculation
    # Short words/sentences vs huge paragraphs. Simple proxy: word count density
    word_count = len(text.split())
    if word_count < 150:
        readability = 40.0  # Too thin
    elif word_count > 1000:
        readability = 60.0  # Too wordy / keyword stuffed
    else:
        readability = 95.0  # Optimal length

    # Comprehensive ATS calculation
    ats_score = round((keyword_score * 0.5) + (formatting_score * 0.3) + (readability * 0.2), 1)

    suggestions = []
    if not section_results["Certifications"]:
        suggestions.append("Add a distinct 'Certifications' section to stand out in automated scans.")
    if not section_results["Projects"]:
        suggestions.append("Include academic or portfolio 'Projects' to demonstrate hands-on application.")
    if len(missing_skills) > 2:
        suggestions.append(f"Incorporate missing core terms like: {', '.join(missing_skills[:3])} to bypass candidate screening filters.")
    if word_count < 150:
        suggestions.append("Your resume is extremely short. Expand experience listings to at least 300 words.")

    return {
        "ats_score": ats_score,
        "keyword_optimization_score": keyword_score,
        "formatting_score": formatting_score,
        "readability_score": readability,
        "section_completeness": section_results,
        "improvement_suggestions": suggestions,
        "missing_keywords": missing_skills
    }


# ──────────────────────────────────────────────────────────────────────
# ATS CHECK WITH JOB DESCRIPTION — Compare resume against a target JD
# ──────────────────────────────────────────────────────────────────────

def evaluate_ats_with_jd(resume_text, job_description):
    """
    Compares resume keywords against a target job description.
    Extracts key terms from the JD, checks which appear in the resume,
    and highlights missing keywords with scoring.
    """
    if not resume_text or not job_description:
        return {
            "ats_score": 0,
            "matched_keywords": [],
            "missing_keywords": [],
            "keyword_density": 0,
            "suggestions": ["Please provide both resume text and a job description."]
        }

    # Extract keywords from job description
    jd_lower = job_description.lower()
    resume_lower = resume_text.lower()

    # 1. Match against known skills dictionary
    jd_skills = []
    resume_skills = []
    for key, info in SKILLS_DICTIONARY.items():
        for syn in info["synonyms"]:
            pattern = r'\b' + syn + r'\b'
            if "++" in syn or "#" in syn:
                pattern = syn
            if re.search(pattern, re.sub(r'[,;.:\(\)\n]', ' ', jd_lower)):
                jd_skills.append(info["name"])
                break

    for key, info in SKILLS_DICTIONARY.items():
        for syn in info["synonyms"]:
            pattern = r'\b' + syn + r'\b'
            if "++" in syn or "#" in syn:
                pattern = syn
            if re.search(pattern, re.sub(r'[,;.:\(\)\n]', ' ', resume_lower)):
                resume_skills.append(info["name"])
                break

    # 2. Extract additional important JD terms (nouns, role-specific words)
    jd_important_terms = set()
    important_patterns = [
        r'\b(experience|proficient|expertise|knowledge|familiarity)\s+(?:in|with)\s+([a-zA-Z\s\+\#\.]+?)(?:\.|,|\band\b|\bor\b)',
        r'\b(required|preferred|must[\-\s]?have|nice[\-\s]?to[\-\s]?have)[\s:]+([a-zA-Z\s\+\#\.,]+?)(?:\n|$)',
    ]
    for pat in important_patterns:
        for match in re.finditer(pat, job_description, re.IGNORECASE):
            terms = match.group(2).split(',')
            for t in terms:
                t = t.strip().strip('.')
                if len(t) > 2:
                    jd_important_terms.add(t.lower())

    # 3. Compute matches
    jd_skills_set = set(jd_skills)
    resume_skills_set = set(resume_skills)

    matched_keywords = sorted(list(jd_skills_set & resume_skills_set))
    missing_keywords = sorted(list(jd_skills_set - resume_skills_set))

    total_jd_keywords = len(jd_skills_set) if jd_skills_set else 1
    keyword_match_ratio = len(matched_keywords) / total_jd_keywords

    # 4. Section completeness check on resume
    resume_sections = {
        "Education": bool(re.search(r'\beducation\b|\bacademics\b|\bqualifications\b', resume_lower)),
        "Experience": bool(re.search(r'\bexperience\b|\bwork history\b|\bemployment\b', resume_lower)),
        "Projects": bool(re.search(r'\bprojects\b|\baccomplishments\b', resume_lower)),
        "Skills": bool(re.search(r'\bskills\b|\btechnical skills\b|\bcompetencies\b', resume_lower)),
        "Certifications": bool(re.search(r'\bcertifications?\b|\bcertificates?\b', resume_lower)),
    }
    sections_found = sum(1 for v in resume_sections.values() if v)
    formatting_score = round((sections_found / len(resume_sections)) * 100, 1)

    # 5. Calculate ATS score
    ats_score = round((keyword_match_ratio * 60) + (formatting_score * 0.4), 1)
    ats_score = min(ats_score, 100.0)

    # 6. Generate suggestions
    suggestions = []
    if missing_keywords:
        suggestions.append(f"Add these JD-specific keywords to your resume: {', '.join(missing_keywords[:5])}")
    if not resume_sections["Certifications"]:
        suggestions.append("Add a 'Certifications' section — many ATS systems check for this.")
    if not resume_sections["Projects"]:
        suggestions.append("Include a 'Projects' section to demonstrate practical experience.")
    if keyword_match_ratio < 0.5:
        suggestions.append("Your keyword match ratio is below 50%. Tailor your resume language to mirror the job description.")
    if keyword_match_ratio >= 0.8:
        suggestions.append("Excellent keyword alignment! Focus on quantifying your achievements for maximum impact.")

    return {
        "ats_score": ats_score,
        "keyword_match_ratio": round(keyword_match_ratio * 100, 1),
        "formatting_score": formatting_score,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "section_completeness": resume_sections,
        "jd_skills_detected": list(jd_skills_set),
        "resume_skills_detected": list(resume_skills_set),
        "suggestions": suggestions
    }


def run_grammar_checker(text):
    """
    Scans the text using regex dictionaries for spelling corrections,
    passive-to-active verbs, and stronger professional phrasing.
    Provides explanations, alternatives, and dynamic category scores.
    """
    # Fix B6: Return clean empty result when input is empty instead of using hardcoded sample text
    if not text or not text.strip():
        return {
            "corrections": [],
            "scores": {
                "grammar": 100,
                "ats": 100,
                "tone": 100,
                "readability": 100,
                "impression": 100
            }
        }

    corrections = []
    
    # 1. Spelling mistakes (type: spelling, underline: red)
    spelling_patterns = [
        (r'\b(recieve)\b', "receive", "Incorrect spelling of receive. Ensure correct spelling to maintain recruiter credibility."),
        (r'\b(seperate)\b', "separate", "Incorrect spelling of separate. Clean spelling is critical for professional styling."),
        (r'\b(enviroment)\b', "environment", "Spelling typo for environment. Standard technical terms must be spelled perfectly."),
        (r'\b(enviroments)\b', "environments", "Spelling typo for environments. Standard technical terms must be spelled perfectly."),
        (r'\b(develper)\b', "developer", "Spelling typo for developer. Core industry title terms must be flawless."),
        (r'\b(manageement)\b', "management", "Typo in management. Spelling mistakes indicate poor attention to details."),
        (r'\b(programing)\b', "programming", "Spelling typo for programming. Standard core engineering terms must be error-free."),
        (r'\b(succesful)\b', "successful", "Spelling typo for successful. Avoid grammar mistakes to pass automated scanners."),
        (r'\b(occured)\b', "occurred", "Spelling typo for occurred. Double consonants are a common source of errors."),
        (r'\b(acheivement)\b', "achievement", "Spelling typo for achievement. Professional documents demand precision."),
        (r'\b(independant)\b', "independent", "Spelling typo for independent."),
        (r'\b(definately)\b', "definitely", "Spelling typo for definitely."),
        (r'\b(accomodate)\b', "accommodate", "Spelling typo for accommodate."),
        (r'\b(maintainance)\b', "maintenance", "Spelling typo for maintenance."),
        (r'\b(neccessary)\b', "necessary", "Spelling typo for necessary."),
        (r'\b(referencs)\b', "references", "Spelling typo for references."),
        (r'\b(proffesional)\b', "professional", "Spelling typo for professional."),
    ]
    
    for pattern, replacement, explanation in spelling_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            corrections.append({
                "type": "spelling",
                "color": "red",
                "original": match.group(0),
                "suggested": replacement,
                "alternatives": [replacement, replacement.capitalize()],
                "explanation": explanation,
                "context": text[max(0, match.start()-15):min(len(text), match.end()+15)],
                "start": match.start(),
                "end": match.end()
            })

    # 2. Weak/Passive verbs (type: weak, underline: yellow)
    passive_patterns = [
        (r'\b(was responsible for running)\b', "spearheaded / orchestrated", 
         "Passive duty description. Shift to active action verbs to show authority and ownership.", 
         ["spearheaded and managed", "orchestrated", "engineered"]),
         
        (r'\b(helped with)\b', "collaborated to execute", 
         "Weak cooperative phrase. Describe your specific contribution using action-oriented language.", 
         ["collaborated to design", "contributed to engineering", "facilitated"]),
         
        (r'\b(was in charge of)\b', "directed / managed", 
         "Generic duty statement. Use decisive management verbs to show leadership presence.", 
         ["directed team execution of", "managed and steered", "orchestrated"]),
         
        (r'\b(worked on)\b', "developed / engineered", 
         "Vague action description. Specify your engineering or development contribution clearly.", 
         ["engineered and designed", "pioneered development of", "architected"]),
         
        (r'\b(assisted in)\b', "facilitated / bolstered", 
         "Subservient wording. Frame your assistance as collaborative technical facilitation.", 
         ["bolstered team delivery of", "facilitated integration of", "collaboratively engineered"]),
         
        (r'\b(did)\b', "executed / formulated", 
         "Extremely weak and generic verb. Use specialized engineering actions.", 
         ["formulated", "executed and deployed", "architected"]),

        (r'\b(helped)\b', "contributed to / drove",
         "Weak verb. Use stronger contribution language.",
         ["drove development of", "contributed to", "spearheaded"]),

        (r'\b(was responsible for)\b', "managed / led",
         "Passive responsibility statement. Use active leadership verbs.",
         ["managed", "led", "oversaw"]),
    ]
    
    for pattern, replacement, explanation, alternatives in passive_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            corrections.append({
                "type": "weak",
                "color": "yellow",
                "original": match.group(0),
                "suggested": replacement,
                "alternatives": alternatives,
                "explanation": explanation,
                "context": text[max(0, match.start()-15):min(len(text), match.end()+15)],
                "start": match.start(),
                "end": match.end()
            })
            
    # 3. Style Cliches / Repeated words (type: style, underline: blue)
    cliche_patterns = [
        (r'\b(hardworking)\b', "results-oriented", 
         "Overused resume buzzword. Replace generic traits with measurable execution style descriptors.", 
         ["results-driven", "tenacious", "execution-focused"]),
         
        (r'\b(passionate)\b', "highly dedicated", 
         "Subjective self-praise. Recruiters prefer objective professional descriptors.", 
         ["mission-driven", "skilled", "highly motivated"]),
         
        (r'\b(synergy)\b', "collaborative impact", 
         "Empty corporate jargon. Use direct, clear terms to describe team integration.", 
         ["cross-functional collaboration", "shared operational efficiency", "strategic alignment"]),
         
        (r'\b(think outside the box)\b', "innovatively resolved", 
         "Trite conversational cliche. Use formal, professional vocabulary.", 
         ["innovated custom solutions for", "engineered creative workflows for", "formulated unique pathways for"]),

        (r'\b(team player)\b', "collaborative contributor",
         "Generic cliche. Describe specific collaboration outcomes.",
         ["cross-functional collaborator", "team-oriented engineer", "collaborative partner"]),

        (r'\b(go-getter)\b', "proactive achiever",
         "Informal cliche. Use professional descriptors.",
         ["proactive contributor", "self-motivated professional", "initiative-driven"]),
    ]

    for pattern, replacement, explanation, alternatives in cliche_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            corrections.append({
                "type": "style",
                "color": "blue",
                "original": match.group(0),
                "suggested": replacement,
                "alternatives": alternatives,
                "explanation": explanation,
                "context": text[max(0, match.start()-15):min(len(text), match.end()+15)],
                "start": match.start(),
                "end": match.end()
            })

    # Sort corrections by starting index to avoid overlap issues
    corrections = sorted(corrections, key=lambda x: x["start"])

    # Calculate dynamic scores
    red_count = sum(1 for c in corrections if c["color"] == "red")
    yellow_count = sum(1 for c in corrections if c["color"] == "yellow")
    blue_count = sum(1 for c in corrections if c["color"] == "blue")
    
    grammar_score = max(55, 100 - (red_count * 15))
    ats_score = max(50, 100 - (yellow_count * 12) - (blue_count * 5))
    tone_score = max(60, 100 - (blue_count * 15))
    readability_score = max(65, 95 - (red_count * 8) - (yellow_count * 4))
    impression_score = int((grammar_score + ats_score + tone_score + readability_score) / 4)

    return {
        "corrections": corrections,
        "scores": {
            "grammar": grammar_score,
            "ats": ats_score,
            "tone": tone_score,
            "readability": readability_score,
            "impression": impression_score
        }
    }


# ──────────────────────────────────────────────────────────────────────
# LINKEDIN PROFILE ANALYSIS — Enhanced with dynamic section analysis
# ──────────────────────────────────────────────────────────────────────

def evaluate_linkedin_profile(text, extracted_skills=None):
    """
    Analyzes professional profiles using resume/profile text to optimize:
    1. Headline optimization
    2. About summary quality
    3. Skills tags
    4. Section completeness with dynamic detection
    5. Recruiter friendliness scoring
    """
    if not text or not text.strip():
        return {
            "profile_strength": 0,
            "headline_quality": "Not Provided",
            "about_suggestions": "Please provide your LinkedIn profile text or resume content for analysis.",
            "skills_optimization": [],
            "recruiter_friendliness": 0,
            "keyword_search_indexing": 0,
            "completeness_checklist": [
                {"label": "Profile Headline", "status": "Not Detected", "color": "bg-amber-50 text-amber-600"},
                {"label": "About Summary Section", "status": "Not Detected", "color": "bg-amber-50 text-amber-600"},
                {"label": "Technical Skills Listing", "status": "Not Detected", "color": "bg-amber-50 text-amber-600"},
                {"label": "Work Experience Description", "status": "Not Detected", "color": "bg-amber-50 text-amber-600"},
            ]
        }

    # Extract skills from the text if not provided
    if extracted_skills is None:
        extracted_skills = extract_skills_nlp(text)

    extracted_names = [s["name"] for s in extracted_skills]
    text_lower = text.lower()
    text_length = len(text.strip())
    word_count = len(text.split())

    # ── 1. Profile Strength Calculation ──
    profile_strength = 30.0  # Base score

    # Skill count bonus
    skill_count = len(extracted_names)
    if skill_count >= 8:
        profile_strength += 25.0
    elif skill_count >= 5:
        profile_strength += 18.0
    elif skill_count >= 3:
        profile_strength += 10.0

    # Content depth bonus
    if word_count >= 300:
        profile_strength += 20.0
    elif word_count >= 150:
        profile_strength += 12.0
    elif word_count >= 50:
        profile_strength += 5.0

    # Action verbs bonus
    action_verbs = ['developed', 'designed', 'led', 'managed', 'built', 'created',
                    'implemented', 'architected', 'deployed', 'optimized', 'spearheaded',
                    'collaborated', 'delivered', 'engineered', 'integrated']
    verbs_found = sum(1 for v in action_verbs if v in text_lower)
    profile_strength += min(verbs_found * 3, 15.0)

    # Quantifiable achievements bonus
    metrics_pattern = r'\d+\s*%|\d+\s*(?:users?|clients?|projects?|teams?|k\b|million|billion)'
    metrics_found = len(re.findall(metrics_pattern, text_lower))
    profile_strength += min(metrics_found * 4, 10.0)

    profile_strength = min(round(profile_strength, 1), 100.0)

    # ── 2. Headline Quality Assessment ──
    headline_quality = "Needs Enhancement"
    # Check if first line or a short impactful phrase exists
    first_line = text.strip().split('\n')[0].strip()
    if len(first_line) > 10 and len(first_line) < 120:
        has_role_keyword = any(kw in first_line.lower() for kw in
                              ['developer', 'engineer', 'analyst', 'designer', 'architect',
                               'manager', 'specialist', 'consultant', 'intern', 'lead'])
        has_skill = any(s.lower() in first_line.lower() for s in extracted_names[:5])
        if has_role_keyword and has_skill:
            headline_quality = "Exemplary"
        elif has_role_keyword or has_skill:
            headline_quality = "Satisfactory"

    if profile_strength > 80.0:
        headline_quality = "Exemplary"
    elif profile_strength > 60.0 and headline_quality == "Needs Enhancement":
        headline_quality = "Satisfactory"

    # ── 3. About Summary Suggestion ──
    top_skills = extracted_names[:4] if extracted_names else ["core technologies"]
    about_suggestions = (
        f"Results-driven technology professional skilled in {', '.join(top_skills)}. "
        f"Proven experience delivering high-quality solutions with measurable impact. "
        f"Seeking opportunities to leverage expertise in modern development practices."
    )

    # ── 4. Skills Optimization Tags ──
    recommended_linkedin_tags = list(extracted_names)
    # Add complementary skills not already present
    suggested_extras = ["Agile Methodologies", "Software Engineering", "System Design", "Technical Writing"]
    for extra in suggested_extras:
        if extra not in recommended_linkedin_tags:
            recommended_linkedin_tags.append(extra)

    # ── 5. Keyword Search Indexing ──
    # Score based on how many searchable technical terms are present
    total_possible_keywords = len(SKILLS_DICTIONARY)
    keyword_search_indexing = round(min((skill_count / total_possible_keywords) * 300, 100.0), 1)

    # ── 6. Recruiter Friendliness ──
    recruiter_friendliness = min(round(profile_strength + 5.0 + (verbs_found * 1.5), 1), 100.0)

    # ── 7. Completeness Checklist (dynamic!) ──
    completeness_checklist = []

    # Headline check
    has_headline = len(first_line) > 10 and any(kw in first_line.lower() for kw in
                                                  ['developer', 'engineer', 'analyst', 'designer', 'intern', 'lead', 'manager'])
    completeness_checklist.append({
        "label": "Profile Headline",
        "status": "Optimized" if has_headline else "Action Required",
        "color": "bg-emerald-50 text-emerald-600" if has_headline else "bg-amber-50 text-amber-600"
    })

    # About/summary check
    has_about = bool(re.search(r'\b(about|summary|profile|objective)\b', text_lower)) or word_count > 100
    completeness_checklist.append({
        "label": "About Summary Section",
        "status": "Detected" if has_about else "Action Required",
        "color": "bg-emerald-50 text-emerald-600" if has_about else "bg-amber-50 text-amber-600"
    })

    # Skills check
    has_skills = skill_count >= 3
    completeness_checklist.append({
        "label": "Technical Skills Listing",
        "status": "Optimized" if skill_count >= 6 else ("Detected" if has_skills else "Missing"),
        "color": "bg-emerald-50 text-emerald-600" if has_skills else "bg-rose-50 text-rose-600"
    })

    # Experience check
    has_experience = bool(re.search(r'\b(experience|intern|engineer|developer|work|employed|present)\b', text_lower))
    completeness_checklist.append({
        "label": "Work Experience Description",
        "status": "Detected" if has_experience else "Missing",
        "color": "bg-emerald-50 text-emerald-600" if has_experience else "bg-rose-50 text-rose-600"
    })

    # Certifications check
    has_certs = bool(re.search(r'\b(certification|certificate|certified|credential|badge)\b', text_lower))
    completeness_checklist.append({
        "label": "Certifications & Badges",
        "status": "Detected" if has_certs else "Not Listed",
        "color": "bg-emerald-50 text-emerald-600" if has_certs else "bg-amber-50 text-amber-600"
    })

    # Projects check
    has_projects = bool(re.search(r'\b(project|portfolio|built|created|developed)\b', text_lower))
    completeness_checklist.append({
        "label": "Featured Projects",
        "status": "Detected" if has_projects else "Not Listed",
        "color": "bg-emerald-50 text-emerald-600" if has_projects else "bg-amber-50 text-amber-600"
    })

    return {
        "profile_strength": profile_strength,
        "headline_quality": headline_quality,
        "about_suggestions": about_suggestions,
        "skills_optimization": recommended_linkedin_tags,
        "recruiter_friendliness": recruiter_friendliness,
        "keyword_search_indexing": keyword_search_indexing,
        "completeness_checklist": completeness_checklist
    }

# ──────────────────────────────────────────────────────────────────────
# ADVANCED AI RESUME REVIEW — Claude-style deep reasoning
# ──────────────────────────────────────────────────────────────────────

def generate_advanced_ai_review(resume_text, target_role, job_description=None, extracted_skills=None, parsed_sections=None):
    """
    Simulates a deep cognitive review to generate an 11-section advanced audit.
    Acts as recruiter, ATS system, and hiring manager simultaneously.
    """
    if not resume_text:
        return {"error": "Resume text is empty."}
        
    if not extracted_skills:
        extracted_skills = extract_skills_nlp(resume_text)
    elif extracted_skills and isinstance(extracted_skills[0], str):
        # Convert strings to dicts to match extract_skills_nlp output format
        extracted_skills = [{"name": s, "category": "extracted"} for s in extracted_skills]
        
    if not parsed_sections:
        parsed_sections = parse_resume_sections(resume_text)

    text_lower = resume_text.lower()
    matching_analytics = match_skills_for_role(extracted_skills, target_role)
    
    # 1. Role Match Analysis
    role_match = {
        "match_percentage": matching_analytics["match_percentage"],
        "explanation": f"Your resume achieves a {matching_analytics['match_percentage']}% alignment with typical {target_role} requirements based on core skill extraction.",
        "matched_skills": matching_analytics["matched_skills"]
    }
    
    # 2. Missing Skills Analysis
    missing_skills = {
        "critical_missing": matching_analytics["missing_skills"],
        "recommended_missing": matching_analytics["recommended_missing"],
        "nice_to_have": ["Cloud Deployments", "CI/CD", "Agile"] # Heuristic defaults
    }

    # 3. Experience Analysis & 9. Resume Rewrite Suggestions
    experience_bullets = [line.strip() for line in resume_text.split('\n') if line.strip().startswith('•') or line.strip().startswith('-')]
    weak_verbs = ['worked', 'helped', 'did', 'was responsible for', 'assisted', 'managed']
    rewrites = []
    
    for bullet in experience_bullets:
        bullet_clean = bullet.lstrip('•- ').strip()
        bullet_lower = bullet_clean.lower()
        
        has_number = bool(re.search(r'\d+|%|\$', bullet_clean))
        starts_weak = any(bullet_lower.startswith(w) for w in weak_verbs)
        
        if not has_number or starts_weak:
            suggestion = ""
            if "dashboard" in bullet_lower or "ui" in bullet_lower or "frontend" in bullet_lower:
                suggestion = f"Engineered interactive interfaces used by 50+ stakeholders, reducing latency by 20%."
            elif "api" in bullet_lower or "backend" in bullet_lower or "database" in bullet_lower:
                suggestion = f"Architected scalable endpoints and optimized database queries, handling 10k+ requests/day."
            elif "data" in bullet_lower or "analysis" in bullet_lower or "model" in bullet_lower:
                suggestion = f"Processed 100k+ records and built predictive models achieving 90% precision."
            else:
                suggestion = f"Spearheaded project development resulting in a 15% increase in operational efficiency."
                
            rewrites.append({
                "original": bullet_clean,
                "improved": suggestion,
                "reason": "Lacks quantified metrics or uses weak action verbs."
            })
            
            if len(rewrites) >= 4:
                break # Limit to 4 suggestions
                
    exp_analysis = {
        "weak_descriptions_found": len(rewrites),
        "feedback": "Several bullet points lack quantified achievements or start with passive verbs. Metrics provide scale to your accomplishments."
    }

    # 4. Over-Exaggeration Detection
    exaggerations = []
    exaggeration_patterns = [
        (r'expert in (\w+,\s*){3,}', "Claiming 'expert' level in many technologies usually invites intense technical grilling."),
        (r'100%\s*(increase|decrease|improvement)', "Absolute 100% metrics often seem statistically improbable to recruiters."),
        (r'(built|created) (entire|whole) (system|app|platform) alone', "Enterprise software is rarely built entirely alone; frame it as taking primary ownership.")
    ]
    for pat, reason in exaggeration_patterns:
        match = re.search(pat, text_lower)
        if match:
            exaggerations.append({
                "statement": text_lower[max(0, match.start()-20):min(len(text_lower), match.end()+20)],
                "confidence": 85,
                "reasoning": reason
            })

    # 5. Resume Red Flags
    red_flags = []
    if len(experience_bullets) < 2:
        red_flags.append("Missing or very thin experience bullets.")
    if not bool(re.search(r'\d{4}', resume_text)):
        red_flags.append("Missing dates/years in experience or education, making timeline unverifiable.")
    if len(rewrites) > 3:
        red_flags.append("High volume of metric-less, generic bullet points.")
        
    # 6. ATS Optimization Review
    ats_basic = evaluate_ats_score(resume_text, matching_analytics["matched_skills"], matching_analytics["missing_skills"])
    ats_review = {
        "issues": ats_basic["improvement_suggestions"],
        "section_structure": ats_basic["section_completeness"]
    }
    
    # 7. Recruiter Perspective
    recruiter_perspective = {
        "positive_impressions": [f"Candidate has exposure to {target_role} core tools like {', '.join(matching_analytics['matched_skills'][:3])}."] if matching_analytics['matched_skills'] else ["Clean resume format."],
        "concerns": [f"Lacking critical skills such as {matching_analytics['missing_skills'][0]}."] if matching_analytics['missing_skills'] else ["Experience bullet points need more numbers."],
        "hiring_risks": ["May require significant onboarding time due to skill gaps."] if matching_analytics['match_percentage'] < 60 else ["Low risk, solid technical alignment."]
    }
    
    # 8. Hiring Probability Score
    tech_fit = matching_analytics["match_percentage"]
    ats_s = ats_basic["ats_score"]
    exp_score = max(40, 100 - (len(rewrites) * 15))
    recruiter_score = max(50, tech_fit - (len(red_flags) * 10))
    overall = (tech_fit * 0.4) + (ats_s * 0.2) + (exp_score * 0.2) + (recruiter_score * 0.2)
    
    probabilities = {
        "ats_score": ats_s,
        "technical_fit": tech_fit,
        "experience_score": exp_score,
        "recruiter_score": recruiter_score,
        "overall_probability": round(overall, 1)
    }
    
    # 10. Personalized Action Plan
    top_improvements = []
    if len(rewrites) > 0: top_improvements.append("Quantify your experience bullets with concrete numbers ($, %, counts).")
    if missing_skills["critical_missing"]: top_improvements.append(f"Learn and add {missing_skills['critical_missing'][0]} to your projects.")
    if not ats_review["section_structure"].get("Projects", False): top_improvements.append("Add a dedicated Projects section.")
    top_improvements.extend(["Tailor your summary to mention the specific target role.", "Use active verbs (Spearheaded, Engineered) instead of passive ones (Worked on)."])
    
    action_plan = {
        "top_improvements": top_improvements[:5],
        "certifications_to_pursue": [f"{target_role} Professional Certification"],
        "projects_to_build": [f"A scalable web application demonstrating {matching_analytics['missing_skills'][0] if matching_analytics['missing_skills'] else 'Microservices'}."],
        "skills_to_learn": missing_skills["critical_missing"][:3],
        "estimated_improvement": f"+{round(100 - overall, 1)}%"
    }
    
    # 11. Job Description Matching
    jd_matching = None
    if job_description and job_description.strip():
        jd_match_result = evaluate_ats_with_jd(resume_text, job_description)
        jd_matching = {
            "match_percentage": jd_match_result["keyword_match_ratio"],
            "missing_keywords": jd_match_result["missing_keywords"],
            "explanation": "Your resume's language is compared against the specific terms used in the job description to estimate ATS filter passage."
        }
        
    return {
        "role_match": role_match,
        "missing_skills": missing_skills,
        "experience_analysis": exp_analysis,
        "over_exaggeration": exaggerations,
        "red_flags": red_flags,
        "ats_optimization": ats_review,
        "recruiter_perspective": recruiter_perspective,
        "probabilities": probabilities,
        "rewrites": rewrites,
        "action_plan": action_plan,
        "jd_matching": jd_matching
    }

