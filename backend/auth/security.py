from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from threading import Lock
import time
import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from config import config
from database.db import get_db
from database.models import User

bearer = HTTPBearer()

LOGIN_MAX_ATTEMPTS = 5
LOGIN_WINDOW_SECONDS = 60
_login_attempts: dict[str, deque[float]] = defaultdict(deque)
_rate_lock = Lock()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_token(user_id: int) -> str:
    payload = {"sub": str(user_id), "exp": datetime.now(timezone.utc) + timedelta(hours=8)}
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)) -> User:
    try:
        payload = jwt.decode(cred.credentials, config.JWT_SECRET, algorithms=["HS256"])
        user = db.get(User, int(payload["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        user = None
    if not user:
        raise HTTPException(401, "Invalid or expired token")
    return user


def require_admin(user: User = Depends(current_user)) -> User:
    """Restrict privileged routes to emails listed in ADMIN_EMAILS."""
    if user.email.lower() not in config.admin_emails:
        raise HTTPException(403, "Admin access required")
    return user


def enforce_login_rate_limit(request: Request) -> None:
    """Allow at most LOGIN_MAX_ATTEMPTS login requests per client IP per minute."""
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    cutoff = now - LOGIN_WINDOW_SECONDS
    with _rate_lock:
        timestamps = _login_attempts[client_ip]
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()
        if len(timestamps) >= LOGIN_MAX_ATTEMPTS:
            raise HTTPException(
                429,
                "Too many login attempts. Please wait a minute and try again.",
                headers={"Retry-After": str(LOGIN_WINDOW_SECONDS)},
            )
        timestamps.append(now)


def reset_login_rate_limit() -> None:
    """Clear tracked login attempt timestamps (used by tests)."""
    with _rate_lock:
        _login_attempts.clear()
