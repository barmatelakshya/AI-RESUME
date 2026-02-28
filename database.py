import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict

DB_PATH = Path("resume_improver.db")

def init_db():
    """Initialize database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            raw_text TEXT,
            normalized_text TEXT,
            char_count INTEGER,
            line_count INTEGER,
            improved_text TEXT,
            suggestions TEXT,
            diff TEXT,
            change_log TEXT,
            job_description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def save_job(job_id: str, data: Dict):
    """Save or update job data."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Convert complex objects to JSON
    suggestions = json.dumps(data.get('suggestions')) if data.get('suggestions') else None
    diff = json.dumps(data.get('diff')) if data.get('diff') else None
    change_log = json.dumps(data.get('change_log')) if data.get('change_log') else None
    
    cursor.execute("""
        INSERT OR REPLACE INTO jobs 
        (job_id, filename, file_path, raw_text, normalized_text, char_count, 
         line_count, improved_text, suggestions, diff, change_log, job_description, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        job_id,
        data.get('filename'),
        data.get('file_path'),
        data.get('raw_text'),
        data.get('text'),
        data.get('char_count'),
        data.get('line_count'),
        data.get('improved_text'),
        suggestions,
        diff,
        change_log,
        data.get('job_description'),
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()

def get_job(job_id: str) -> Optional[Dict]:
    """Retrieve job data by ID."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    # Convert row to dict and parse JSON fields
    data = dict(row)
    data['text'] = data.pop('normalized_text')
    
    if data['suggestions']:
        data['suggestions'] = json.loads(data['suggestions'])
    if data['diff']:
        data['diff'] = json.loads(data['diff'])
    if data['change_log']:
        data['change_log'] = json.loads(data['change_log'])
    
    return data

def update_job(job_id: str, updates: Dict):
    """Update specific fields of a job."""
    existing = get_job(job_id)
    if not existing:
        return False
    
    existing.update(updates)
    save_job(job_id, existing)
    return True

def list_jobs(limit: int = 10) -> list:
    """List recent jobs."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT job_id, filename, created_at, updated_at 
        FROM jobs 
        ORDER BY updated_at DESC 
        LIMIT ?
    """, (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def delete_job(job_id: str) -> bool:
    """Delete a job and its associated file."""
    job = get_job(job_id)
    if not job:
        return False
    
    # Delete file
    file_path = Path(job['file_path'])
    if file_path.exists():
        file_path.unlink()
    
    # Delete from database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM jobs WHERE job_id = ?", (job_id,))
    conn.commit()
    conn.close()
    
    return True

# Initialize database on import
init_db()
