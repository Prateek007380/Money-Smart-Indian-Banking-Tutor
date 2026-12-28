"""Shared JWT authentication and role-based authorization dependencies."""

import os
from typing import Callable, Iterable
from fastapi import Depends, HTTPException, Header, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
VALID_ROLES = {"learner", "trainer", "admin"}

bearer_scheme = HTTPBearer(auto_error=False)


class TokenUser:
    """Authenticated user extracted from a verified JWT access token."""

    def __init__(self, username: str, role: str):
        self.username = username
        self.role = role


def _extract_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    token: str | None = Header(default=None),
) -> str:
    if credentials and credentials.credentials:
        return credentials.credentials
    if token:
        return token
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing authentication token",
    )


def get_current_user(raw_token: str = Depends(_extract_token)) -> TokenUser:
    """Validate JWT signature, expiry, token type, and role claim."""
    try:
        payload = jwt.decode(raw_token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type; access token required",
        )

    username = payload.get("sub")
    role = payload.get("role")
    if not username or role not in VALID_ROLES:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing valid user or role claim",
        )
    return TokenUser(username=username, role=role)


def require_roles(allowed_roles: Iterable[str]) -> Callable[[TokenUser], TokenUser]:
    """Return a FastAPI dependency enforcing that the caller has an allowed role."""
    allowed = set(allowed_roles)

    def _checker(user: TokenUser = Depends(get_current_user)) -> TokenUser:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role}' is not authorized for this action",
            )
        return user

    return _checker
