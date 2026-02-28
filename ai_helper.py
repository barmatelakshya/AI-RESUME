from transformers import pipeline
from ai_config import get_ai_provider, get_openai_client, get_bedrock_client
import json
import os

generator = None

def get_generator():
    """Lazy load the text generation model."""
    global generator
    if generator is None:
        # Use smaller, faster model
        generator = pipeline("text-generation", model="google/flan-t5-small", max_length=100)
    return generator

def generate_text(prompt: str, max_length: int = 150) -> str:
    """Generate text using configured AI provider."""
    provider = get_ai_provider()
    
    if provider == "openai":
        try:
            return generate_with_openai(prompt, max_length)
        except Exception as e:
            print(f"OpenAI error, falling back to simple: {e}")
            return generate_simple(prompt)
    elif provider == "claude":
        try:
            return generate_with_claude(prompt, max_length)
        except Exception as e:
            print(f"Claude error, falling back to simple: {e}")
            return generate_simple(prompt)
    else:
        # Default: fast rule-based (no model loading)
        return generate_simple(prompt)

def generate_with_openai(prompt: str, max_tokens: int = 150) -> str:
    """Generate text using OpenAI GPT."""
    client = get_openai_client()
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a professional resume writer. Provide concise, impactful improvements."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=max_tokens,
        temperature=0.7
    )
    
    return response.choices[0].message.content

