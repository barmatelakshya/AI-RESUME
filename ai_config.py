import os
from typing import Optional
from enum import Enum

class AIProvider(str, Enum):
    FLAN_T5 = "flan-t5"
    OPENAI = "openai"
    CLAUDE = "claude"

# Configuration
AI_PROVIDER = os.getenv("AI_PROVIDER", "flan-t5")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

def get_ai_provider():
    """Get configured AI provider."""
    return AI_PROVIDER

def get_openai_client():
    """Get OpenAI client if configured."""
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not set")
    
    try:
        from openai import OpenAI
        return OpenAI(api_key=OPENAI_API_KEY)
    except ImportError:
        raise ImportError("Install openai: pip install openai")

def get_bedrock_client():
    """Get AWS Bedrock client if configured."""
    try:
        import boto3
        return boto3.client('bedrock-runtime', region_name=AWS_REGION)
    except ImportError:
        raise ImportError("Install boto3: pip install boto3")
