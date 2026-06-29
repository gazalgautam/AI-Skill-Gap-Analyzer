import re
import os

def update_doc_generator():
    file_path = 'doc_generator.py'
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update PDF generator personal details
    pdf_old = """    # 1. Personal Details
    pd = resume_data.get('personalDetails', {})
    name = pd.get('name', 'Resume')
    story.append(Paragraph(name, title_style))
    contact_parts = []
    for k in ['email', 'phone', 'linkedin', 'github']:
        if pd.get(k): contact_parts.append(pd[k])"""

    pdf_new = """    # 1. Personal Details
    pd = resume_data.get('personalDetails', {})
    name = pd.get('name') or ''
    if name:
        story.append(Paragraph(name, title_style))
    contact_parts = []
    for k in ['email', 'phone', 'address', 'portfolio', 'linkedin', 'github']:
        if pd.get(k): contact_parts.append(pd[k])"""
    content = content.replace(pdf_old, pdf_new)

    # 2. Update DOCX generator personal details
    docx_old = """    pd = resume_data.get('personalDetails', {})
    name = pd.get('name', 'Resume')
    
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER if template == 'classic' else WD_ALIGN_PARAGRAPH.LEFT
    run = title_p.add_run(name)
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = primary_color
    
    contact_parts = []
    for k in ['email', 'phone', 'linkedin', 'github']:
        if pd.get(k): contact_parts.append(pd[k])"""
        
    docx_new = """    pd = resume_data.get('personalDetails', {})
    name = pd.get('name') or ''
    
    if name:
        title_p = doc.add_paragraph()
        title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER if template == 'classic' else WD_ALIGN_PARAGRAPH.LEFT
        run = title_p.add_run(name)
        run.font.size = Pt(24)
        run.font.bold = True
        run.font.color.rgb = primary_color
    
    contact_parts = []
    for k in ['email', 'phone', 'address', 'portfolio', 'linkedin', 'github']:
        if pd.get(k): contact_parts.append(pd[k])"""
    content = content.replace(docx_old, docx_new)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == '__main__':
    update_doc_generator()
