import difflib
from typing import List, Dict

def generate_diff(original: str, improved: str) -> Dict:
    """Generate detailed diff with additions and removals."""
    original_lines = original.splitlines()
    improved_lines = improved.splitlines()
    
    # Generate unified diff
    unified_diff = list(difflib.unified_diff(
        original_lines,
        improved_lines,
        lineterm='',
        fromfile='original',
        tofile='improved'
    ))
    
    # Generate detailed change log
    changes = []
    differ = difflib.Differ()
    diff_result = list(differ.compare(original_lines, improved_lines))
    
    line_num = 0
    for item in diff_result:
        if item.startswith('- '):
            changes.append({
                "type": "removal",
                "line": line_num,
                "content": item[2:],
                "action": "deleted"
            })
        elif item.startswith('+ '):
            changes.append({
                "type": "addition",
                "line": line_num,
                "content": item[2:],
                "action": "added"
            })
            line_num += 1
        elif item.startswith('? '):
            # Character-level changes
            continue
        else:
            line_num += 1
    
    # Generate side-by-side comparison
    html_diff = difflib.HtmlDiff().make_table(
        original_lines,
        improved_lines,
        fromdesc='Original',
        todesc='Improved'
    )
    
    return {
        "unified_diff": unified_diff,
        "changes": changes,
        "summary": {
            "additions": len([c for c in changes if c["type"] == "addition"]),
            "removals": len([c for c in changes if c["type"] == "removal"]),
            "total_changes": len(changes)
        },
        "html_diff": html_diff
    }

def generate_change_log(original: str, improved: str) -> List[Dict]:
    """Generate JSON log of all changes with detailed explanations."""
    original_lines = original.splitlines()
    improved_lines = improved.splitlines()
    
    matcher = difflib.SequenceMatcher(None, original_lines, improved_lines)
    change_log = []
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'replace':
            orig_content = original_lines[i1:i2]
            new_content = improved_lines[j1:j2]
            
            # Analyze what changed
            explanation = analyze_change(orig_content, new_content)
            
            change_log.append({
                "type": "replace",
                "original_lines": list(range(i1 + 1, i2 + 1)),
                "original_content": orig_content,
                "improved_lines": list(range(j1 + 1, j2 + 1)),
                "improved_content": new_content,
                "explanation": explanation,
                "improvements": identify_improvements(orig_content, new_content)
            })
        elif tag == 'delete':
            change_log.append({
                "type": "delete",
                "original_lines": list(range(i1 + 1, i2 + 1)),
                "original_content": original_lines[i1:i2],
                "explanation": "Removed redundant or weak content",
                "reason": "Content did not add value or was repetitive"
            })
        elif tag == 'insert':
            change_log.append({
                "type": "insert",
                "improved_lines": list(range(j1 + 1, j2 + 1)),
                "improved_content": improved_lines[j1:j2],
                "explanation": "Added for better impact and clarity",
                "reason": "Enhanced professional presentation"
            })
    
    return change_log

def analyze_change(original: list, improved: list) -> str:
    """Analyze what type of change was made."""
    orig_text = ' '.join(original).lower()
    new_text = ' '.join(improved).lower()
    
    changes = []
    
    # Check for pronoun removal
    if any(p in orig_text for p in ['i ', 'my ', 'me ']):
        if not any(p in new_text for p in ['i ', 'my ', 'me ']):
            changes.append("removed personal pronouns")
    
    # Check for action verb improvement
    weak_verbs = ['worked', 'helped', 'responsible', 'duties']
    strong_verbs = ['led', 'developed', 'managed', 'achieved', 'implemented']
    
    if any(w in orig_text for w in weak_verbs):
        if any(s in new_text for s in strong_verbs):
            changes.append("replaced weak verbs with strong action verbs")
    
    # Check for conciseness
    if len(orig_text) > len(new_text) * 1.2:
        changes.append("made more concise")
    
    if not changes:
        changes.append("improved clarity and professional tone")
    
    return ", ".join(changes).capitalize()

def identify_improvements(original: list, improved: list) -> list:
    """Identify specific improvements made."""
    improvements = []
    
    orig_text = ' '.join(original).lower()
    new_text = ' '.join(improved).lower()
    
    if 'i ' in orig_text and 'i ' not in new_text:
        improvements.append({
            "type": "pronoun_removal",
            "description": "Removed first-person pronouns for professional tone"
        })
    
    if any(w in orig_text for w in ['worked', 'helped']) and any(w in new_text for w in ['led', 'developed']):
        improvements.append({
            "type": "action_verbs",
            "description": "Used stronger action verbs to demonstrate impact"
        })
    
    if len(orig_text.split()) > len(new_text.split()) + 3:
        improvements.append({
            "type": "conciseness",
            "description": "Reduced wordiness while maintaining key information"
        })
    
    return improvements if improvements else [{"type": "general", "description": "Enhanced professional presentation"}]
