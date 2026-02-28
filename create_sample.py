from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_sample_resume():
    """Create a sample resume PDF for testing."""
    filename = "sample_resume.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, "JOHN DOE")
    
    c.setFont("Helvetica", 10)
    c.drawString(100, 735, "Software Engineer | john.doe@email.com | (555) 123-4567")
    
    # Experience
    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, 700, "EXPERIENCE")
    
    c.setFont("Helvetica", 10)
    c.drawString(100, 680, "Senior Developer - Tech Company")
    c.drawString(100, 665, "Jan 2020 - Present")
    c.drawString(100, 645, "• I worked on developing web applications using Python and JavaScript")
    c.drawString(100, 630, "• My responsibilities included managing a team of 3 developers")
    c.drawString(100, 615, "• I implemented new features that improved performance")
    
    c.drawString(100, 585, "Junior Developer - StartUp Inc")
    c.drawString(100, 570, "Jun 2018 - Dec 2019")
    c.drawString(100, 550, "• I helped build REST APIs using FastAPI")
    c.drawString(100, 535, "• I worked with AWS services like EC2 and S3")
    
    # Skills
    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, 505, "SKILLS")
    
    c.setFont("Helvetica", 10)
    c.drawString(100, 485, "Languages: Python, JavaScript, Java")
    c.drawString(100, 470, "Frameworks: FastAPI, React, Node.js")
    c.drawString(100, 455, "Tools: Docker, Git, AWS")
    
    # Education
    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, 425, "EDUCATION")
    
    c.setFont("Helvetica", 10)
    c.drawString(100, 405, "Bachelor of Science in Computer Science")
    c.drawString(100, 390, "University Name, 2018")
    
    c.save()
    print(f"✓ Created {filename}")

if __name__ == "__main__":
    create_sample_resume()
