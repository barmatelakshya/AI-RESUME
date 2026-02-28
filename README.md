# Resume Improver

AI-powered resume improvement tool with text extraction and change tracking.

## Features

- Upload PDF/DOCX resumes
- AI-powered suggestions (clarity, impact, job matching)
- Change tracking with detailed explanations
- Download improved resumes (PDF/DOCX/TXT)
- Persistent storage with SQLite
- Multiple AI providers (FLAN-T5, OpenAI GPT, AWS Claude)

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Configuration

### AI Provider (Optional)

Default uses FLAN-T5 (free, local). For better quality:

**OpenAI GPT:**
```bash
export OPENAI_API_KEY="sk-..."
export AI_PROVIDER="openai"
```

**AWS Claude:**
```bash
export AI_PROVIDER="claude"
export AWS_REGION="us-east-1"
```

See [AI_MODELS.md](AI_MODELS.md) for details.

## Run

```bash
uvicorn main:app --reload
```

API docs: http://localhost:8000/docs

## API Endpoints

- `POST /upload_resume` - Upload resume
- `POST /suggest_changes/{job_id}` - Get AI improvements
- `GET /download/{job_id}/{format}` - Download (pdf/docx/txt)
- `GET /jobs` - List recent jobs
- `GET /job/{job_id}` - Get job details
- `DELETE /job/{job_id}` - Delete job

## Quick Test

```bash
python create_sample.py  # Create sample resume
./run.sh                 # Start server
```

Visit http://localhost:8000/docs
