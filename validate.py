"""
Validation script to test AI suggestions with sample resumes.
"""
import json
from parser import parse_resume
from ai_helper import generate_suggestions, apply_improvements, analyze_resume_issues
from diff_tracker import generate_change_log
from pathlib import Path

def validate_sample_resume():
    """Validate AI suggestions on sample resume."""
    print("=" * 60)
    print("VALIDATING AI SUGGESTIONS")
    print("=" * 60)
    
    resume_path = Path("sample_resume.pdf")
    if not resume_path.exists():
        print("❌ sample_resume.pdf not found. Run create_sample.py first.")
        return
    
    # Parse resume
    print("\n1. Parsing resume...")
    parsed = parse_resume(resume_path)
    print(f"   ✓ Extracted {parsed['char_count']} characters")
    
    # Analyze issues
    print("\n2. Analyzing issues...")
    issues = analyze_resume_issues(parsed['normalized_text'])
    for issue in issues:
        severity_icon = "🔴" if issue['severity'] == 'high' else "🟡" if issue['severity'] == 'medium' else "🟢"
        print(f"   {severity_icon} {issue['type']}: {issue['explanation']}")
    
    # Generate suggestions
    print("\n3. Generating AI suggestions...")
    suggestions = generate_suggestions(parsed['normalized_text'])
    
    print("\n   Clarity Suggestion:")
    print(f"   {suggestions['clarity']['suggestion'][:100]}...")
    print(f"   Explanation: {suggestions['clarity']['explanation']}")
    
    print("\n   Impact Suggestion:")
    print(f"   {suggestions['impact']['suggestion'][:100]}...")
    print(f"   Explanation: {suggestions['impact']['explanation']}")
    
    print(f"\n   Keywords found: {', '.join(suggestions['keywords'][:5])}")
    
    print("\n   Recommendations:")
    for rec in suggestions['recommendations']:
        print(f"   • [{rec['priority'].upper()}] {rec['action']}")
        print(f"     Example: {rec['example']}")
    
    # Apply improvements
    print("\n4. Applying improvements...")
    improved = apply_improvements(parsed['normalized_text'], suggestions)
    
    # Generate change log
    print("\n5. Generating change log...")
    change_log = generate_change_log(parsed['normalized_text'], improved)
    
    print(f"\n   Total changes: {len(change_log)}")
    if change_log:
        first_change = change_log[0]
        print(f"\n   Example change:")
        print(f"   Type: {first_change['type']}")
        print(f"   Explanation: {first_change['explanation']}")
        if 'improvements' in first_change:
            for imp in first_change['improvements']:
                print(f"   • {imp['description']}")
    
    # Test with job description
    print("\n6. Testing with job description...")
    job_desc = "Looking for Senior Python Developer with AWS, FastAPI, and Docker experience"
    job_suggestions = generate_suggestions(parsed['normalized_text'], job_desc)
    
    if 'job_match' in job_suggestions:
        print(f"   ✓ Job-specific suggestions generated")
        print(f"   Action: {job_suggestions['job_match']['action']}")
        if job_suggestions['job_match']['missing_keywords']:
            print(f"   Missing keywords: {', '.join(job_suggestions['job_match']['missing_keywords'][:3])}")
    
    print("\n" + "=" * 60)
    print("✓ VALIDATION COMPLETE")
    print("=" * 60)
    
    # Save results
    results = {
        "issues": issues,
        "suggestions": suggestions,
        "change_log": change_log[:3]  # First 3 changes
    }
    
    with open("validation_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print("\nResults saved to validation_results.json")

if __name__ == "__main__":
    validate_sample_resume()
