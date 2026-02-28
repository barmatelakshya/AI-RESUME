import pdfplumber
from docx import Document
from pathlib import Path
import re

def extract_text_from_pdf(file_path: Path) -> str:
    """Extract text from PDF file."""
    text = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    return "\n".join(text)

def extract_text_from_docx(file_path: Path) -> str:
    """Extract text from DOCX file."""
    doc = Document(file_path)
    return "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text)

def extract_text(file_path: Path) -> str:
    """Extract text from PDF or DOCX file."""
    if str(file_path).endswith('.pdf'):
        return extract_text_from_pdf(file_path)
    elif str(file_path).endswith('.docx'):
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format")

def normalize_text(text: str) -> str:
    """Normalize text by removing extra spaces and line breaks."""
    # Remove multiple spaces
    text = re.sub(r' +', ' ', text)
    
    # Remove multiple line breaks (keep max 2)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Remove trailing/leading whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    # Remove empty lines at start and end
    text = text.strip()
    
    return text

def parse_resume(file_path: Path) -> dict:
    """Parse resume and return raw and normalized text."""
    raw_text = extract_text(file_path)
    normalized_text = normalize_text(raw_text)
    
    return {
        "raw_text": raw_text,
        "normalized_text": normalized_text,
        "char_count": len(normalized_text),
        "line_count": len(normalized_text.split('\n'))
    }
