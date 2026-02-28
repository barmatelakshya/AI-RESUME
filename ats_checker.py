"""
ATS (Applicant Tracking System) Compatibility Checker
"""
import re
from typing import Dict, List

def calculate_ats_score(text: str, job_description: str = None) -> Dict:
    """Calculate ATS compatibility score and provide recommendations."""
    
    score = 100
    issues = []
    recommendations = []
    checks = {}
    
    # 1. Check for standard section headers (10 points)
    standard_sections = ['experience', 'education', 'skills', 'summary']
    found_sections = []
    text_lower = text.lower()
    
    for section in standard_sections:
        if section in text_lower:
            found_sections.append(section)
    
    section_score = (len(found_sections) / len(standard_sections)) * 10
    if section_score < 10:
        score -= (10 - section_score)
        issues.append("Missing standard sections")
        recommendations.append("Add standard sections: Experience, Education, Skills, Summary")
    
    checks['standard_sections'] = {
        'score': section_score,
        'found': found_sections,
        'status': 'pass' if section_score >= 7 else 'warning'
    }
    
    # 2. Check for special characters (10 points)
    special_chars = ['|', '•', '→', '★', '◆', '▪']
    special_count = sum(text.count(char) for char in special_chars)
    
    if special_count > 5:
        score -= 10
        issues.append(f"Contains {special_count} special characters that may confuse ATS")
        recommendations.append("Replace special characters with standard bullets (-) or asterisks (*)")
    
    checks['special_characters'] = {
        'score': 10 if special_count <= 5 else 0,
        'count': special_count,
        'status': 'pass' if special_count <= 5 else 'fail'
    }
    
    # 3. Check for tables/columns (10 points)
    # Detect potential table structures (multiple tabs or excessive spacing)
    tab_count = text.count('\t')
    if tab_count > 10:
        score -= 10
        issues.append("May contain tables or columns")
        recommendations.append("Use simple single-column layout for better ATS parsing")
    
    checks['layout'] = {
        'score': 10 if tab_count <= 10 else 0,
        'status': 'pass' if tab_count <= 10 else 'warning'
    }
    
    # 4. Check for contact information (10 points)
    contact_patterns = {
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
    }
    
    contact_found = []
    for contact_type, pattern in contact_patterns.items():
        if re.search(pattern, text):
            contact_found.append(contact_type)
    
    contact_score = (len(contact_found) / len(contact_patterns)) * 10
    if contact_score < 10:
        score -= (10 - contact_score)
        issues.append("Missing contact information")
        recommendations.append("Include email and phone number at the top")
    
    checks['contact_info'] = {
        'score': contact_score,
        'found': contact_found,
        'status': 'pass' if contact_score >= 5 else 'warning'
    }
    
    # 5. Check for keywords (20 points)
    if job_description:
        keyword_score = check_keyword_match(text, job_description)
        score = score * (keyword_score / 100)
        
        if keyword_score < 60:
            issues.append(f"Low keyword match: {keyword_score}%")
            recommendations.append("Add more relevant keywords from job description")
        
        checks['keyword_match'] = {
            'score': keyword_score,
            'status': 'pass' if keyword_score >= 60 else 'warning'
        }
    
    # 6. Check for action verbs (15 points)
    action_verbs = [
        'led', 'managed', 'developed', 'created', 'implemented', 'designed',
        'built', 'achieved', 'improved', 'increased', 'reduced', 'launched'
    ]
    
    found_verbs = [verb for verb in action_verbs if verb in text_lower]
    verb_score = min((len(found_verbs) / 5) * 15, 15)
    
    if verb_score < 10:
        score -= (15 - verb_score)
        issues.append("Few action verbs found")
        recommendations.append("Use strong action verbs: Led, Developed, Managed, Achieved")
    
    checks['action_verbs'] = {
        'score': verb_score,
        'found': len(found_verbs),
        'status': 'pass' if verb_score >= 10 else 'warning'
    }
    
    # 7. Check for quantifiable achievements (15 points)
    numbers = re.findall(r'\d+%|\$\d+|\d+\+', text)
    metrics_score = min((len(numbers) / 3) * 15, 15)
    
    if metrics_score < 10:
        score -= (15 - metrics_score)
        issues.append("Few quantifiable achievements")
        recommendations.append("Add metrics: percentages, dollar amounts, team sizes")
    
    checks['metrics'] = {
        'score': metrics_score,
        'found': len(numbers),
        'status': 'pass' if metrics_score >= 10 else 'warning'
    }
    
    # 8. Check file format compatibility (10 points)
    # This is always pass since we're generating compatible formats
    checks['file_format'] = {
        'score': 10,
        'status': 'pass',
        'note': 'PDF and DOCX formats are ATS-compatible'
    }
    
    # Final score
    score = max(0, min(100, score))
    
    # Overall rating
    if score >= 80:
        rating = "Excellent"
        color = "green"
    elif score >= 60:
        rating = "Good"
        color = "blue"
    elif score >= 40:
        rating = "Fair"
        color = "orange"
    else:
        rating = "Needs Improvement"
        color = "red"
    
    return {
        'score': round(score, 1),
        'rating': rating,
        'color': color,
        'issues': issues,
        'recommendations': recommendations,
        'checks': checks,
        'summary': {
            'total_checks': len(checks),
            'passed': sum(1 for c in checks.values() if c.get('status') == 'pass'),
            'warnings': sum(1 for c in checks.values() if c.get('status') == 'warning'),
            'failed': sum(1 for c in checks.values() if c.get('status') == 'fail')
        }
    }

def check_keyword_match(resume_text: str, job_description: str) -> float:
    """Calculate keyword match percentage between resume and job description."""
    
    # Extract important keywords from job description
    job_lower = job_description.lower()
    resume_lower = resume_text.lower()
    
    # Common technical skills and keywords
    keywords = []
    
    # Extract words that appear in job description
    job_words = set(re.findall(r'\b[a-z]{3,}\b', job_lower))
    
    # Filter out common words
    common_words = {
        'the', 'and', 'for', 'with', 'this', 'that', 'from', 'have',
        'will', 'are', 'you', 'your', 'our', 'can', 'all', 'about'
    }
    
    keywords = [word for word in job_words if word not in common_words]
    
    if not keywords:
        return 100
    
    # Count matches
    matches = sum(1 for keyword in keywords if keyword in resume_lower)
    
    match_percentage = (matches / len(keywords)) * 100
    return round(match_percentage, 1)

def get_ats_tips() -> List[str]:
    """Get general ATS optimization tips."""
    return [
        "Use standard section headers (Experience, Education, Skills)",
        "Avoid tables, text boxes, and multi-column layouts",
        "Use standard fonts (Arial, Calibri, Times New Roman)",
        "Include relevant keywords from job description",
        "Use standard bullet points (-, *, •)",
        "Save as PDF or DOCX format",
        "Include contact information at the top",
        "Use action verbs to start bullet points",
        "Add quantifiable achievements with numbers",
        "Keep formatting simple and clean"
    ]
