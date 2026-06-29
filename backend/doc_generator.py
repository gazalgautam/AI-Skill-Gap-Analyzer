import os
import json
import logging
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


def generate_pdf_report(analysis_data, output_path):
    """
    Dynamically compiles a professional PDF report summarizing
    ATS scores, skill gaps, roadmap, and learning recommendations.
    """
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    story = []
    
    styles = getSampleStyleSheet()
    
    # Custom styling
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#4F46E5'),
        spaceAfter=15
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=16,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=15,
        spaceAfter=8
    )

    subsection_style = ParagraphStyle(
        'SubSection',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=colors.HexColor('#334155'),
        spaceBefore=10,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#475569'),
        leading=14
    )

    highlight_style = ParagraphStyle(
        'HighlightText',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.HexColor('#1E293B'),
        leading=14
    )
    
    # Header Section
    story.append(Paragraph("SkillBridge AI — Resume Intelligence Report", title_style))
    story.append(Paragraph(f"Target Role: {analysis_data.get('target_role', 'Not Specified')}", section_style))
    story.append(Spacer(1, 10))
    
    # Overview metrics table
    data = [
        [Paragraph("<b>Metric</b>", highlight_style), Paragraph("<b>Score</b>", highlight_style)],
        [Paragraph("Skill Match Percentage", body_style), Paragraph(f"{analysis_data.get('match_percentage', 0.0)}%", body_style)],
        [Paragraph("ATS Compatibility Score", body_style), Paragraph(f"{analysis_data.get('ats_score', 0.0)}/100", body_style)],
        [Paragraph("Recruiter Readiness Score", body_style), Paragraph(f"{analysis_data.get('recruiter_readiness_score', 0.0)}/100", body_style)],
        [Paragraph("Keyword Optimization", body_style), Paragraph(f"{analysis_data.get('keyword_optimization_score', 0.0)}/100", body_style)],
        [Paragraph("Formatting Score", body_style), Paragraph(f"{analysis_data.get('formatting_score', 0.0)}/100", body_style)],
        [Paragraph("Readability Score", body_style), Paragraph(f"{analysis_data.get('readability_score', 0.0)}/100", body_style)],
    ]
    t = Table(data, colWidths=[250, 150])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EEF2FF')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))
    
    # Skills Section
    story.append(Paragraph("Skills Assessment", section_style))
    matched_skills = ", ".join(analysis_data.get("matched_skills", [])) or "None"
    missing_skills = ", ".join(analysis_data.get("missing_skills", [])) or "None"
    story.append(Paragraph(f"<b>Matched Required Skills:</b> {matched_skills}", body_style))
    story.append(Spacer(1, 5))
    story.append(Paragraph(f"<b>Missing Skills to Acquire:</b> {missing_skills}", body_style))
    story.append(Spacer(1, 15))

    # Section Completeness
    section_completeness = analysis_data.get("section_completeness", {})
    if section_completeness:
        story.append(Paragraph("Resume Section Completeness", subsection_style))
        comp_data = [[Paragraph("<b>Section</b>", highlight_style), Paragraph("<b>Status</b>", highlight_style)]]
        for sec_name, found in section_completeness.items():
            status = "✓ Detected" if found else "✗ Missing"
            comp_data.append([
                Paragraph(sec_name, body_style),
                Paragraph(status, body_style)
            ])
        comp_table = Table(comp_data, colWidths=[250, 150])
        comp_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#F0FDF4')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(comp_table)
        story.append(Spacer(1, 15))
    
    # Suggestions & Action Plan
    story.append(Paragraph("ATS Checklist & Recommendations", section_style))
    suggestions = analysis_data.get("suggestions", [])
    if not suggestions:
         suggestions = ["Your resume matches our general parsing guidelines nicely. Continue sharpening project specifics!"]
         
    for sug in suggestions:
         story.append(Paragraph(f"• {sug}", body_style))
         story.append(Spacer(1, 4))
    
    story.append(Spacer(1, 15))

    # Career Roadmap Section
    roadmap_steps = analysis_data.get("roadmap_steps", [])
    if roadmap_steps:
        story.append(Paragraph("Career Learning Roadmap", section_style))
        for step in roadmap_steps:
            title = step.get("title", "")
            desc = step.get("description", "")
            skills = step.get("skills_to_learn", "")
            
            story.append(Paragraph(f"<b>{title}</b>", highlight_style))
            story.append(Paragraph(desc, body_style))
            if skills:
                story.append(Paragraph(f"<b>Skills to Learn:</b> {skills}", body_style))
            
            # Projects
            projects_raw = step.get("recommended_projects", "[]")
            if isinstance(projects_raw, str):
                try:
                    projects = json.loads(projects_raw)
                except (json.JSONDecodeError, TypeError):
                    projects = []
            else:
                projects = projects_raw
            
            for proj in projects:
                if isinstance(proj, dict):
                    story.append(Paragraph(f"  → Project: <b>{proj.get('name', '')}</b> — {proj.get('desc', '')}", body_style))

            # Certifications
            certs_raw = step.get("recommended_certifications", "[]")
            if isinstance(certs_raw, str):
                try:
                    certs = json.loads(certs_raw)
                except (json.JSONDecodeError, TypeError):
                    certs = []
            else:
                certs = certs_raw
            
            if certs:
                story.append(Paragraph(f"  → Certifications: {', '.join(certs)}", body_style))
            
            story.append(Spacer(1, 8))

    # Footer
    story.append(Spacer(1, 20))
    story.append(Paragraph("— Generated by SkillBridge AI Resume Intelligence Engine —", ParagraphStyle(
        'Footer', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8,
        textColor=colors.HexColor('#94A3B8'), alignment=1
    )))
         
    doc.build(story)
    logger.info(f"PDF report generated: {output_path}")
    return output_path


def generate_docx_report(analysis_data, output_path):
    """
    Creates an editable Microsoft Word document (.docx) containing
    resume scores, skills checklists, roadmap, and formatting suggestions.
    """
    doc = Document()
    
    doc.add_heading('SkillBridge AI — Resume Analysis Report', 0)
    
    p = doc.add_paragraph('This document outlines the professional readiness profile gathered by the SkillBridge AI scoring engine.')
    
    doc.add_heading('Metrics Summary', level=1)
    
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Light Grid Accent 1'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Analytics Metric'
    hdr_cells[1].text = 'Value / Score'
    
    metrics = [
        ('Target Career Role', analysis_data.get('target_role', 'Not Specified')),
        ('Skill Match Percentage', f"{analysis_data.get('match_percentage', 0.0)}%"),
        ('ATS Parser Score', f"{analysis_data.get('ats_score', 0.0)}/100"),
        ('Recruiter Readiness Score', f"{analysis_data.get('recruiter_readiness_score', 0.0)}/100"),
        ('Keyword Optimization', f"{analysis_data.get('keyword_optimization_score', 0.0)}/100"),
        ('Formatting Score', f"{analysis_data.get('formatting_score', 0.0)}/100"),
        ('Readability Score', f"{analysis_data.get('readability_score', 0.0)}/100"),
    ]
    
    for metric, value in metrics:
        row_cells = table.add_row().cells
        row_cells[0].text = metric
        row_cells[1].text = str(value)
        
    doc.add_heading('Skills Comparison', level=1)
    
    matched = ", ".join(analysis_data.get("matched_skills", [])) or "None"
    missing = ", ".join(analysis_data.get("missing_skills", [])) or "None"
    
    doc.add_paragraph(f"Matched Skills: {matched}")
    doc.add_paragraph(f"Missing Skills: {missing}")

    # Section Completeness
    section_completeness = analysis_data.get("section_completeness", {})
    if section_completeness:
        doc.add_heading('Resume Section Completeness', level=2)
        for sec_name, found in section_completeness.items():
            status = "✓ Detected" if found else "✗ Missing"
            doc.add_paragraph(f"{sec_name}: {status}")
    
    doc.add_heading('ATS Action Items & Suggestions', level=1)
    suggestions = analysis_data.get("suggestions", [])
    if not suggestions:
        suggestions = ["Ensure exact keyword mappings inside active profiles."]
        
    for sug in suggestions:
        doc.add_paragraph(sug, style='List Bullet')

    # Career Roadmap
    roadmap_steps = analysis_data.get("roadmap_steps", [])
    if roadmap_steps:
        doc.add_heading('Career Learning Roadmap', level=1)
        for step in roadmap_steps:
            title = step.get("title", "")
            desc = step.get("description", "")
            skills = step.get("skills_to_learn", "")

            doc.add_heading(title, level=2)
            doc.add_paragraph(desc)
            if skills:
                doc.add_paragraph(f"Skills to Learn: {skills}")

            # Projects
            projects_raw = step.get("recommended_projects", "[]")
            if isinstance(projects_raw, str):
                try:
                    projects = json.loads(projects_raw)
                except (json.JSONDecodeError, TypeError):
                    projects = []
            else:
                projects = projects_raw

            for proj in projects:
                if isinstance(proj, dict):
                    doc.add_paragraph(f"Project: {proj.get('name', '')} — {proj.get('desc', '')}", style='List Bullet')

            # Certifications
            certs_raw = step.get("recommended_certifications", "[]")
            if isinstance(certs_raw, str):
                try:
                    certs = json.loads(certs_raw)
                except (json.JSONDecodeError, TypeError):
                    certs = []
            else:
                certs = certs_raw

            if certs:
                doc.add_paragraph(f"Target Certifications: {', '.join(certs)}", style='List Bullet')

    # Footer
    doc.add_paragraph('')
    footer_p = doc.add_paragraph('— Generated by SkillBridge AI Resume Intelligence Engine —')
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer_p.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
        
    doc.save(output_path)
    logger.info(f"DOCX report generated: {output_path}")
    return output_path


