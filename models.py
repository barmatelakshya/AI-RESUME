from pydantic import BaseModel
from typing import Optional
from enum import Enum

class AnalyzeRequest(BaseModel):
    job_description: Optional[str] = None

class ResumeTemplate(str, Enum):
    PROFESSIONAL = "professional"
    MODERN = "modern"
    MINIMAL = "minimal"
    BASIC = "basic"
