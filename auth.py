"""
Simple API key authentication
"""
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
import secrets
import hashlib
from datetime import datetime
from typing import Optional, Dict
import json
from pathlib import Path

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# API keys storage file
API_KEYS_FILE = Path("api_keys.json")

class APIKeyManager:
    """Manage API keys."""
    
    def __init__(self):
        self.keys: Dict[str, dict] = {}
        self.load_keys()
    
    def load_keys(self):
        """Load API keys from file."""
        if API_KEYS_FILE.exists():
            with open(API_KEYS_FILE, 'r') as f:
                self.keys = json.load(f)
    
    def save_keys(self):
        """Save API keys to file."""
        with open(API_KEYS_FILE, 'w') as f:
            json.dump(self.keys, f, indent=2)
    
    def generate_key(self, name: str, email: str) -> str:
        """Generate a new API key."""
        # Generate random key
        key = f"rai_{secrets.token_urlsafe(32)}"
        
        # Hash for storage
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        
        # Store key info
        self.keys[key_hash] = {
            "name": name,
            "email": email,
            "created_at": datetime.now().isoformat(),
            "last_used": None,
            "request_count": 0,
            "active": True
        }
        
        self.save_keys()
        return key
    
    def validate_key(self, key: str) -> Optional[dict]:
        """Validate API key and return user info."""
        if not key:
            return None
        
        # Hash the provided key
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        
        # Check if key exists and is active
        if key_hash in self.keys:
            key_info = self.keys[key_hash]
            if key_info.get("active", True):
                # Update usage stats
                key_info["last_used"] = datetime.now().isoformat()
                key_info["request_count"] = key_info.get("request_count", 0) + 1
                self.save_keys()
                return key_info
        
        return None
    
    def revoke_key(self, key: str) -> bool:
        """Revoke an API key."""
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        if key_hash in self.keys:
            self.keys[key_hash]["active"] = False
            self.save_keys()
            return True
        return False
    
    def list_keys(self) -> list:
        """List all API keys (without showing actual keys)."""
        return [
            {
                "hash": key_hash[:16] + "...",
                "name": info["name"],
                "email": info["email"],
                "created_at": info["created_at"],
                "last_used": info.get("last_used"),
                "request_count": info.get("request_count", 0),
                "active": info.get("active", True)
            }
            for key_hash, info in self.keys.items()
        ]

# Global API key manager
api_key_manager = APIKeyManager()

async def get_api_key(api_key: str = Security(api_key_header)) -> dict:
    """
    Validate API key from request header.
    
    Raises HTTPException if invalid or missing.
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "Missing API key",
                "message": "Please provide an API key in the X-API-Key header",
                "how_to_get": "Contact admin or use /auth/register endpoint"
            }
        )
    
    user_info = api_key_manager.validate_key(api_key)
    
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "Invalid API key",
                "message": "The provided API key is invalid or has been revoked"
            }
        )
    
    return user_info

async def get_optional_api_key(api_key: str = Security(api_key_header)) -> Optional[dict]:
    """
    Validate API key but don't require it.
    Returns None if no key provided.
    """
    if not api_key:
        return None
    
    return api_key_manager.validate_key(api_key)
