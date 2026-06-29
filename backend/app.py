import os
import io
import json
import uuid
import logging
import traceback
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from database import db, User, Resume, JobRole, Skill, RoleSkill, AnalysisHistory, RoadmapStep, AtsReport, LinkedInReview, AdvancedAudit
from nlp_engine import (
    extract_skills_nlp, match_skills_for_role, generate_custom_roadmap,
    evaluate_ats_score, run_grammar_checker, evaluate_linkedin_profile,
    parse_resume_sections, evaluate_ats_with_jd, generate_advanced_ai_review
)
from doc_generator import generate_pdf_report, generate_docx_report, generate_pdf_resume, generate_docx_resume, generate_advanced_audit_pdf

# ── Configure Logging ──────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('skillbridge')

# ── PDF readers ────────────────────────────────────────────────────
try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
    logger.info("pdfplumber loaded successfully")
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
    logger.info("PyMuPDF (fitz) loaded successfully")
except ImportError:
    PYMUPDF_AVAILABLE = False

try:
    from pypdf import PdfReader
    PYPDF_AVAILABLE = True
    logger.info("pypdf loaded successfully")
except ImportError:
    PYPDF_AVAILABLE = False

app = Flask(__name__)
CORS(app)

# Database configuration
db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'skillbridge.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static', 'uploads')
app.config['SECRET_KEY'] = 'skillbridge-super-secret-key-13579'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max upload

# Allowed file extensions
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.doc'}

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize DB
db.init_app(app)


def allowed_file(filename):
    """Validate file extension against allowed types."""
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def extract_text_from_pdf(file_path):
    """
    Extract text from PDF using multiple libraries as fallbacks:
    1. pdfplumber (best for structured PDFs)
    2. PyMuPDF/fitz (great for complex layouts)
    3. pypdf (basic fallback)
    """
    extracted_text = ""

    # Try pdfplumber first — best for structured tables and text
    if PDFPLUMBER_AVAILABLE:
        try:
            with pdfplumber.open(file_path) as pdf:
                pages_text = []
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        pages_text.append(page_text)
                extracted_text = "\n".join(pages_text).strip()
                if extracted_text:
                    logger.info(f"PDF extracted via pdfplumber: {len(extracted_text)} chars")
                    return extracted_text
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed: {e}")

    # Try PyMuPDF as second choice
    if PYMUPDF_AVAILABLE:
        try:
            doc = fitz.open(file_path)
            pages_text = []
            for page in doc:
                page_text = page.get_text()
                if page_text:
                    pages_text.append(page_text)
            doc.close()
            extracted_text = "\n".join(pages_text).strip()
            if extracted_text:
                logger.info(f"PDF extracted via PyMuPDF: {len(extracted_text)} chars")
                return extracted_text
        except Exception as e:
            logger.warning(f"PyMuPDF extraction failed: {e}")

    # Fall back to pypdf
    if PYPDF_AVAILABLE:
        try:
            reader = PdfReader(file_path)
            pages_text = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            extracted_text = "\n".join(pages_text).strip()
            if extracted_text:
                logger.info(f"PDF extracted via pypdf: {len(extracted_text)} chars")
                return extracted_text
        except Exception as e:
            logger.warning(f"pypdf extraction failed: {e}")

    return extracted_text


