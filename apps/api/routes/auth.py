"""Authentication routes for Codex.

Supports user registration, sign-in, token refresh, current user retrieval, and sign-out.
"""

from typing import Optional

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from apps.api.auth import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    hash_password,
    verify_password,
)
from apps.api.config import settings
from apps.api.database import get_db
from apps.api.models import UserModel

router = APIRouter(prefix="/auth", tags=["Authentication"])

EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


DISALLOWED_COMMON_PASSWORDS = {
    "password123",
    "password1234",
    "1234567890",
    "12345678901",
    "qwertyuiop",
    "administrator",
    "admin12345",
    "welcome1234",
    "letmein1234",
    "iloveyou123",
    "changeme123",
    "codex123456",
    "superman123",
    "passw0rd1234",
}


class RegisterRequest(BaseModel):
    email: str = Field(..., pattern=EMAIL_REGEX)
    name: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=10, max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(..., pattern=EMAIL_REGEX)
    password: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    created_at: str


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    # Set primary codex_refresh cookie
    response.set_cookie(
        key="codex_refresh",
        value=refresh_token,
        httponly=True,
        samesite="lax",
        secure=settings.ENVIRONMENT.lower() in {"production", "prod", "staging"},
        max_age=7 * 24 * 3600,
    )


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest, response: Response, db: Session = Depends(get_db)) -> AuthTokenResponse:
    if req.password.lower().strip() in DISALLOWED_COMMON_PASSWORDS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is too common and easily guessable. Please choose a more secure password.",
        )

    existing = db.query(UserModel).filter(UserModel.email == req.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists.",
        )

    pwd_hash, salt = hash_password(req.password)
    user = UserModel(
        email=req.email.lower(),
        name=req.name.strip(),
        password_hash=pwd_hash,
        salt=salt,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(user_id=user.id, email=user.email)
    refresh_tok = create_refresh_token(user_id=user.id)
    _set_refresh_cookie(response, refresh_tok)

    return AuthTokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
        ),
    )


@router.post("/login", response_model=AuthTokenResponse)
def login(req: LoginRequest, response: Response, db: Session = Depends(get_db)) -> AuthTokenResponse:
    user = db.query(UserModel).filter(UserModel.email == req.email.lower()).first()
    if not user or not verify_password(req.password, user.password_hash, user.salt):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    access_token = create_access_token(user_id=user.id, email=user.email)
    refresh_tok = create_refresh_token(user_id=user.id)
    _set_refresh_cookie(response, refresh_tok)

    return AuthTokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
        ),
    )


@router.post("/refresh", response_model=AuthTokenResponse)
def refresh_token(
    response: Response,
    codex_refresh: Optional[str] = Cookie(None),
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    if not codex_refresh:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing.",
        )

    payload = decode_token(codex_refresh, expected_type="refresh")
    user_id = payload.get("sub")
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found.",
        )

    new_access_token = create_access_token(user_id=user.id, email=user.email)
    new_refresh_tok = create_refresh_token(user_id=user.id)
    _set_refresh_cookie(response, new_refresh_tok)

    return AuthTokenResponse(
        access_token=new_access_token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
        ),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: UserModel = Depends(get_current_user)) -> UserResponse:
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        created_at=current_user.created_at,
    )


@router.post("/logout")
def logout(response: Response) -> dict[str, str]:
    response.delete_cookie(key="codex_refresh")
    return {"message": "Logged out successfully"}
