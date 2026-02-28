"""
Rate limiting middleware
"""
from fastapi import Request, HTTPException
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, Tuple
import time

class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self):
        # Store: {ip: [(timestamp, count)]}
        self.requests: Dict[str, list] = defaultdict(list)
        self.cleanup_interval = 60  # Clean up old entries every 60 seconds
        self.last_cleanup = time.time()
    
    def _cleanup_old_requests(self):
        """Remove old request records."""
        current_time = time.time()
        if current_time - self.last_cleanup > self.cleanup_interval:
            cutoff = datetime.now() - timedelta(hours=1)
            for ip in list(self.requests.keys()):
                self.requests[ip] = [
                    (ts, count) for ts, count in self.requests[ip]
                    if ts > cutoff
                ]
                if not self.requests[ip]:
                    del self.requests[ip]
            self.last_cleanup = current_time
    
    def check_rate_limit(
        self, 
        ip: str, 
        max_requests: int, 
        window_seconds: int
    ) -> Tuple[bool, int, int]:
        """
        Check if request is within rate limit.
        
        Returns:
            (allowed, remaining, reset_seconds)
        """
        self._cleanup_old_requests()
        
        now = datetime.now()
        window_start = now - timedelta(seconds=window_seconds)
        
        # Get requests in current window
        recent_requests = [
            (ts, count) for ts, count in self.requests[ip]
            if ts > window_start
        ]
        
        # Count total requests
        total_requests = sum(count for _, count in recent_requests)
        
        if total_requests >= max_requests:
            # Calculate reset time
            oldest_request = min(ts for ts, _ in recent_requests)
            reset_seconds = int((oldest_request + timedelta(seconds=window_seconds) - now).total_seconds())
            return False, 0, max(reset_seconds, 0)
        
        # Add current request
        self.requests[ip].append((now, 1))
        remaining = max_requests - total_requests - 1
        
        return True, remaining, window_seconds

# Global rate limiter instance
rate_limiter = RateLimiter()

# Rate limit configurations
RATE_LIMITS = {
    "upload": {"max_requests": 10, "window_seconds": 3600},  # 10 uploads per hour
    "analyze": {"max_requests": 20, "window_seconds": 3600},  # 20 analyses per hour
    "download": {"max_requests": 50, "window_seconds": 3600},  # 50 downloads per hour
    "default": {"max_requests": 100, "window_seconds": 3600},  # 100 requests per hour
}

def get_client_ip(request: Request) -> str:
    """Get client IP address."""
    # Check for forwarded IP (behind proxy)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    
    # Check for real IP
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip
    
    # Fallback to direct connection
    return request.client.host if request.client else "unknown"

def check_rate_limit(request: Request, limit_type: str = "default"):
    """
    Check rate limit for request.
    
    Raises HTTPException if limit exceeded.
    """
    ip = get_client_ip(request)
    config = RATE_LIMITS.get(limit_type, RATE_LIMITS["default"])
    
    allowed, remaining, reset = rate_limiter.check_rate_limit(
        ip,
        config["max_requests"],
        config["window_seconds"]
    )
    
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail={
                "error": "Rate limit exceeded",
                "message": f"Too many requests. Please try again in {reset} seconds.",
                "retry_after": reset,
                "limit": config["max_requests"],
                "window": f"{config['window_seconds']} seconds"
            }
        )
    
    # Add rate limit headers to response (will be added in endpoint)
    return {
        "X-RateLimit-Limit": config["max_requests"],
        "X-RateLimit-Remaining": remaining,
        "X-RateLimit-Reset": reset
    }