def generate_pdf_resume(resume_data, output_path, template='classic'):
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors

    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            rightMargin=45, leftMargin=45, topMargin=45, bottomMargin=45)
    story = []
    styles = getSampleStyleSheet()

    # Themes
    primary_color = colors.HexColor('#1E293B')
    title_font = 'Helvetica-Bold'
    
    if template == 'modern':
        primary_color = colors.HexColor('#4F46E5')
    elif template == 'minimalist':
        primary_color = colors.HexColor('#0F172A')

    # Styles
    title_style = ParagraphStyle('ResumeTitle', parent=styles['Heading1'], fontName=title_font, fontSize=22, textColor=primary_color, alignment=1 if template == 'classic' else 0, spaceAfter=4)
    subtitle_style = ParagraphStyle('ResumeSubtitle', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, textColor=colors.HexColor('#475569'), alignment=1 if template == 'classic' else 0, spaceAfter=15)
    section_title_style = ParagraphStyle('ResumeSectionTitle', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=11, textColor=primary_color, spaceBefore=10, spaceAfter=4)
    body_style = ParagraphStyle('ResumeBody', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, textColor=colors.HexColor('#1E293B'), leading=14, spaceAfter=3)
    bullet_style = ParagraphStyle('BulletText', parent=body_style, leftIndent=10)

    # 1. Personal Details
    pd = resume_data.get('personalDetails', {})
    name = pd.get('name') or ''
    if name:
        story.append(Paragraph(name, title_style))
    contact_parts = []
    for k in ['email', 'phone', 'address', 'portfolio', 'linkedin', 'github']:
        if pd.get(k): contact_parts.append(pd[k])
    if contact_parts:
        story.append(Paragraph('   |   '.join(contact_parts), subtitle_style))

    def add_section(title):
        story.append(Paragraph(title.upper(), section_title_style))
        line = Table([[""]], colWidths=[510], rowHeights=[1])
        line.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), primary_color), ('BOTTOMPADDING', (0,0), (-1,-1), 0), ('TOPPADDING', (0,0), (-1,-1), 0)]))
        story.append(line)
        story.append(Spacer(1, 6))

    # Dynamic Sections
    section_order = resume_data.get('sectionOrder', ['Professional Summary', 'Technical Skills', 'Experience', 'Projects', 'Education', 'Internships', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Custom'])

    for sec in section_order:
        if sec == 'Professional Summary' and resume_data.get('professionalSummary'):
            add_section("Professional Summary")
            story.append(Paragraph(resume_data['professionalSummary'].replace('\n', '<br/>'), body_style))
            story.append(Spacer(1, 5))
            
        elif sec == 'Technical Skills' and resume_data.get('technicalSkills'):
            skills = resume_data['technicalSkills']
            has_skills = any(text.strip() for cat, text in skills.items() if text)
            if has_skills:
                add_section("Technical Skills")
                for cat, text in skills.items():
                    if text and text.strip():
                        story.append(Paragraph(f"<b>{cat}:</b> {text}", body_style))
                story.append(Spacer(1, 5))
                
        elif sec == 'Experience' and resume_data.get('experience'):
            add_section("Experience")
            for item in resume_data['experience']:
                comp = item.get('company', '')
                role = item.get('role', '')
                dur = item.get('duration', '')
                
                t = Table([[Paragraph(f"<b>{role}</b>" + (f" - {comp}" if comp else ""), body_style), Paragraph(dur, ParagraphStyle('R', parent=body_style, alignment=2))]], colWidths=[350, 160])
                t.setStyle(TableStyle([('BOTTOMPADDING', (0,0), (-1,-1), 0), ('TOPPADDING', (0,0), (-1,-1), 0)]))
                story.append(t)
                
                for b in item.get('bullets', []):
                    if b.strip(): story.append(Paragraph(f"• {b}", bullet_style))
                story.append(Spacer(1, 5))
                
        elif sec == 'Projects' and resume_data.get('projects'):
            add_section("Projects")
            for item in resume_data['projects']:
                name = item.get('name', '')
                stack = item.get('techStack', '')
                hdr = f"<b>{name}</b>"
                if stack: hdr += f" | <i>{stack}</i>"
                story.append(Paragraph(hdr, body_style))
                for b in item.get('bullets', []):
                    if b.strip(): story.append(Paragraph(f"• {b}", bullet_style))
                story.append(Spacer(1, 5))

        elif sec == 'Education' and resume_data.get('education'):
            add_section("Education")
            for item in resume_data['education']:
                inst = item.get('institution', '')
                deg = item.get('degree', '')
                yr = item.get('year', '')
                cgpa = item.get('cgpa', '')
                
                left = f"<b>{inst}</b>"
                if deg: left += f"<br/>{deg}"
                if cgpa: left += f" (CGPA: {cgpa})"
                
                t = Table([[Paragraph(left, body_style), Paragraph(yr, ParagraphStyle('R', parent=body_style, alignment=2))]], colWidths=[350, 160])
                t.setStyle(TableStyle([('BOTTOMPADDING', (0,0), (-1,-1), 0), ('TOPPADDING', (0,0), (-1,-1), 0)]))
                story.append(t)
                story.append(Spacer(1, 5))

        elif sec == 'Internships' and resume_data.get('internships'):
            add_section("Internships")
            for item in resume_data['internships']:
                comp = item.get('company', '')
                role = item.get('role', '')
                dur = item.get('duration', '')
                
                t = Table([[Paragraph(f"<b>{role}</b>" + (f" - {comp}" if comp else ""), body_style), Paragraph(dur, ParagraphStyle('R', parent=body_style, alignment=2))]], colWidths=[350, 160])
                t.setStyle(TableStyle([('BOTTOMPADDING', (0,0), (-1,-1), 0), ('TOPPADDING', (0,0), (-1,-1), 0)]))
                story.append(t)
                
                for b in item.get('bullets', []):
                    if b.strip(): story.append(Paragraph(f"• {b}", bullet_style))
                story.append(Spacer(1, 5))

        elif sec == 'Certifications' and resume_data.get('certifications'):
            add_section("Certifications")
            for item in resume_data['certifications']:
                if isinstance(item, str) and item.strip():
                    story.append(Paragraph(f"• {item}", bullet_style))
                elif isinstance(item, dict) and item.get('name'):
                    story.append(Paragraph(f"• {item.get('name')}", bullet_style))
            story.append(Spacer(1, 5))
            
        elif sec == 'Achievements' and resume_data.get('achievements'):
            add_section("Achievements")
            for item in resume_data['achievements']:
                if isinstance(item, str) and item.strip():
                    story.append(Paragraph(f"• {item}", bullet_style))
            story.append(Spacer(1, 5))

        elif sec == 'Leadership' and resume_data.get('leadership'):
            add_section("Leadership & Co-Curricular Activities")
            for item in resume_data['leadership']:
                title = item.get('title', '')
                if title: story.append(Paragraph(f"<b>{title}</b>", body_style))
                for b in item.get('bullets', []):
                    if b.strip(): story.append(Paragraph(f"• {b}", bullet_style))
            story.append(Spacer(1, 5))

        elif sec == 'Languages' and resume_data.get('languages'):
            add_section("Languages")
            langs = resume_data.get('languages')
            if isinstance(langs, str):
                story.append(Paragraph(langs, body_style))
            elif isinstance(langs, list):
                story.append(Paragraph(", ".join(langs), body_style))
            story.append(Spacer(1, 5))

        elif sec == 'Custom' and resume_data.get('customSections'):
            for item in resume_data['customSections']:
                title = item.get('title', '')
                content = item.get('content', '')
                if title and content:
                    add_section(title)
                    story.append(Paragraph(content.replace('\n', '<br/>'), body_style))
                    story.append(Spacer(1, 5))

    doc.build(story)
    logger.info(f"PDF resume generated: {output_path}")
    return output_path

def generate_docx_resume(resume_data, output_path, template='classic'):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    doc = Document()
    
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)
        
    primary_color = RGBColor(0x1E, 0x29, 0x3B)
    if template == 'modern':
        primary_color = RGBColor(0x4F, 0x46, 0xE5)
        
    pd = resume_data.get('personalDetails', {})
    name = pd.get('name', 'Resume')
    
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER if template == 'classic' else WD_ALIGN_PARAGRAPH.LEFT
    title_run = title_p.add_run(name)
    title_run.font.size = Pt(22)
    title_run.font.bold = True
    title_run.font.color.rgb = primary_color
    
    contact_parts = []
    for k in ['email', 'phone', 'linkedin', 'github']:
        if pd.get(k): contact_parts.append(pd[k])
    
    if contact_parts:
        sub_p = doc.add_paragraph()
        sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER if template == 'classic' else WD_ALIGN_PARAGRAPH.LEFT
        sub_run = sub_p.add_run('   |   '.join(contact_parts))
        sub_run.font.size = Pt(9.5)
        sub_run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        
    def add_docx_section(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(title.upper())
        run.font.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = primary_color
        
        p_border = doc.add_paragraph()
        p_border.paragraph_format.space_after = Pt(4)
        run_border = p_border.add_run("_" * 80)
        run_border.font.color.rgb = primary_color
        run_border.font.size = Pt(8)

    section_order = resume_data.get('sectionOrder', ['Professional Summary', 'Technical Skills', 'Experience', 'Projects', 'Education', 'Internships', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Custom'])

    for sec in section_order:
        if sec == 'Professional Summary' and resume_data.get('professionalSummary'):
            add_docx_section("Professional Summary")
            p = doc.add_paragraph(resume_data['professionalSummary'])
            p.paragraph_format.space_after = Pt(6)
            
        elif sec == 'Technical Skills' and resume_data.get('technicalSkills'):
            skills = resume_data['technicalSkills']
            has_skills = any(text.strip() for cat, text in skills.items() if text)
            if has_skills:
                add_docx_section("Technical Skills")
                for cat, text in skills.items():
                    if text and text.strip():
                        p = doc.add_paragraph()
                        p.paragraph_format.space_after = Pt(2)
                        run = p.add_run(f"{cat}: ")
                        run.font.bold = True
                        p.add_run(text)
                        
        elif sec == 'Experience' and resume_data.get('experience'):
            add_docx_section("Experience")
            for item in resume_data['experience']:
                comp = item.get('company', '')
                role = item.get('role', '')
                dur = item.get('duration', '')
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                p.add_run(f"{role}").font.bold = True
                if comp: p.add_run(f" - {comp}")
                if dur: p.add_run(f"  |  {dur}").font.italic = True
                    
                for b in item.get('bullets', []):
                    if b.strip():
                        bp = doc.add_paragraph(b, style='List Bullet')
                        bp.paragraph_format.space_after = Pt(2)
                        
        elif sec == 'Projects' and resume_data.get('projects'):
            add_docx_section("Projects")
            for item in resume_data['projects']:
                name = item.get('name', '')
                stack = item.get('techStack', '')
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                p.add_run(f"{name}").font.bold = True
                if stack: p.add_run(f" | {stack}").font.italic = True
                for b in item.get('bullets', []):
                    if b.strip():
                        bp = doc.add_paragraph(b, style='List Bullet')
                        bp.paragraph_format.space_after = Pt(2)
                        
        elif sec == 'Education' and resume_data.get('education'):
            add_docx_section("Education")
            for item in resume_data['education']:
                inst = item.get('institution', '')
                deg = item.get('degree', '')
                yr = item.get('year', '')
                cgpa = item.get('cgpa', '')
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                p.add_run(inst).font.bold = True
                if yr: p.add_run(f"  |  {yr}")
                if deg: 
                    p2 = doc.add_paragraph(deg)
                    p2.paragraph_format.space_after = Pt(2)
                    if cgpa: p2.add_run(f" (CGPA: {cgpa})")
                    
        elif sec == 'Internships' and resume_data.get('internships'):
            add_docx_section("Internships")
            for item in resume_data['internships']:
                comp = item.get('company', '')
                role = item.get('role', '')
                dur = item.get('duration', '')
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                p.add_run(f"{role}").font.bold = True
                if comp: p.add_run(f" - {comp}")
                if dur: p.add_run(f"  |  {dur}").font.italic = True
                for b in item.get('bullets', []):
                    if b.strip():
                        bp = doc.add_paragraph(b, style='List Bullet')
                        bp.paragraph_format.space_after = Pt(2)

        elif sec == 'Certifications' and resume_data.get('certifications'):
            add_docx_section("Certifications")
            for item in resume_data['certifications']:
                if isinstance(item, str) and item.strip():
                    doc.add_paragraph(item, style='List Bullet')
                elif isinstance(item, dict) and item.get('name'):
                    doc.add_paragraph(item.get('name'), style='List Bullet')
                    
        elif sec == 'Achievements' and resume_data.get('achievements'):
            add_docx_section("Achievements")
            for item in resume_data['achievements']:
                if isinstance(item, str) and item.strip():
                    doc.add_paragraph(item, style='List Bullet')

        elif sec == 'Leadership' and resume_data.get('leadership'):
            add_docx_section("Leadership & Co-Curricular Activities")
            for item in resume_data['leadership']:
                title = item.get('title', '')
                if title:
                    p = doc.add_paragraph()
                    p.add_run(title).font.bold = True
                for b in item.get('bullets', []):
                    if b.strip():
                        doc.add_paragraph(b, style='List Bullet')

        elif sec == 'Languages' and resume_data.get('languages'):
            add_docx_section("Languages")
            langs = resume_data.get('languages')
            if isinstance(langs, str):
                doc.add_paragraph(langs)
            elif isinstance(langs, list):
                doc.add_paragraph(", ".join(langs))

        elif sec == 'Custom' and resume_data.get('customSections'):
            for item in resume_data['customSections']:
                title = item.get('title', '')
                content = item.get('content', '')
                if title and content:
                    add_docx_section(title)
                    doc.add_paragraph(content)

    doc.save(output_path)
    logger.info(f"DOCX resume generated: {output_path}")
    return output_path

def generate_advanced_audit_pdf(audit_data, output_path):
    """
    Generates a comprehensive PDF for the Advanced AI Resume Review.
    """
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            rightMargin=45, leftMargin=45, topMargin=45, bottomMargin=45)
    story = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=20, textColor=colors.HexColor('#1E293B'), spaceAfter=15)
    section_style = ParagraphStyle('SectionHeader', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=14, textColor=colors.HexColor('#4F46E5'), spaceBefore=12, spaceAfter=8)
    body_style = ParagraphStyle('BodyText', parent=styles['Normal'], fontName='Helvetica', fontSize=10, textColor=colors.HexColor('#334155'), leading=14)
    highlight_style = ParagraphStyle('HighlightText', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor('#0F172A'))

    story.append(Paragraph("Advanced AI Resume Audit", title_style))
    story.append(Spacer(1, 10))

    # 8. Probability Scores (put at top for impact)
    probs = audit_data.get("probabilities", {})
    story.append(Paragraph("Hiring Probability Scores", section_style))
    prob_data = [
        [Paragraph("<b>Metric</b>", highlight_style), Paragraph("<b>Score</b>", highlight_style)],
        [Paragraph("Overall Probability", body_style), Paragraph(f"{probs.get('overall_probability', 0)}%", body_style)],
        [Paragraph("Technical Fit", body_style), Paragraph(f"{probs.get('technical_fit', 0)}/100", body_style)],
        [Paragraph("ATS Score", body_style), Paragraph(f"{probs.get('ats_score', 0)}/100", body_style)],
        [Paragraph("Experience Score", body_style), Paragraph(f"{probs.get('experience_score', 0)}/100", body_style)],
        [Paragraph("Recruiter Score", body_style), Paragraph(f"{probs.get('recruiter_score', 0)}/100", body_style)]
    ]
    t = Table(prob_data, colWidths=[250, 150])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EEF2FF')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 15))

    # 1. Role Match
    rm = audit_data.get("role_match", {})
    story.append(Paragraph("1. Role Match Analysis", section_style))
    story.append(Paragraph(rm.get("explanation", ""), body_style))
    story.append(Spacer(1, 10))

    # 2. Missing Skills
    ms = audit_data.get("missing_skills", {})
    story.append(Paragraph("2. Missing Skills Analysis", section_style))
    story.append(Paragraph(f"<b>Critical Missing:</b> {', '.join(ms.get('critical_missing', []))}", body_style))
    story.append(Paragraph(f"<b>Recommended:</b> {', '.join(ms.get('recommended_missing', []))}", body_style))
    story.append(Spacer(1, 10))

    # 5. Red Flags
    rf = audit_data.get("red_flags", [])
    if rf:
        story.append(Paragraph("3. Resume Red Flags Detected", section_style))
        for flag in rf:
            story.append(Paragraph(f"• {flag}", body_style))
        story.append(Spacer(1, 10))

    # 9. Rewrites
    rw = audit_data.get("rewrites", [])
    if rw:
        story.append(Paragraph("4. Rewrite Suggestions", section_style))
        for r in rw:
            story.append(Paragraph(f"<b>Original:</b> {r.get('original', '')}", body_style))
            story.append(Paragraph(f"<b>Improved:</b> {r.get('improved', '')}", body_style))
            story.append(Spacer(1, 6))

    # 10. Action Plan
    ap = audit_data.get("action_plan", {})
    story.append(Paragraph("5. Personalized Action Plan", section_style))
    for imp in ap.get("top_improvements", []):
        story.append(Paragraph(f"• {imp}", body_style))
    
    doc.build(story)
    logger.info(f"Advanced audit PDF generated: {output_path}")
    return output_path

