"""Authentication service: registration and credential verification."""

from sqlalchemy.orm import Session

from app.exceptions import AuthenticationError, ConflictError
from app.models.user import User
from app.schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Session, payload: UserRegisterRequest) -> TokenResponse:
    """Create a new user account with hashed password and return an access token."""
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing is not None:
        raise ConflictError("An account with this email address already exists.")

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        affiliation=payload.affiliation.strip() if payload.affiliation else None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token, expires_in = create_access_token(user.id, user.email)
    return TokenResponse(
        access_token=token,
        expires_in=expires_in,
        user=UserResponse.model_validate(user),
    )


def authenticate_user(db: Session, payload: UserLoginRequest) -> TokenResponse:
    """Verify email and password, returning a fresh JWT access token."""
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise AuthenticationError("Invalid email or password.")

    token, expires_in = create_access_token(user.id, user.email)
    return TokenResponse(
        access_token=token,
        expires_in=expires_in,
        user=UserResponse.model_validate(user),
    )
