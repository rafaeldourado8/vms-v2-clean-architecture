"""Tests for rate limiter."""
import pytest
from time import sleep
from src.core.infrastructure.rate_limiter import RateLimiter


def test_rate_limiter_allows_requests():
    """Test rate limiter allows requests within limit."""
    limiter = RateLimiter(max_requests=5, window_seconds=60)
    
    for _ in range(5):
        assert limiter.is_allowed("client-1")


def test_rate_limiter_blocks_excess_requests():
    """Test rate limiter blocks requests over limit."""
    limiter = RateLimiter(max_requests=3, window_seconds=60)
    
    assert limiter.is_allowed("client-1")
    assert limiter.is_allowed("client-1")
    assert limiter.is_allowed("client-1")
    assert not limiter.is_allowed("client-1")


def test_rate_limiter_per_client():
    """Test rate limiter tracks per client."""
    limiter = RateLimiter(max_requests=2, window_seconds=60)
    
    assert limiter.is_allowed("client-1")
    assert limiter.is_allowed("client-1")
    assert not limiter.is_allowed("client-1")
    
    # Different client should be allowed
    assert limiter.is_allowed("client-2")
    assert limiter.is_allowed("client-2")


def test_get_remaining():
    """Test getting remaining requests."""
    limiter = RateLimiter(max_requests=5, window_seconds=60)
    
    assert limiter.get_remaining("client-1") == 5
    
    limiter.is_allowed("client-1")
    assert limiter.get_remaining("client-1") == 4
    
    limiter.is_allowed("client-1")
    assert limiter.get_remaining("client-1") == 3
