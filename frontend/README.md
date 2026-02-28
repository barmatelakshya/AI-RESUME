# Frontend UI

A simple, single-file web interface for the Resume Improver API.

## Features

- 📁 Drag & drop file upload
- 📝 Optional job description input
- 🔍 Real-time AI analysis
- 📊 Visual issue detection
- 💡 Structured suggestions
- 📥 Download improved resume (PDF/DOCX/TXT)
- 🔄 Change tracking visualization

## Quick Start

### Option 1: Start Everything
```bash
./start_all.sh
```
- Backend: http://localhost:8000
- Frontend: http://localhost:8001

### Option 2: Manual Start

**Backend:**
```bash
source venv/bin/activate
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
python3 -m http.server 8001
```

Then open: http://localhost:8001

## Usage

1. **Upload Resume**
   - Drag & drop or click to browse
   - Supports PDF and DOCX

2. **Add Job Description (Optional)**
   - Paste job posting for tailored suggestions

3. **Analyze**
   - Click "Analyze & Improve"
   - Wait for AI processing

4. **Review Results**
   - Issues found
   - AI suggestions
   - Improved text
   - Changes made

5. **Download**
   - Choose format: PDF, DOCX, or TXT

## Technology

- Pure HTML/CSS/JavaScript (no build tools)
- Fetch API for backend communication
- Responsive design
- Modern UI with animations

## Customization

Edit `frontend/index.html` to customize:
- Colors and styling (CSS section)
- API endpoint (change `API_URL`)
- Layout and components
