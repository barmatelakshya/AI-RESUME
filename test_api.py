import requests
import json

BASE_URL = "http://localhost:8000"

def test_upload():
    """Test resume upload endpoint."""
    print("Testing /upload_resume...")
    
    # Create a sample text file to test
    with open("sample_resume.txt", "w") as f:
        f.write("""John Doe
Software Engineer

EXPERIENCE
I worked at Tech Company from 2020-2023.
My responsibilities included developing web applications.
I used Python and JavaScript.

SKILLS
Python, JavaScript, AWS, Docker
""")
    
    # Note: For actual testing, use a PDF or DOCX file
    print("⚠️  Create a sample PDF/DOCX resume to test upload")
    print("   The API only accepts .pdf and .docx files\n")

def test_suggest_changes():
    """Test suggest changes endpoint."""
    print("Testing /suggest_changes/{job_id}...")
    print("   First upload a resume to get a job_id\n")

def main():
    print("=" * 50)
    print("Resume Improver API - Test Guide")
    print("=" * 50)
    print()
    
    print("1. Start the server:")
    print("   cd resume-improver")
    print("   ./run.sh")
    print()
    
    print("2. Open Swagger UI:")
    print("   http://localhost:8000/docs")
    print()
    
    print("3. Test workflow:")
    print("   a) POST /upload_resume")
    print("      - Click 'Try it out'")
    print("      - Upload a PDF/DOCX resume")
    print("      - Copy the 'job_id' from response")
    print()
    print("   b) POST /suggest_changes/{job_id}")
    print("      - Click 'Try it out'")
    print("      - Paste the job_id")
    print("      - (Optional) Add job_description in request body")
    print("      - Execute to see suggestions, diff, and change log")
    print()
    
    print("4. Response includes:")
    print("   - AI suggestions (clarity + impact)")
    print("   - Diff with additions/removals")
    print("   - Change log with explanations")
    print("   - Improved resume text")
    print()
    
    print("=" * 50)

if __name__ == "__main__":
    main()