def generate_with_claude(prompt: str, max_tokens: int = 150) -> str:
    """Generate text using AWS Bedrock Claude."""
    client = get_bedrock_client()
    
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "user",
                "content": f"You are a professional resume writer. {prompt}"
            }
        ],
        "temperature": 0.7
    })
    
    response = client.invoke_model(
        modelId="anthropic.claude-3-haiku-20240307-v1:0",
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['content'][0]['text']

def generate_simple(prompt: str) -> str:
    """Simple rule-based text improvement (fast fallback)."""
    # Extract the text to improve from prompt
    if "Text:" in prompt:
        text = prompt.split("Text:")[-1].strip()
    elif ":\n" in prompt:
        text = prompt.split(":\n")[-1].strip()
    else:
        text = prompt
    
    # Apply simple improvements
    improved = text
    
    # Remove personal pronouns
    improved = improved.replace("I ", "").replace("My ", "").replace("I'm ", "")
    improved = improved.replace("i ", "").replace("my ", "")
    
    # Replace weak verbs with strong ones
    replacements = {
        "worked on": "developed",
        "helped with": "contributed to",
        "responsible for": "managed",
        "was in charge of": "led",
        "did": "executed",
        "made": "created"
    }
    
    for old, new in replacements.items():
        improved = improved.replace(old, new)
    
    # Capitalize first letter
    if improved and improved[0].islower():
        improved = improved[0].upper() + improved[1:]
    
    return improved.strip()

def generate_suggestions(text: str, job_description: str = None) -> dict:
    """Generate AI suggestions with structured explanations."""
    text_sample = text[:400]
    
    # Check if using AI or simple mode
    provider = get_ai_provider()
    
    if provider in ["openai", "claude"]:
        # Use AI models
        clarity_prompt = f"Rewrite this resume text to be clear, concise, and professional. Remove personal pronouns:\n{text_sample}"
        impact_prompt = f"Rewrite this resume text using strong action verbs and quantifiable achievements:\n{text_sample}"
        
        clarity_result = generate_text(clarity_prompt, 150)
        impact_result = generate_text(impact_prompt, 150)
    else:
        # Use fast rule-based improvements
        clarity_result = generate_simple(f"Make clearer: {text_sample}")
        impact_result = generate_simple(f"Add impact: {text_sample}")
    
    # Analyze issues in original text
    issues = analyze_resume_issues(text)
    
    suggestions = {
        "clarity": {
            "suggestion": clarity_result,
            "explanation": "Improved clarity by removing redundant words and personal pronouns"
        },
        "impact": {
            "suggestion": impact_result,
            "explanation": "Enhanced impact using action verbs and achievement-focused language"
        },
        "issues_found": issues,
        "keywords": extract_keywords(text),
        "recommendations": generate_recommendations(issues)
    }
    
    # Add job-specific suggestions if job description provided
    if job_description:
        if provider in ["openai", "claude"]:
            job_prompt = f"Rewrite this resume to match these job requirements:\nJob: {job_description[:200]}\nResume: {text_sample[:200]}"
            job_result = generate_text(job_prompt, 150)
        else:
            job_result = generate_simple(f"Tailor for job: {text_sample[:200]}")
        
        missing = find_missing_keywords(text, job_description)
        
        suggestions["job_match"] = {
            "suggestion": job_result,
            "explanation": f"Tailored content to emphasize relevant skills for the target role",
            "missing_keywords": missing,
            "action": f"Consider adding: {', '.join(missing[:3])}" if missing else "Good keyword coverage"
        }
    
    return suggestions

def analyze_resume_issues(text: str) -> list:
    """Identify common resume issues."""
    issues = []
    text_lower = text.lower()
    
    # Check for personal pronouns
    pronouns = ["i ", "my ", "me ", "we ", "our "]
    pronoun_count = sum(text_lower.count(p) for p in pronouns)
    if pronoun_count > 0:
        issues.append({
            "type": "personal_pronouns",
            "severity": "high",
            "count": pronoun_count,
            "explanation": "Resume contains personal pronouns (I, my, me). Use action verbs instead."
        })
    
    # Check for weak verbs
    weak_verbs = ["worked on", "helped with", "responsible for", "duties included"]
    weak_count = sum(text_lower.count(v) for v in weak_verbs)
    if weak_count > 0:
        issues.append({
            "type": "weak_verbs",
            "severity": "medium",
            "count": weak_count,
            "explanation": "Use strong action verbs like Led, Developed, Managed, Achieved."
        })
    
    # Check for missing metrics
    has_numbers = any(char.isdigit() for char in text)
    if not has_numbers:
        issues.append({
            "type": "missing_metrics",
            "severity": "medium",
            "explanation": "Add quantifiable achievements (e.g., 'Increased performance by 30%')."
        })
    
    # Check length
    word_count = len(text.split())
    if word_count < 100:
        issues.append({
            "type": "too_short",
            "severity": "low",
            "explanation": "Resume appears brief. Add more details about achievements."
        })
    
    return issues

def generate_recommendations(issues: list) -> list:
    """Generate actionable recommendations based on issues."""
    recommendations = []
    
    for issue in issues:
        if issue["type"] == "personal_pronouns":
            recommendations.append({
                "priority": "high",
                "action": "Remove personal pronouns",
                "example": "Change 'I developed' to 'Developed'"
            })
        elif issue["type"] == "weak_verbs":
            recommendations.append({
                "priority": "high",
                "action": "Use strong action verbs",
                "example": "Change 'Worked on' to 'Led development of' or 'Architected'"
            })
        elif issue["type"] == "missing_metrics":
            recommendations.append({
                "priority": "medium",
                "action": "Add quantifiable results",
                "example": "Add metrics like '30% improvement', 'Managed team of 5'"
            })
    
    return recommendations

def apply_improvements(original: str, suggestions: dict, job_description: str = None) -> str:
    """Apply AI suggestions with structured improvements."""
    provider = get_ai_provider()
    lines = original.split('\n')
    improved_lines = []
    
    for line in lines:
        if len(line.strip()) > 15:
            if provider in ["openai", "claude"]:
                # Use AI models
                if job_description:
                    prompt = f"Rewrite professionally using action verbs, remove pronouns, add impact. Job context: {job_description[:80]}\nText: {line}"
                else:
                    prompt = f"Rewrite professionally: remove 'I/my/me', use strong action verbs, be concise:\n{line}"
                result = generate_text(prompt, 80)
                improved_lines.append(result if result else line)
            else:
                # Use fast rule-based improvements
                improved = generate_simple(line)
                improved_lines.append(improved if improved else line)
        else:
            improved_lines.append(line)
    
    return '\n'.join(improved_lines)

def extract_keywords(text: str) -> list:
    """Extract key skills and technologies from resume."""
    common_skills = [
        "Python", "JavaScript", "Java", "AWS", "Docker", "Kubernetes",
        "FastAPI", "React", "Node.js", "SQL", "MongoDB", "Git",
        "Machine Learning", "AI", "Data Analysis", "Leadership",
        "Agile", "CI/CD", "REST API", "Microservices"
    ]
    
    text_lower = text.lower()
    found = [skill for skill in common_skills if skill.lower() in text_lower]
    return found[:10]

def find_missing_keywords(resume_text: str, job_description: str) -> list:
    """Find keywords in job description missing from resume."""
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()
    
    common_skills = [
        "Python", "JavaScript", "Java", "AWS", "Docker", "Kubernetes",
        "FastAPI", "React", "Node.js", "SQL", "MongoDB", "Git",
        "Machine Learning", "AI", "Data Analysis", "Leadership",
        "Agile", "CI/CD", "REST API", "Microservices", "TensorFlow",
        "PyTorch", "Terraform", "Jenkins", "GraphQL"
    ]
    
    missing = [
        skill for skill in common_skills 
        if skill.lower() in job_lower and skill.lower() not in resume_lower
    ]
    return missing[:5]
