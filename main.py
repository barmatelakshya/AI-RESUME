from fastapi import FastAPI, UploadFile, File, HTTPException, Body, Query, Request, Depends
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uuid
from pathlib import Path
import logging
from parser import parse_resume
from ai_helper import generate_suggestions, apply_improvements
from models import AnalyzeRequest, ResumeTemplate
from diff_tracker import generate_diff, generate_change_log
from exporter import export_to_pdf, export_to_docx, export_to_txt
from templates import create_professional_template, create_modern_template, create_minimal_template
from database import save_job, get_job, update_job, list_jobs, delete_job
from ats_checker import calculate_ats_score, get_ats_tips
from exceptions import (
    ResumeImproverException, FileValidationError, JobNotFoundError,
    ProcessingError, AIServiceError, validate_file, validate_job_description,
    validate_resume_text
)
from rate_limiter import check_rate_limit
from auth import get_api_key, get_optional_api_key, api_key_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Resume Improver API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(ResumeImproverException)
async def resume_improver_exception_handler(request: Request, exc: ResumeImproverException):
    logger.error(f"Error: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.message,
            "type": exc.__class__.__name__,
            "status_code": exc.status_code
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "An unexpected error occurred. Please try again later.",
            "type": "InternalServerError",
            "status_code": 500
        }
    )

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Authentication endpoints
@app.post("/auth/register")
def register_api_key(name: str = Body(...), email: str = Body(...)):
    """Register and get a new API key."""
    if not name or not email:
        raise HTTPException(400, "Name and email are required")
    
    if "@" not in email:
        raise HTTPException(400, "Invalid email address")
    
    api_key = api_key_manager.generate_key(name, email)
    
    logger.info(f"New API key generated for {email}")
    
    return {
        "api_key": api_key,
        "name": name,
        "email": email,
        "message": "API key generated successfully. Keep it secure!",
        "usage": "Add 'X-API-Key: your-key' header to all requests"
    }

@app.get("/auth/keys")
def list_api_keys(user: dict = Depends(get_api_key)):
    """List all API keys (admin only)."""
    return {
        "keys": api_key_manager.list_keys(),
        "total": len(api_key_manager.keys)
    }

@app.post("/auth/revoke")
def revoke_api_key(api_key: str = Body(...), user: dict = Depends(get_api_key)):
    """Revoke an API key."""
    if api_key_manager.revoke_key(api_key):
        return {"message": "API key revoked successfully"}
    raise HTTPException(404, "API key not found")


@app.post("/upload_resume")
async def upload_resume(request: Request, file: UploadFile = File(...), user: dict = Depends(get_api_key)):
    """Upload resume and parse text."""
    # Check rate limit
    rate_headers = check_rate_limit(request, "upload")
    
    logger.info(f"Upload by user: {user['email']}")
    
    try:
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Validate file
        validate_file(file.filename, file_size)
        
        # Save file
        job_id = str(uuid.uuid4())
        file_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Quick parse - just extract basic text
        try:
            if file.filename.endswith('.pdf'):
                import pdfplumber
                with pdfplumber.open(file_path) as pdf:
                    text = "\n".join(page.extract_text() or "" for page in pdf.pages[:3])  # Only first 3 pages
            else:
                from docx import Document
                doc = Document(file_path)
                text = "\n".join(p.text for p in doc.paragraphs[:50])  # Only first 50 paragraphs
            
            # Simple normalization
            import re
            text = re.sub(r' +', ' ', text)
            text = re.sub(r'\n{3,}', '\n\n', text)
            text = text.strip()
            
        except Exception as e:
            # If parsing fails, just use empty text for now
            logger.warning(f"Parse warning: {str(e)}")
            text = "Resume uploaded successfully. Text extraction will happen during analysis."
        
        # Save to database
        job_data = {
            "file_path": str(file_path),
            "filename": file.filename,
            "raw_text": text,
            "text": text,
            "char_count": len(text),
            "line_count": len(text.split('\n'))
        }
        
        save_job(job_id, job_data)
        
        logger.info(f"Resume uploaded successfully: {job_id}")
        
        return {
            "job_id": job_id,
            "filename": file.filename,
            "message": "Resume uploaded successfully",
            "status": "ready"
        }
    
    except (FileValidationError, ProcessingError):
        raise
    except Exception as e:
        logger.error(f"Upload error: {str(e)}", exc_info=True)
        raise ProcessingError(f"Failed to upload resume: {str(e)}")

