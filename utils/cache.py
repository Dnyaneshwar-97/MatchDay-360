"""Caching utilities for MatchDay 360."""

from __future__ import annotations

import time
from collections import deque
from functools import wraps
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


class RateLimiter:
    """Simple timestamp-based rate limiter (token bucket style)."""

    def __init__(self, max_requests: int = 10, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._timestamps: deque[float] = deque()

    def acquire(self) -> None:
        """Block until a request slot is available."""
        now = time.time()
        while self._timestamps and now - self._timestamps[0] > self.window_seconds:
            self._timestamps.popleft()

        if len(self._timestamps) >= self.max_requests:
            sleep_time = self.window_seconds - (now - self._timestamps[0]) + 0.1
            if sleep_time > 0:
                time.sleep(sleep_time)
            self.acquire()
            return

        self._timestamps.append(time.time())

    def reset(self) -> None:
        """Clear all recorded timestamps."""
        self._timestamps.clear()


def rate_limited(limiter: RateLimiter | None = None) -> Callable[[F], F]:
    """Decorator to apply rate limiting before function execution."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if limiter:
                limiter.acquire()
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator
