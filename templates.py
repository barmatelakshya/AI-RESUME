from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from pathlib import Path
import re

def parse_resume_sections(text: str) -> dict:
    """Parse resume text into sections."""
    sections = {}
    current_section = "header"
    current_content = []
    
    lines = text.split('\n')
    
    # Common section headers
    section_keywords = ['experience', 'education', 'skills', 'projects', 'certifications', 'summary']
    
    for line in lines:
        line_lower = line.strip().lower()
        
        # Check if line is a section header
        is_header = False
        for keyword in section_keywords:
            if keyword in line_lower and len(line.strip()) < 30:
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                current_section = keyword
                current_content = []
                is_header = True
                break
        
        if not is_header and line.strip():
            current_content.append(line.strip())
    
    if current_content:
        sections[current_section] = '\n'.join(current_content)
    
    return sections

def create_professional_template(text: str, filename: str) -> Path:
    """Create resume with professional template."""
    output_path = Path("uploads") / filename
    doc = SimpleDocTemplate(str(output_path), pagesize=letter, 
                           topMargin=0.5*inch, bottomMargin=0.5*inch,
                           leftMargin=0.75*inch, rightMargin=0.75*inch)
    
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    name_style = ParagraphStyle(
        'Name',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=HexColor('#1a1a1a'),
        spaceAfter=6,
        alignment=TA_CENTER
    )
    
    contact_style = ParagraphStyle(
        'Contact',
        parent=styles['Normal'],
        fontSize=10,
        textColor=HexColor('#555555'),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    section_style = ParagraphStyle(
        'Section',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=HexColor('#2c3e50'),
        spaceBefore=12,
        spaceAfter=6,
        borderWidth=0,
        borderColor=HexColor('#2c3e50'),
        borderPadding=0,
        leftIndent=0
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        textColor=HexColor('#333333')
    )
    
    # Parse sections
    sections = parse_resume_sections(text)
    
    # Header (name and contact)
    if 'header' in sections:
        header_lines = sections['header'].split('\n')
        if header_lines:
            story.append(Paragraph(header_lines[0], name_style))
            if len(header_lines) > 1:
                story.append(Paragraph(' | '.join(header_lines[1:]), contact_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    # Other sections
    section_order = ['summary', 'experience', 'education', 'skills', 'projects', 'certifications']
    
    for section_name in section_order:
        if section_name in sections:
            # Section header
            story.append(Paragraph(section_name.upper(), section_style))
            
            # Section content
            content = sections[section_name]
            for line in content.split('\n'):
                if line.strip():
                    story.append(Paragraph(line, body_style))
                    story.append(Spacer(1, 0.05*inch))
    
    doc.build(story)
    return output_path

def create_modern_template(text: str, filename: str) -> Path:
    """Create resume with modern template (two-column)."""
    output_path = Path("uploads") / filename
    doc = SimpleDocTemplate(str(output_path), pagesize=letter,
                           topMargin=0.5*inch, bottomMargin=0.5*inch,
                           leftMargin=0.5*inch, rightMargin=0.5*inch)
    
    story = []
    styles = getSampleStyleSheet()
    
    # Modern color scheme
    primary_color = HexColor('#3498db')
    text_color = HexColor('#2c3e50')
    
    name_style = ParagraphStyle(
        'ModernName',
        parent=styles['Heading1'],
        fontSize=28,
        textColor=primary_color,
        spaceAfter=8,
        alignment=TA_LEFT
    )
    
    section_style = ParagraphStyle(
        'ModernSection',
        parent=styles['Heading2'],
        fontSize=13,
        textColor=primary_color,
        spaceBefore=15,
        spaceAfter=8,
        borderWidth=1,
        borderColor=primary_color,
        borderPadding=(0, 0, 3, 0)
    )
    
    body_style = ParagraphStyle(
        'ModernBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=13,
        textColor=text_color
    )
    
    sections = parse_resume_sections(text)
    
    # Header
    if 'header' in sections:
        header_lines = sections['header'].split('\n')
        if header_lines:
            story.append(Paragraph(header_lines[0], name_style))
            if len(header_lines) > 1:
                story.append(Paragraph(' • '.join(header_lines[1:]), body_style))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Sections
    for section_name in ['summary', 'experience', 'education', 'skills', 'projects']:
        if section_name in sections:
            story.append(Paragraph(section_name.upper(), section_style))
            content = sections[section_name]
            for line in content.split('\n'):
                if line.strip():
                    story.append(Paragraph(line, body_style))
                    story.append(Spacer(1, 0.04*inch))
    
    doc.build(story)
    return output_path

def create_minimal_template(text: str, filename: str) -> Path:
    """Create resume with minimal template."""
    output_path = Path("uploads") / filename
    doc = SimpleDocTemplate(str(output_path), pagesize=letter,
                           topMargin=0.75*inch, bottomMargin=0.75*inch,
                           leftMargin=1*inch, rightMargin=1*inch)
    
    story = []
    styles = getSampleStyleSheet()
    
    name_style = ParagraphStyle(
        'MinimalName',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=HexColor('#000000'),
        spaceAfter=10,
        alignment=TA_LEFT
    )
    
    section_style = ParagraphStyle(
        'MinimalSection',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=HexColor('#000000'),
        spaceBefore=15,
        spaceAfter=8
    )
    
    body_style = ParagraphStyle(
        'MinimalBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=13
    )
    
    sections = parse_resume_sections(text)
    
    if 'header' in sections:
        header_lines = sections['header'].split('\n')
        if header_lines:
            story.append(Paragraph(header_lines[0], name_style))
            for line in header_lines[1:]:
                story.append(Paragraph(line, body_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    for section_name in ['summary', 'experience', 'education', 'skills']:
        if section_name in sections:
            story.append(Paragraph(section_name.upper(), section_style))
            content = sections[section_name]
            for line in content.split('\n'):
                if line.strip():
                    story.append(Paragraph(line, body_style))
                    story.append(Spacer(1, 0.03*inch))
    
    doc.build(story)
    return output_path
