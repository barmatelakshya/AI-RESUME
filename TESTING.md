# Testing Guide

## Start the Server

```bash
cd resume-improver
./run.sh
```

Or manually:
```bash
cd resume-improver
source venv/bin/activate
uvicorn main:app --reload
```

## Access Swagger UI

Open in browser: **http://localhost:8000/docs**

## Test Workflow

### 1. Upload Resume
- Go to `POST /upload_resume`
- Click **"Try it out"**
- Click **"Choose File"** and select a PDF or DOCX resume
- Click **"Execute"**
- Copy the `job_id` from the response

**Example Response:**
```json
{
  "job_id": "abc-123-def",
  "filename": "resume.pdf",
  "text": "John Doe\nSoftware Engineer...",
  "char_count": 1234,
  "line_count": 45
}
```

### 2. Get Suggestions & Improvements
- Go to `POST /suggest_changes/{job_id}`
- Click **"Try it out"**
- Paste the `job_id` in the path parameter
- (Optional) Add job description in request body:
```json
{
  "job_description": "Looking for Python developer with AWS experience"
}
```
- Click **"Execute"**

**Example Response:**
```json
{
  "suggestions": {
    "clarity": {...},
    "impact": {...},
    "issues_found": [...],
    "recommendations": [...]
  },
  "diff": {
    "changes": [...],
    "summary": {"additions": 3, "removals": 2, "total_changes": 5}
  },
  "change_log": [...],
  "improved_text": "..."
}
```

### 3. Download Improved Resume
- Go to `GET /download/{job_id}/{format}`
- Click **"Try it out"**
- Paste the `job_id`
- Choose format: `pdf`, `docx`, or `txt`
- Click **"Execute"**
- Click **"Download file"** button

## Quick Test

Run the test guide:
```bash
python test_api.py
```

## Endpoints

- `GET /` - API info
- `POST /upload_resume` - Upload and parse resume
- `POST /suggest_changes/{job_id}` - Get AI suggestions + diff + change log
- `GET /download/{job_id}/{format}` - Download improved resume (pdf/docx/txt)
- `GET /docs` - Swagger UI
- `GET /redoc` - ReDoc UI
