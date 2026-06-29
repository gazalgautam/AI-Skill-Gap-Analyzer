from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user') # 'user' or 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat()
        }

class Resume(db.Model):
    __tablename__ = 'resumes'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # Nullable for guests
    filename = db.Column(db.String(200), nullable=False)
    file_path = db.Column(db.String(300), nullable=False)
    raw_text = db.Column(db.Text, nullable=False)
    parsed_skills = db.Column(db.Text, nullable=True) # JSON list serialized as text
    target_role = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class JobRole(db.Model):
    __tablename__ = 'job_roles'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    min_experience = db.Column(db.String(50), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "min_experience": self.min_experience
        }

class Skill(db.Model):
    __tablename__ = 'skills'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False) # 'languages', 'frameworks', 'databases', 'tools', 'soft_skills'

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category
        }

class RoleSkill(db.Model):
    __tablename__ = 'role_skills'
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    is_mandatory = db.Column(db.Boolean, default=True)

class AnalysisHistory(db.Model):
    __tablename__ = 'analysis_history'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    target_role = db.Column(db.String(100), nullable=False)
    match_percentage = db.Column(db.Float, nullable=False)
    ats_score = db.Column(db.Float, nullable=False)
    recruiter_readiness_score = db.Column(db.Float, nullable=False)
    missing_skills = db.Column(db.Text, nullable=True) # JSON list
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "resume_id": self.resume_id,
            "target_role": self.target_role,
            "match_percentage": self.match_percentage,
            "ats_score": self.ats_score,
            "recruiter_readiness_score": self.recruiter_readiness_score,
            "missing_skills": self.missing_skills,
            "created_at": self.created_at.isoformat()
        }

class RoadmapStep(db.Model):
    __tablename__ = 'roadmap_steps'
    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    step_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    skills_to_learn = db.Column(db.Text, nullable=True) # Comma-separated or JSON list
    recommended_projects = db.Column(db.Text, nullable=True) # JSON string of list of dicts
    recommended_certifications = db.Column(db.Text, nullable=True) # JSON list
    learning_order = db.Column(db.Integer, default=1)

    def to_dict(self):
        return {
            "id": self.id,
            "step_number": self.step_number,
            "title": self.title,
            "description": self.description,
            "skills_to_learn": self.skills_to_learn,
            "recommended_projects": self.recommended_projects,
            "recommended_certifications": self.recommended_certifications
        }

class AtsReport(db.Model):
    __tablename__ = 'ats_reports'
    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    ats_score = db.Column(db.Float, nullable=False)
    keyword_optimization_score = db.Column(db.Float, nullable=False)
    formatting_score = db.Column(db.Float, nullable=False)
    readibility_score = db.Column(db.Float, nullable=False)
    missing_keywords = db.Column(db.Text, nullable=True) # JSON list
    section_completeness = db.Column(db.Text, nullable=True) # JSON dict
    improvement_suggestions = db.Column(db.Text, nullable=True) # JSON list

    def to_dict(self):
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "ats_score": self.ats_score,
            "keyword_optimization_score": self.keyword_optimization_score,
            "formatting_score": self.formatting_score,
            "readibility_score": self.readibility_score,
            "missing_keywords": self.missing_keywords,
            "section_completeness": self.section_completeness,
            "improvement_suggestions": self.improvement_suggestions
        }

class LinkedInReview(db.Model):
    __tablename__ = 'linkedin_reviews'
    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    profile_strength = db.Column(db.Float, nullable=False)
    headline_quality = db.Column(db.Text, nullable=True)
    about_suggestions = db.Column(db.Text, nullable=True)
    skills_optimization = db.Column(db.Text, nullable=True) # JSON list
    recruiter_friendliness = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "profile_strength": self.profile_strength,
            "headline_quality": self.headline_quality,
            "about_suggestions": self.about_suggestions,
            "skills_optimization": self.skills_optimization,
            "recruiter_friendliness": self.recruiter_friendliness
        }

class AdvancedAudit(db.Model):
    __tablename__ = 'advanced_audits'
    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    audit_data = db.Column(db.Text, nullable=False) # Store the JSON response of the entire advanced audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "audit_data": self.audit_data,
            "created_at": self.created_at.isoformat()
        }