# Helper function to seed database with standard configurations
def seed_database():
    with app.app_context():
        db.create_all()
        
        # Seed Roles if empty
        if not JobRole.query.first():
            roles = [
                JobRole(title="Frontend Developer", description="Builds interactive and visual client-side user interfaces.", min_experience="0-2 Years"),
                JobRole(title="Python Developer", description="Develops highly scalable backends, microservices, and scripts.", min_experience="1-3 Years"),
                JobRole(title="Data Analyst", description="Analyzes complex data aggregates to deliver clean actionable insights.", min_experience="0-2 Years"),
                JobRole(title="Full Stack Developer", description="Bridges frontend user interactions with scalable database backends.", min_experience="2-4 Years"),
                JobRole(title="AI/ML Intern", description="Applies regression, clustering, and simple neural nets on structured models.", min_experience="0-1 Years"),
                JobRole(title="Web Developer", description="Designs, structures, and hosts custom web portals and sites.", min_experience="0-2 Years")
            ]
            db.session.bulk_save_objects(roles)
            db.session.commit()
            logger.info("Job Roles seeded successfully!")

        # Seed Skills if empty
        if not Skill.query.first():
            from nlp_engine import SKILLS_DICTIONARY
            skills_to_add = []
            for key, info in SKILLS_DICTIONARY.items():
                skills_to_add.append(Skill(name=info["name"], category=info["category"]))
            db.session.bulk_save_objects(skills_to_add)
            db.session.commit()
            logger.info("Skills Dictionary seeded successfully!")

            # Map skills to roles
            from nlp_engine import ROLE_REQUIREMENTS
            for role_title, reqs in ROLE_REQUIREMENTS.items():
                role_obj = JobRole.query.filter_by(title=role_title).first()
                if role_obj:
                    # Map required skills
                    for skill_key in reqs["required"]:
                        skill_name = SKILLS_DICTIONARY[skill_key]["name"]
                        skill_obj = Skill.query.filter_by(name=skill_name).first()
                        if skill_obj:
                            db.session.add(RoleSkill(role_id=role_obj.id, skill_id=skill_obj.id, is_mandatory=True))
                    # Map recommended skills
                    for skill_key in reqs["recommended"]:
                        skill_name = SKILLS_DICTIONARY[skill_key]["name"]
                        skill_obj = Skill.query.filter_by(name=skill_name).first()
                        if skill_obj:
                            db.session.add(RoleSkill(role_id=role_obj.id, skill_id=skill_obj.id, is_mandatory=False))
            db.session.commit()
            logger.info("Role Skills mapped successfully!")

# Seed database on startup
seed_database()

