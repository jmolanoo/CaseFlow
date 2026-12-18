import time
from collections import defaultdict, deque
from threading import Lock
from fastapi import HTTPException, Request, status
from app.config import settings

_buckets: dict[str, deque[float]] = defaultdict(deque)
_lock = Lock()


def clear_rate_limits() -> None:
    with _lock:
        _buckets.clear()


def rate_limit(max_requests: int, window_seconds: int):
    """Lightweight sliding-window per-IP/path rate limiter dependency."""

    async def _limiter(request: Request) -> None:
        if not settings.RATE_LIMIT_ENABLED:
            return

        client_ip = request.client.host if request.client else "unknown"
        key = f"{request.url.path}:{client_ip}"
        now = time.monotonic()
        cutoff = now - window_seconds

        with _lock:
            q = _buckets[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Demasiadas solicitudes consecutivas. Intenta nuevamente en unos segundos.",
                )
            q.append(now)

    return _limiter
