"""JWT Authentication Microservice for Money-Smart Banking Tutor."""

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Allow importing shared/ from service directory
ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.auth_deps import (  # noqa: E402
    ALGORITHM,
    SECRET_KEY,
    TokenUser,
    get_current_user,
)

load_dotenv(ROOT_DIR / ".env")

ACCESS_EXPIRE_MIN = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
MONGO_URI = os.getenv("MONGO_URI", "").strip()

app = FastAPI(
    title="Money-Smart Auth Service",
    description="JWT authentication with bcrypt hashing and role claims (learner, trainer, admin).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Storage backend: MongoDB when MONGO_URI is configured, local JSON otherwise
_mongo_users = None
if MONGO_URI:
    try:
        from motor.motor_asyncio import AsyncIOMotorClient

        _client = AsyncIOMotorClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        _mongo_users = _client.moneysmart.users
    except Exception:
        _mongo_users = None

LOCAL_USERS_FILE = Path(__file__).resolve().parent / "demo_users.json"


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def _load_local_users() -> dict:
    if LOCAL_USERS_FILE.exists():
        return json.loads(LOCAL_USERS_FILE.read_text(encoding="utf-8"))
    return {}


def _save_local_users(users: dict) -> None:
    LOCAL_USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")


async def _find_user(username: str) -> dict | None:
    if _mongo_users is not None:
        return await _mongo_users.find_one({"username": username})
    return _load_local_users().get(username)


async def _insert_user(user_doc: dict) -> None:
    if _mongo_users is not None:
        await _mongo_users.insert_one(user_doc)
    else:
        users = _load_local_users()
        users[user_doc["username"]] = user_doc
        _save_local_users(users)


async def _seed_demo_accounts() -> None:
    """Ensure synthetic demo accounts exist for learner, trainer, and admin roles."""
    demo_accounts = [
        ("learner_demo", "Learner@123", "learner", "Asha (Demo Learner)"),
        ("trainer_demo", "Trainer@123", "trainer", "Ravi (Camp Trainer)"),
        ("admin_demo", "Admin@123", "admin", "Meera (Program Admin)"),
    ]
    for username, raw_pw, role, display_name in demo_accounts:
        if not await _find_user(username):
            await _insert_user(
                {
                    "username": username,
                    "password": _hash_password(raw_pw),
                    "role": role,
                    "display_name": display_name,
                    "is_demo": True,
                }
            )


@app.on_event("startup")
async def on_startup() -> None:
    await _seed_demo_accounts()


def _create_token(username: str, role: str, token_type: str, delta: timedelta) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "role": role,
        "type": token_type,
        "iat": now,
        "exp": now + delta,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


class SignupRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)
    role: Literal["learner", "trainer", "admin"] = "learner"
    display_name: str = Field(default="Demo User", max_length=80)


class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: dict


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "auth_service",
        "storage": "mongodb" if _mongo_users is not None else "local_json_demo",
    }


@app.post("/auth/signup", status_code=status.HTTP_201_CREATED)
async def signup(req: SignupRequest):
    if await _find_user(req.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )
    await _insert_user(
        {
            "username": req.username,
            "password": _hash_password(req.password),
            "role": req.role,
            "display_name": req.display_name,
            "is_demo": True,
        }
    )
    return {
        "message": "User registered successfully",
        "username": req.username,
        "role": req.role,
    }


@app.post("/auth/login", response_model=TokenResponse)
async def login(req: LoginRequest):
    db_user = await _find_user(req.username)
    if not db_user or not _verify_password(req.password, db_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    role = db_user.get("role", "learner")
    access = _create_token(
        req.username, role, "access", timedelta(minutes=ACCESS_EXPIRE_MIN)
    )
    refresh = _create_token(
        req.username, role, "refresh", timedelta(days=REFRESH_EXPIRE_DAYS)
    )
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in_minutes=ACCESS_EXPIRE_MIN,
        user={
            "username": req.username,
            "role": role,
            "display_name": db_user.get("display_name", req.username),
        },
    )


@app.post("/auth/refresh")
async def refresh_token(req: RefreshRequest):
    try:
        payload = jwt.decode(req.refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token required",
        )
    username = payload.get("sub")
    role = payload.get("role", "learner")
    access = _create_token(
        username, role, "access", timedelta(minutes=ACCESS_EXPIRE_MIN)
    )
    return {
        "access_token": access,
        "token_type": "bearer",
        "expires_in_minutes": ACCESS_EXPIRE_MIN,
    }


@app.get("/auth/me")
async def me(user: TokenUser = Depends(get_current_user)):
    db_user = await _find_user(user.username)
    return {
        "username": user.username,
        "role": user.role,
        "display_name": db_user.get("display_name", user.username) if db_user else user.username,
    }
