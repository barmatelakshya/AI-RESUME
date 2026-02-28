"""
Custom exceptions and error handlers
"""
from fastapi import HTTPException, status

class ResumeImproverException(Exception):
    """Base exception for Resume Improver"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class FileValidationError(ResumeImproverException):
    """File validation errors"""
    def __init__(self, message: str):
        super().__init__(message, status.HTTP_400_BAD_REQUEST)

class JobNotFoundError(ResumeImproverException):
    """Job not found errors"""
    def __init__(self, job_id: str):
        super().__init__(f"Job {job_id} not found", status.HTTP_404_NOT_FOUND)

class ProcessingError(ResumeImproverException):
    """Processing errors"""
    def __init__(self, message: str):
        super().__init__(f"Processing error: {message}", status.HTTP_500_INTERNAL_SERVER_ERROR)

class AIServiceError(ResumeImproverException):
    """AI service errors"""
    def __init__(self, message: str):
        super().__init__(f"AI service error: {message}", status.HTTP_503_SERVICE_UNAVAILABLE)

def validate_file(filename: str, file_size: int, max_size_mb: int = 10) -> None:
    """Validate uploaded file."""
    # Check extension
    if not filename.lower().endswith(('.pdf', '.docx')):
        raise FileValidationError(
            "Invalid file format. Only PDF and DOCX files are supported."
        )
    
    # Check file size
    max_size_bytes = max_size_mb * 1024 * 1024
    if file_size > max_size_bytes:
        raise FileValidationError(
            f"File too large. Maximum size is {max_size_mb}MB. Your file is {file_size / (1024*1024):.1f}MB."
        )
    
    # Check filename length
    if len(filename) > 255:
        raise FileValidationError(
            "Filename too long. Maximum 255 characters."
        )

def validate_job_description(text: str, max_length: int = 5000) -> None:
    """Validate job description."""
    if text and len(text) > max_length:
        raise FileValidationError(
            f"Job description too long. Maximum {max_length} characters."
        )

def validate_resume_text(text: str) -> None:
    """Validate extracted resume text."""
    if not text or len(text.strip()) < 50:
        raise ProcessingError(
            "Could not extract sufficient text from resume. Please ensure the file is not corrupted or password-protected."
        )
    
    if len(text) > 50000:
        raise ProcessingError(
            "Resume text too long. Please ensure the file contains only resume content."
        )