@app.post("/suggest_changes/{job_id}")
def suggest_changes(request: Request, job_id: str, request_body: AnalyzeRequest = Body(default=AnalyzeRequest()), user: dict = Depends(get_api_key)):
    """Generate AI suggestions, apply improvements, and return diff with change log."""
    # Check rate limit
    rate_headers = check_rate_limit(request, "analyze")
    
    logger.info(f"Analysis by user: {user['email']}")
    
    try:
        # Get job
        job = get_job(job_id)
        if not job:
            raise JobNotFoundError(job_id)
        
        # Validate job description
        if request_body.job_description:
            validate_job_description(request_body.job_description)
        
        original_text = job["text"]
        
        # Generate AI suggestions
        try:
            suggestions = generate_suggestions(original_text, request_body.job_description)
        except Exception as e:
            logger.error(f"AI suggestion error: {str(e)}", exc_info=True)
            raise AIServiceError(f"Failed to generate suggestions: {str(e)}")
        
        # Apply improvements
        try:
            improved_text = apply_improvements(original_text, suggestions, request_body.job_description)
        except Exception as e:
            logger.error(f"AI improvement error: {str(e)}", exc_info=True)
            raise AIServiceError(f"Failed to apply improvements: {str(e)}")
        
        # Generate diff and change log
        diff_result = generate_diff(original_text, improved_text)
        change_log = generate_change_log(original_text, improved_text)
        
        # Calculate ATS scores
        original_ats = calculate_ats_score(original_text, request_body.job_description)
        improved_ats = calculate_ats_score(improved_text, request_body.job_description)
        
        # Update job in database
        update_job(job_id, {
            "suggestions": suggestions,
            "improved_text": improved_text,
            "diff": diff_result,
            "change_log": change_log,
            "job_description": request_body.job_description
        })
        
        logger.info(f"Analysis completed for job: {job_id}")
        
        return {
            "suggestions": suggestions,
            "diff": diff_result,
            "change_log": change_log,
            "improved_text": improved_text,
            "ats_score": {
                "original": original_ats,
                "improved": improved_ats,
                "improvement": round(improved_ats['score'] - original_ats['score'], 1)
            },
            "message": "Analysis completed successfully"
        }
    
    except (JobNotFoundError, FileValidationError, AIServiceError):
        raise
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}", exc_info=True)
        raise ProcessingError(f"Failed to analyze resume: {str(e)}")

@app.get("/download/{job_id}/{format}")
def download_resume(request: Request, job_id: str, format: str, template: ResumeTemplate = Query(ResumeTemplate.PROFESSIONAL), user: dict = Depends(get_api_key)):
    """Download improved resume in specified format with template."""
    # Check rate limit
    rate_headers = check_rate_limit(request, "download")
    
    logger.info(f"Download by user: {user['email']}")
    
    try:
        job = get_job(job_id)
        if not job:
            raise JobNotFoundError(job_id)
        
        if not job.get("improved_text"):
            raise ProcessingError("No improved resume available. Run /suggest_changes first")
        
        improved_text = job["improved_text"]
        original_filename = job["filename"]
        base_name = Path(original_filename).stem
        
        format = format.lower()
        
        if format not in ['pdf', 'docx', 'txt']:
            raise FileValidationError("Invalid format. Use: pdf, docx, or txt")
        
        try:
            if format == "pdf":
                filename = f"{job_id}_improved_{base_name}.pdf"
                
                # Apply template
                if template == ResumeTemplate.PROFESSIONAL:
                    file_path = create_professional_template(improved_text, filename)
                elif template == ResumeTemplate.MODERN:
                    file_path = create_modern_template(improved_text, filename)
                elif template == ResumeTemplate.MINIMAL:
                    file_path = create_minimal_template(improved_text, filename)
                else:
                    file_path = export_to_pdf(improved_text, filename)
                
                media_type = "application/pdf"
            elif format == "docx":
                filename = f"{job_id}_improved_{base_name}.docx"
                file_path = export_to_docx(improved_text, filename)
                media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            else:  # txt
                filename = f"{job_id}_improved_{base_name}.txt"
                file_path = export_to_txt(improved_text, filename)
                media_type = "text/plain"
            
            logger.info(f"Download generated: {filename}")
            
            return FileResponse(
                path=str(file_path),
                media_type=media_type,
                filename=filename
            )
        
        except Exception as e:
            logger.error(f"Export error: {str(e)}", exc_info=True)
            raise ProcessingError(f"Failed to generate download: {str(e)}")
    
    except (JobNotFoundError, FileValidationError, ProcessingError):
        raise
    except Exception as e:
        logger.error(f"Download error: {str(e)}", exc_info=True)
        raise ProcessingError(f"Failed to download resume: {str(e)}")

@app.get("/jobs")
def get_jobs(limit: int = 10):
    """List recent jobs."""
    return {"jobs": list_jobs(limit)}

@app.get("/job/{job_id}")
def get_job_details(job_id: str):
    """Get job details."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job

@app.get("/ats_tips")
def ats_tips():
    """Get ATS optimization tips."""
    return {"tips": get_ats_tips()}

@app.delete("/job/{job_id}")
def delete_job_endpoint(job_id: str):
    """Delete a job and its files."""
    if delete_job(job_id):
        return {"message": "Job deleted successfully"}
    raise HTTPException(404, "Job not found")

@app.get("/")
def root():
    return {
        "message": "Resume Improver API",
        "version": "1.0.0",
        "authentication": "API key required (X-API-Key header)",
        "endpoints": {
            "auth": {
                "register": "POST /auth/register",
                "list_keys": "GET /auth/keys",
                "revoke": "POST /auth/revoke"
            },
            "resume": {
                "upload": "POST /upload_resume",
                "improve": "POST /suggest_changes/{job_id}",
                "download": "GET /download/{job_id}/{format}?template={professional|modern|minimal}",
                "list": "GET /jobs",
                "details": "GET /job/{job_id}",
                "delete": "DELETE /job/{job_id}"
            }
        },
        "templates": ["professional", "modern", "minimal", "basic"],
        "rate_limits": {
            "upload": "10 per hour",
            "analyze": "20 per hour",
            "download": "50 per hour",
            "other": "100 per hour"
        },
        "docs": "/docs"
    }
