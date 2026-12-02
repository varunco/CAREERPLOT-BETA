from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models import Role, User

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


def current_user(token: str = Depends(oauth), db: Session = Depends(get_db)):
    """Decode the bearer token and load its active user."""
    try:
        data = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
        user = db.get(User, data["sub"])
    except (JWTError, KeyError):
        user = None
    if not user or not user.is_active:
        raise HTTPException(401, "Invalid or expired token")
    return user


def require_admin(user: User = Depends(current_user)):
    """Allow an endpoint only when the current account has the admin role."""
    if user.role != Role.admin:
        raise HTTPException(403, "Admin access required")
    return user


def make_token(user: User) -> str:
    """Create a signed JWT whose expiration follows the configured lifetime."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.id,
        "role": user.role.value,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