# ----------------- AUTHENTICATION ENDPOINTS -----------------

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'user')

    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"error": "Email already registered"}), 400

    password_hash = generate_password_hash(password)
    new_user = User(name=name, email=email, password_hash=password_hash, role=role)
    db.session.add(new_user)
    db.session.commit()
    logger.info(f"New user registered: {email}")

    return jsonify({"message": "User registered successfully", "user": new_user.to_dict()}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password"}), 401

    logger.info(f"User logged in: {email}")
    return jsonify({
        "message": "Login successful",
        "user": user.to_dict(),
        "token": f"mock-jwt-token-{user.id}"
    }), 200

# ----------------- CONFIG & ROLES ENDPOINTS -----------------

@app.route('/api/roles', methods=['GET'])
def get_roles():
    roles = JobRole.query.all()
    return jsonify([r.to_dict() for r in roles]), 200

@app.route('/api/skills', methods=['GET'])
def get_skills():
    skills = Skill.query.all()
    return jsonify([s.to_dict() for s in skills]), 200

# ----------------- PARSING & SCANNERS ENDPOINTS -----------------

@app.route('/api/analyze-resume', methods=['POST'])
def analyze_resume():
    """
    Accepts text or resume files. Extracts skillsets, maps target role match ratios,
    creates custom roadmaps, parses contact info, and saves results in SQLite.
    """
    target_role = request.form.get('target_role', 'Frontend Developer')
    user_id = request.form.get('user_id')
    raw_text = request.form.get('raw_text', '')
    
    # Check for file upload
    file = request.files.get('file')
    filename = "text_paste.txt"
    file_path = "pasted_text"
    
    if file:
        filename = file.filename
        
        # Validate file extension (Fix B3)
        if not allowed_file(filename):
            logger.warning(f"Rejected file upload: {filename} (invalid extension)")
            return jsonify({"error": f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"}), 400

        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        logger.info(f"File uploaded: {filename}")
        
        # Extract text based on file type
        ext = os.path.splitext(filename)[1].lower()
        if ext == '.docx' or ext == '.doc':
            try:
                from docx import Document as DocxDocument
                doc = DocxDocument(file_path)
                raw_text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
                logger.info(f"DOCX extracted: {len(raw_text)} chars")
            except Exception as e:
                logger.error(f"DOCX extraction error: {e}")
                return jsonify({"error": f"Failed to read DOCX file: {str(e)}"}), 400
        elif ext == '.pdf':
            raw_text = extract_text_from_pdf(file_path)
            if not raw_text:
                logger.warning(f"Could not extract text from PDF: {filename}")
                return jsonify({"error": "Could not extract text from this PDF. Please try a text-based PDF or upload DOCX."}), 400
        else:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    raw_text = f.read()
                logger.info(f"Text file read: {len(raw_text)} chars")
            except Exception as e:
                logger.error(f"Text file read error: {e}")
                return jsonify({"error": f"Failed to read file: {str(e)}"}), 400
                
    if not raw_text or not raw_text.strip():
        return jsonify({"error": "No resume text content found. Please upload a file or paste text."}), 400

    logger.info(f"Analyzing resume for role: {target_role}, text length: {len(raw_text)}")

    # Parse resume sections (NEW — Fixes B5)
    parsed_sections = parse_resume_sections(raw_text)

    # Execute NLP parsing engines
    extracted_skills = extract_skills_nlp(raw_text)
    matching_analytics = match_skills_for_role(extracted_skills, target_role)
    ats_results = evaluate_ats_score(raw_text, matching_analytics["matched_skills"], matching_analytics["missing_skills"])
    grammar_results = run_grammar_checker(raw_text)
    linkedin_results = evaluate_linkedin_profile(raw_text, extracted_skills)
    roadmap_nodes = generate_custom_roadmap(matching_analytics["missing_skills"], target_role)

    # Compute category scores for radar chart (NEW — Fixes F4)
    category_scores = {"languages": 0, "frameworks": 0, "databases": 0, "tools": 0, "soft_skills": 0}
    category_totals = {"languages": 0, "frameworks": 0, "databases": 0, "tools": 0, "soft_skills": 0}
    
    reqs = {}
    from nlp_engine import ROLE_REQUIREMENTS, SKILLS_DICTIONARY
    role_reqs = ROLE_REQUIREMENTS.get(target_role, {})
    all_req_keys = role_reqs.get("required", []) + role_reqs.get("recommended", [])
    
    extracted_keys = set()
    for s in extracted_skills:
        for k, v in SKILLS_DICTIONARY.items():
            if v["name"] == s["name"]:
                extracted_keys.add(k)
                break
    
    for req_key in all_req_keys:
        if req_key in SKILLS_DICTIONARY:
            cat = SKILLS_DICTIONARY[req_key]["category"]
            category_totals[cat] = category_totals.get(cat, 0) + 1
            if req_key in extracted_keys:
                category_scores[cat] = category_scores.get(cat, 0) + 1
    
    radar_data = {}
    for cat in category_totals:
        if category_totals[cat] > 0:
            radar_data[cat] = round((category_scores[cat] / category_totals[cat]) * 100, 1)
        else:
            # If no requirements in this category, score based on extracted skills presence
            has_cat = any(s["category"] == cat for s in extracted_skills)
            radar_data[cat] = 75.0 if has_cat else 30.0

    # Save to Database
    resume = Resume(
        user_id=int(user_id) if user_id and user_id != 'null' else None,
        filename=filename,
        file_path=file_path,
        raw_text=raw_text,
        parsed_skills=json.dumps([s["name"] for s in extracted_skills]),
        target_role=target_role
    )
    db.session.add(resume)
    db.session.commit()

    # Save analysis history
    history = AnalysisHistory(
        user_id=resume.user_id,
        resume_id=resume.id,
        target_role=target_role,
        match_percentage=matching_analytics["match_percentage"],
        ats_score=ats_results["ats_score"],
        recruiter_readiness_score=matching_analytics["recruiter_readiness_score"],
        missing_skills=json.dumps(matching_analytics["missing_skills"])
    )
    db.session.add(history)

    # Save roadmap steps
    for step in roadmap_nodes:
        db_step = RoadmapStep(
            resume_id=resume.id,
            step_number=step["step_number"],
            title=step["title"],
            description=step["description"],
            skills_to_learn=step["skills_to_learn"],
            recommended_projects=json.dumps(step["recommended_projects"]),
            recommended_certifications=json.dumps(step["recommended_certifications"])
        )
        db.session.add(db_step)

    # Save ATS report
    ats_rep = AtsReport(
        resume_id=resume.id,
        ats_score=ats_results["ats_score"],
        keyword_optimization_score=ats_results["keyword_optimization_score"],
        formatting_score=ats_results["formatting_score"],
        readibility_score=ats_results["readability_score"],
        missing_keywords=json.dumps(ats_results["missing_keywords"]),
        section_completeness=json.dumps(ats_results["section_completeness"]),
        improvement_suggestions=json.dumps(ats_results["improvement_suggestions"])
    )
    db.session.add(ats_rep)

    # Save LinkedIn review
    linkedin_rev = LinkedInReview(
        resume_id=resume.id,
        profile_strength=linkedin_results["profile_strength"],
        headline_quality=linkedin_results["headline_quality"],
        about_suggestions=linkedin_results["about_suggestions"],
        skills_optimization=json.dumps(linkedin_results["skills_optimization"]),
        recruiter_friendliness=linkedin_results["recruiter_friendliness"]
    )
    db.session.add(linkedin_rev)
    db.session.commit()

    logger.info(f"Analysis complete for resume #{resume.id}: ATS={ats_results['ats_score']}, Match={matching_analytics['match_percentage']}%")

    return jsonify({
        "resume_id": resume.id,
        "history_id": history.id,
        "parsed_sections": parsed_sections,
        "extracted_skills": [s["name"] for s in extracted_skills],
        "matching_analytics": matching_analytics,
        "ats_results": ats_results,
        "grammar_results": grammar_results,
        "linkedin_results": linkedin_results,
        "roadmap_nodes": roadmap_nodes,
        "radar_data": radar_data
    }), 200

@app.route('/api/history', methods=['GET'])
def get_history():
    user_id = request.args.get('user_id')
    if not user_id:
        # Return last 10 scans if no user specific ID is supplied
        history_items = AnalysisHistory.query.order_by(AnalysisHistory.created_at.desc()).limit(10).all()
    else:
        history_items = AnalysisHistory.query.filter_by(user_id=int(user_id)).order_by(AnalysisHistory.created_at.desc()).all()
    
    return jsonify([h.to_dict() for h in history_items]), 200

# ----------------- ANALYSIS RETRIEVAL ENDPOINT (NEW) -----------------

@app.route('/api/analysis/<int:resume_id>', methods=['GET'])
def get_analysis(resume_id):
    """Retrieve stored analysis results for a given resume ID."""
    resume = Resume.query.get(resume_id)
    if not resume:
        return jsonify({"error": "Resume not found"}), 404

    history = AnalysisHistory.query.filter_by(resume_id=resume.id).first()
    ats = AtsReport.query.filter_by(resume_id=resume.id).first()
    linkedin = LinkedInReview.query.filter_by(resume_id=resume.id).first()
    roadmap_steps = RoadmapStep.query.filter_by(resume_id=resume.id).order_by(RoadmapStep.step_number).all()

    return jsonify({
        "resume_id": resume.id,
        "filename": resume.filename,
        "target_role": resume.target_role,
        "extracted_skills": json.loads(resume.parsed_skills or '[]'),
        "history": history.to_dict() if history else None,
        "ats_report": ats.to_dict() if ats else None,
        "linkedin_review": linkedin.to_dict() if linkedin else None,
        "roadmap_steps": [s.to_dict() for s in roadmap_steps]
    }), 200

# ----------------- LINKEDIN REVIEW ENDPOINT (NEW — Fixes B9) -----------------

@app.route('/api/linkedin-review', methods=['POST'])
def linkedin_review():
    """
    Accepts profile text and returns comprehensive LinkedIn optimization analysis
    with dynamic completeness checklist and scoring.
    """
    data = request.get_json() or {}
    text = data.get('text', '')

    if not text or not text.strip():
        return jsonify({"error": "Please provide LinkedIn profile text for analysis."}), 400

    logger.info(f"LinkedIn review requested: {len(text)} chars")
    results = evaluate_linkedin_profile(text)
    return jsonify(results), 200

# ----------------- ATS CHECK WITH JOB DESCRIPTION ENDPOINT (NEW — Fixes B10) -----------------

@app.route('/api/ats-check', methods=['POST'])
def ats_check():
    """
    Accepts resume text and job description, compares keywords,
    and returns detailed ATS compatibility analysis.
    """
    data = request.get_json() or {}
    resume_text = data.get('resume_text', '')
    job_description = data.get('job_description', '')

    if not resume_text:
        return jsonify({"error": "Resume text is required."}), 400
    if not job_description:
        return jsonify({"error": "Job description is required."}), 400

    logger.info(f"ATS check with JD requested: resume={len(resume_text)} chars, jd={len(job_description)} chars")
    results = evaluate_ats_with_jd(resume_text, job_description)
    return jsonify(results), 200

# ----------------- ADVANCED AI AUDIT ENDPOINT (NEW) -----------------

@app.route('/api/advanced-audit', methods=['POST'])
def advanced_audit():
    """
    Performs the full 11-section Claude-style deep reasoning audit.
    Saves results to the AdvancedAudit DB table.
    """
    data = request.get_json() or {}
    resume_id = data.get('resume_id')
    job_description = data.get('job_description', '')
    
    if not resume_id:
        return jsonify({"error": "resume_id is required"}), 400
        
    resume = Resume.query.get(resume_id)
    if not resume:
        return jsonify({"error": "Resume not found"}), 404
        
    logger.info(f"Running Advanced AI Audit for Resume ID: {resume_id}")
    
    # We pass the extracted text to our new comprehensive heuristic engine
    audit_results = generate_advanced_ai_review(
        resume_text=resume.raw_text,
        target_role=resume.target_role or "Professional",
        job_description=job_description,
        extracted_skills=json.loads(resume.parsed_skills or '[]')
    )
    
    if "error" in audit_results:
        return jsonify(audit_results), 400
        
    # Save to database
    try:
        # Update or create
        existing_audit = AdvancedAudit.query.filter_by(resume_id=resume.id).first()
        if existing_audit:
            existing_audit.audit_data = json.dumps(audit_results)
        else:
            new_audit = AdvancedAudit(
                resume_id=resume.id,
                audit_data=json.dumps(audit_results)
            )
            db.session.add(new_audit)
        db.session.commit()
    except Exception as e:
        logger.error(f"Failed to save advanced audit to DB: {e}", exc_info=True)
        db.session.rollback()
        
    return jsonify(audit_results), 200

# ----------------- ADVANCED AUDIT REPORT EXPORTER (NEW) -----------------

@app.route('/api/export-advanced-report', methods=['GET'])
def export_advanced_report():
    resume_id = request.args.get('resume_id')
    
    if not resume_id:
        return jsonify({"error": "resume_id is required"}), 400
        
    audit = AdvancedAudit.query.filter_by(resume_id=resume_id).first()
    if not audit:
        return jsonify({"error": "Advanced audit for this resume not found. Please run the audit first."}), 404
        
    audit_data = json.loads(audit.audit_data)
    
    try:
        temp_filename = f"advanced_ai_audit_{resume_id}.pdf"
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
        
        generate_advanced_audit_pdf(audit_data, temp_path)
        
        logger.info(f"Advanced audit PDF generated: {temp_filename}")
        return send_file(
            temp_path, mimetype="application/pdf",
            as_attachment=True,
            download_name=temp_filename,
            max_age=0
        )
    except Exception as e:
        logger.error(f"Advanced audit report generation failed: {e}", exc_info=True)
        return jsonify({"error": f"Report generation failed: {str(e)}"}), 500


# ----------------- REPORT EXPORTER ENDPOINT -----------------

@app.route('/api/export-report', methods=['GET'])
def export_report():
    resume_id = request.args.get('resume_id')
    format_type = request.args.get('format', 'pdf').lower()
    
    if not resume_id:
        return jsonify({"error": "resume_id is required"}), 400
        
    resume = Resume.query.get(resume_id)
    if not resume:
        return jsonify({"error": "Resume not found"}), 404
        
    history = AnalysisHistory.query.filter_by(resume_id=resume.id).first()
    ats = AtsReport.query.filter_by(resume_id=resume.id).first()
    roadmap_steps = RoadmapStep.query.filter_by(resume_id=resume.id).order_by(RoadmapStep.step_number).all()
    
    if not history or not ats:
        return jsonify({"error": "Analysis history for this resume not found"}), 404

    analysis_data = {
        "target_role": resume.target_role or "Professional",
        "match_percentage": history.match_percentage or 0,
        "ats_score": history.ats_score or 0,
        "recruiter_readiness_score": history.recruiter_readiness_score or 0,
        "matched_skills": json.loads(resume.parsed_skills or '[]'),
        "missing_skills": json.loads(history.missing_skills or '[]'),
        "suggestions": json.loads(ats.improvement_suggestions or '[]'),
        "keyword_optimization_score": ats.keyword_optimization_score or 0,
        "formatting_score": ats.formatting_score or 0,
        "readability_score": ats.readibility_score or 0,
        "section_completeness": json.loads(ats.section_completeness or '{}'),
        "roadmap_steps": [s.to_dict() for s in roadmap_steps]
    }

    try:
        safe_role = (resume.target_role or 'report').lower().replace(' ', '_')
        temp_filename = f"skillbridge_report_{safe_role}_{resume_id}.{format_type}"
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)

        if format_type == 'docx':
            generate_docx_report(analysis_data, temp_path)
            mtype = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        else:
            generate_pdf_report(analysis_data, temp_path)
            mtype = "application/pdf"

        logger.info(f"Report generated: {temp_filename}")
        return send_file(
            temp_path, mimetype=mtype,
            as_attachment=True,
            download_name=temp_filename,
            max_age=0
        )
    except Exception as e:
        logger.error(f"Report generation failed: {e}", exc_info=True)
        return jsonify({"error": f"Report generation failed: {str(e)}"}), 500

# ----------------- RESUME BUILDER EXPORTER ENDPOINT -----------------


@app.route('/api/generate-resume-suggestions', methods=['POST'])
def generate_resume_suggestions():
    data = request.json
    target_role = data.get('target_role', 'Software Engineer')
    resume_text = data.get('resume_text', '')
    
    try:
        from core.gemini_service import gemini_manager
        
        prompt = f"""
        You are an expert ATS-optimized resume writer and career coach.
        The user is applying for a '{target_role}' role.
        Generate structured resume suggestions for this role.
        Do NOT include generic placeholders like "John Doe" or "[Company Name]". Use realistic, impressive examples.
        
        Context about the user (if any):
        {resume_text[:2000] if resume_text else 'No context provided. Generate highly effective generic examples for the role.'}
        
        Return ONLY a JSON object with this exact structure:
        {{
            "summary": [
                "3 different professional summary options (2-3 sentences each)"
            ],
            "projects": [
                "5 impressive project bullet points containing quantifiable metrics (e.g., 'Engineered a scalable REST API using Node.js, reducing latency by 40%...')"
            ],
            "skills": {{
                "Languages": "e.g., Python, JavaScript, SQL",
                "Frameworks/Tools": "e.g., React, Node.js, Docker",
                "Core Concepts": "e.g., System Design, Agile, TDD"
            }},
            "achievements": [
                "3 impressive achievement statements"
            ]
        }}
        """
        response_text = gemini_manager.generate_content(prompt)
        
        # Clean markdown formatting if present
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        elif response_text.startswith("```"):
            response_text = response_text[3:-3]
            
        import json
        suggestions = json.loads(response_text)
        return jsonify(suggestions), 200
    except Exception as e:
        logger.error(f"Error generating suggestions: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

@app.route('/api/export-resume', methods=['POST'])
def export_resume():
    try:
        resume_data = request.get_json() or {}
        format_type = resume_data.get('format', 'pdf').lower()
        template_type = resume_data.get('template', 'classic').lower()

        # Sanitize required fields — never let them be empty strings
        pd = resume_data.get('personalDetails', {})
        name = pd.get('name', 'Resume') if pd.get('name', '').strip() else 'Resume'

        uid = uuid.uuid4().hex[:8]
        safe_name = name.replace(' ', '_').replace('/', '_')[:30]
        temp_filename = f"resume_{safe_name}_{uid}.{format_type}"
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)

        # Ensure upload folder exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

        if format_type == 'docx':
            generate_docx_resume(resume_data, temp_path, template=template_type)
            mtype = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        else:
            generate_pdf_resume(resume_data, temp_path, template=template_type)
            mtype = "application/pdf"

        logger.info(f"Resume exported: {temp_filename}")
        return send_file(
            temp_path,
            mimetype=mtype,
            as_attachment=True,
            download_name=temp_filename,
            max_age=0
        )
    except Exception as e:
        logger.error(f"Resume export failed: {e}", exc_info=True)
        return jsonify({"error": f"Resume export failed: {str(e)}"}), 500

# ----------------- RESUME HISTORY ENDPOINT -----------------

@app.route('/api/resumes', methods=['GET'])
def get_user_resumes():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "User ID is required"}), 400
        
    try:
        histories = AnalysisHistory.query.filter_by(user_id=user_id).order_by(AnalysisHistory.created_at.desc()).all()
        results = []
        for h in histories:
            resume = Resume.query.get(h.resume_id)
            if resume:
                data = h.to_dict()
                data['filename'] = resume.filename
                data['parsed_skills'] = resume.parsed_skills
                results.append(data)
                
        return jsonify(results), 200
    except Exception as e:
        logger.error(f"Error fetching resumes: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

# ----------------- ADMIN DASHBOARD METRICS (SINGLE — Fixed B1, B2) -----------------

@app.route('/api/admin/metrics', methods=['GET'])
def get_admin_metrics():
    try:
        total_users = User.query.count()
        total_resumes = Resume.query.count()
        total_scans = AnalysisHistory.query.count()
        
        histories = AnalysisHistory.query.all()
        avg_ats = sum((h.ats_score or 0) for h in histories) / len(histories) if histories else 0
        avg_match = sum((h.match_percentage or 0) for h in histories) / len(histories) if histories else 0
        
        # Fix B2: Use u.name instead of u.username
        users = User.query.order_by(User.created_at.desc()).limit(10).all()
        user_data = [{
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "date": u.created_at.strftime('%Y-%m-%d') if u.created_at else 'N/A',
            "status": "Active"
        } for u in users]
        
        resumes = Resume.query.order_by(Resume.created_at.desc()).limit(10).all()
        resume_data = []
        for r in resumes:
            hist = AnalysisHistory.query.filter_by(resume_id=r.id).first()
            user_rec = User.query.get(r.user_id) if r.user_id else None
            resume_data.append({
                "id": r.id,
                "filename": r.filename,
                "user": user_rec.name if user_rec else "Guest",
                "role": r.target_role or "Unspecified",
                "score": hist.ats_score if hist else 0,
                "date": r.created_at.strftime('%Y-%m-%d') if r.created_at else 'N/A'
            })
            
        return jsonify({
            "metrics": {
                "total_users": total_users,
                "total_resumes": total_resumes,
                "total_scans": total_scans,
                "average_ats_score": round(avg_ats, 1),
                "average_match_ratio": round(avg_match, 1)
            },
            "users": user_data,
            "resumes": resume_data
        })
    except Exception as e:
        logger.error(f"Admin metrics error: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

# NOTE: Duplicate /api/admin/metrics route REMOVED (was B1 bug)

# ----------------- CHATBOT ASSISTANT ENDPOINT -----------------

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    message = data.get('message', '').lower()
    
    # Custom interactive chatbot heuristics
    reply = "I'm your SkillBridge AI Career Assistant! Ask me about roadmaps, required skills for jobs, or resume optimization tips."
    
    if "python" in message:
        reply = "For Python Developers, companies look for: core Python coding, Django/Flask frameworks, database interactions (SQL/MongoDB), APIs, and Git controls."
    elif "frontend" in message or "react" in message:
        reply = "Frontend Developers should focus on JavaScript/TypeScript, React.js, Tailwind CSS for visual styling, Git versioning, and deploying on Vercel/Netlify."
    elif "ats" in message:
        reply = "To beat ATS scanners: use standard section headings (Education, Experience, Skills), clear keywords from the job description, and avoid text boxes or graphics."
    elif "roadmap" in message:
        reply = "A standard career roadmap begins with programming language fundamentals (Step 1), followed by framework integrations (Step 2), and finishes with Cloud & DevOps scaling (Step 3)."
    elif "resume" in message:
        reply = "Always list achievements with strong action verbs (e.g., 'orchestrated', 'spearheaded') and add measurable percentages to prove your design impact!"

    return jsonify({"reply": reply}), 200

# ----------------- REAL-TIME GRAMMAR CHECK ENDPOINT -----------------

@app.route('/api/grammar-check', methods=['POST'])
def grammar_check_endpoint():
    """
    Accepts raw resume text and returns detailed dynamic spelling, phrasing, and style corrections,
    accompanied by professional suggestions and five visual score indexes.
    """
    data = request.get_json() or {}
    text = data.get('text', '')
    results = run_grammar_checker(text)
    return jsonify(results), 200

# ----------------- ERROR HANDLERS -----------------

@app.errorhandler(413)
def too_large(e):
    logger.warning("File upload too large (exceeded 10MB limit)")
    return jsonify({"error": "File size exceeds the 10MB limit. Please upload a smaller file."}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def server_error(e):
    logger.error(f"Internal server error: {e}")
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    logger.info("Starting SkillBridge AI Backend Server on port 5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
