"""Rate limiting for VMS v2."""
from datetime import datetime, timedelta
from typing import Dict


class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: Dict[str, list[datetime]] = {}
    
    def is_allowed(self, key: str) -> bool:
        """Check if request is allowed."""
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)
        
        if key not in self._requests:
            self._requests[key] = []
        
        # Remove old requests
        self._requests[key] = [
            req_time for req_time in self._requests[key]
            if req_time > window_start
        ]
        
        # Check limit
        if len(self._requests[key]) >= self.max_requests:
            return False
        
        # Add current request
        self._requests[key].append(now)
        return True
    
    def get_remaining(self, key: str) -> int:
        """Get remaining requests."""
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)
        
        if key not in self._requests:
            return self.max_requests
        
        recent_requests = [
            req_time for req_time in self._requests[key]
            if req_time > window_start
        ]
        
        return max(0, self.max_requests - len(recent_requests))


# Global rate limiter instances
api_rate_limiter = RateLimiter(max_requests=100, window_seconds=60)
auth_rate_limiter = RateLimiter(max_requests=5, window_seconds=60)
