import sys

with open('doc_generator.py', 'r', encoding='utf-8') as f:
    content = f.read()

import re

# We will replace everything from "def generate_pdf_resume(" down to the end of generate_docx_resume
# which ends just before "def generate_advanced_audit_pdf"

start_str = "def generate_pdf_resume("
end_str = "def generate_advanced_audit_pdf("

start_idx = content.find(start_str)
end_idx = content.find(end_str)

if start_idx == -1 or end_idx == -1:
    print("Could not find start or end index")
    sys.exit(1)

new_code = """def generate_pdf_resume(resume_data, output_path, template='classic'):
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
    name = pd.get('name', 'Resume')
    story.append(Paragraph(name, title_style))
    contact_parts = []
    for k in ['email', 'phone', 'linkedin', 'github']:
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
            story.append(Paragraph(resume_data['professionalSummary'].replace('\\n', '<br/>'), body_style))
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
                    story.append(Paragraph(content.replace('\\n', '<br/>'), body_style))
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

"""

new_file_content = content[:start_idx] + new_code + content[end_idx:]

with open('doc_generator.py', 'w', encoding='utf-8') as f:
    f.write(new_file_content)

print("Updated doc_generator.py")
