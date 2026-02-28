from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
from docx import Document
from docx.shared import Pt, RGBColor
from pathlib import Path
import io

def export_to_pdf(text: str, filename: str) -> Path:
    """Export improved resume text to PDF."""
    output_path = Path("uploads") / filename
    
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=RGBColor(0, 0, 0),
        spaceAfter=12
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        leading=14
    )
    
    # Parse text into sections
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            story.append(Spacer(1, 0.2 * inch))
            continue
        
        # Check if it's a heading (all caps or short line)
        if line.isupper() and len(line) < 30:
            story.append(Paragraph(line, title_style))
        else:
            story.append(Paragraph(line, body_style))
    
    doc.build(story)
    return output_path

def export_to_docx(text: str, filename: str) -> Path:
    """Export improved resume text to DOCX."""
    output_path = Path("uploads") / filename
    
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    # Parse text into sections
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            doc.add_paragraph()
            continue
        
        # Check if it's a heading
        if line.isupper() and len(line) < 30:
            heading = doc.add_heading(line, level=1)
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)
        else:
            doc.add_paragraph(line)
    
    doc.save(str(output_path))
    return output_path

def export_to_txt(text: str, filename: str) -> Path:
    """Export improved resume text to TXT."""
    output_path = Path("uploads") / filename
    
    with open(output_path, 'w') as f:
        f.write(text)
    
    return output_path
