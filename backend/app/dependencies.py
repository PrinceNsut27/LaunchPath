"""FastAPI dependencies for authentication and tenant-isolated resource lookup."""

import uuid

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session, joinedload, selectinload

from app.database import get_db
from app.exceptions import AuthenticationError, NotFoundError
from app.models.user import User
from app.models.venture import Venture
from app.security import decode_access_token

_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the currently authenticated user from the Bearer JWT."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthenticationError("Authentication required. Please provide a Bearer token.")

    payload = decode_access_token(credentials.credentials)
    try:
        user_id = uuid.UUID(payload["sub"])
    except (ValueError, KeyError) as exc:
        raise AuthenticationError("Invalid user identifier in token.") from exc

    user = db.get(User, user_id)
    if user is None:
        raise AuthenticationError("User account no longer exists.")
    return user


def get_owned_venture(
    venture_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Venture:
    """Fetch a venture only if it belongs to the authenticated user."""
    venture = (
        db.query(Venture)
        .filter(Venture.id == venture_id, Venture.owner_id == current_user.id)
        .first()
    )
    if venture is None:
        raise NotFoundError("Venture not found.")
    return venture


def get_owned_venture_full(
    venture_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Venture:
    """Eager-load a venture with all child collections to avoid N+1 queries on Dashboard/AI/Brief."""
    venture = (
        db.query(Venture)
        .options(
            joinedload(Venture.problem_statement),
            joinedload(Venture.industry_analysis),
            joinedload(Venture.market_sizing),
            joinedload(Venture.mvp_definition),
            joinedload(Venture.gtm_plan),
            joinedload(Venture.financial_assumption),
            selectinload(Venture.personas),
            selectinload(Venture.pain_points),
            selectinload(Venture.interview_questions),
            selectinload(Venture.interviews),
            selectinload(Venture.hypotheses),
            selectinload(Venture.market_segments),
            selectinload(Venture.competitors),
            selectinload(Venture.canvas_items),
            selectinload(Venture.mvp_features),
            selectinload(Venture.gtm_experiments),
            selectinload(Venture.milestones),
            selectinload(Venture.founder_tasks),
            selectinload(Venture.blockers),
            selectinload(Venture.fundraising_items),
            selectinload(Venture.mentor_feedback),
        )
        .filter(Venture.id == venture_id, Venture.owner_id == current_user.id)
        .first()
    )
    if venture is None:
        raise NotFoundError("Venture not found.")
    return venture
