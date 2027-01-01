"""MVP Planning CRUD and deterministic Impact-vs-Effort prioritisation service."""

import uuid

import pandas as pd
from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models.enums import EvidenceSource, FeatureDevStatus, MoscowPriority
from app.models.mvp import MVPDefinition, MVPFeature
from app.models.venture import Venture
from app.schemas.mvp import (
    MVPAnalysisResponse,
    MVPDefinitionUpsertRequest,
    MVPFeatureCreateRequest,
    MVPFeatureResponse,
    MVPFeatureUpdateRequest,
)


def _score_feature(f: MVPFeature) -> tuple[float, float, str]:
    """Compute Impact (1-5), Priority Score (0-100), and Impact-vs-Effort quadrant."""
    impact = round(0.5 * f.user_value_score + 0.5 * f.learning_value_score, 2)
    priority_score = round((impact / max(f.build_effort_score, 1)) * 20.0, 1)
    if impact >= 3.5 and f.build_effort_score <= 2:
        quadrant = "Quick Win"
    elif impact >= 3.5 and f.build_effort_score >= 3:
        quadrant = "Major Bet"
    elif impact < 3.5 and f.build_effort_score <= 2:
        quadrant = "Fill-In"
    else:
        quadrant = "Defer / Avoid"
    return impact, priority_score, quadrant


def _serialize_feature(f: MVPFeature) -> MVPFeatureResponse:
    impact, priority_score, quadrant = _score_feature(f)
    return MVPFeatureResponse(
        id=f.id,
        venture_id=f.venture_id,
        linked_hypothesis_id=f.linked_hypothesis_id,
        title=f.title,
        description=f.description,
        user_story=f.user_story,
        moscow=f.moscow,
        dev_status=f.dev_status,
        user_value_score=f.user_value_score,
        learning_value_score=f.learning_value_score,
        build_effort_score=f.build_effort_score,
        dependencies=f.dependencies or [],
        evidence_status=f.evidence_status,
        evidence_source=f.evidence_source,
        impact_score=impact,
        priority_score=priority_score,
        quadrant=quadrant,
        created_at=f.created_at,
        updated_at=f.updated_at,
    )


# ---- MVP Definition ----
def upsert_mvp_definition(
    db: Session, venture: Venture, payload: MVPDefinitionUpsertRequest
) -> MVPDefinition:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    existing = venture.mvp_definition
    if existing is None:
        existing = MVPDefinition(venture_id=venture.id, **data)
        db.add(existing)
    else:
        for key, value in data.items():
            setattr(existing, key, value)
    db.commit()
    db.refresh(existing)
    return existing


# ---- Product Features ----
def list_features(db: Session, venture: Venture) -> list[MVPFeatureResponse]:
    rows = (
        db.query(MVPFeature)
        .filter(MVPFeature.venture_id == venture.id)
        .order_by(MVPFeature.created_at.desc())
        .all()
    )
    serialized = [_serialize_feature(f) for f in rows]
    return sorted(serialized, key=lambda x: x.priority_score, reverse=True)


def create_feature(
    db: Session, venture: Venture, payload: MVPFeatureCreateRequest
) -> MVPFeatureResponse:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    feature = MVPFeature(venture_id=venture.id, **data)
    db.add(feature)
    db.commit()
    db.refresh(feature)
    return _serialize_feature(feature)


def update_feature(
    db: Session, venture: Venture, feature_id: uuid.UUID, payload: MVPFeatureUpdateRequest
) -> MVPFeatureResponse:
    feature = (
        db.query(MVPFeature)
        .filter(MVPFeature.id == feature_id, MVPFeature.venture_id == venture.id)
        .first()
    )
    if feature is None:
        raise NotFoundError("MVP feature not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(feature, key, value)
    db.commit()
    db.refresh(feature)
    return _serialize_feature(feature)


def delete_feature(db: Session, venture: Venture, feature_id: uuid.UUID) -> None:
    feature = (
        db.query(MVPFeature)
        .filter(MVPFeature.id == feature_id, MVPFeature.venture_id == venture.id)
        .first()
    )
    if feature is None:
        raise NotFoundError("MVP feature not found.")
    db.delete(feature)
    db.commit()


# ---- Impact vs Effort Analysis ----
def compute_mvp_analysis(venture: Venture) -> MVPAnalysisResponse:
    features = venture.mvp_features
    serialized = sorted(
        [_serialize_feature(f) for f in features],
        key=lambda x: x.priority_score,
        reverse=True,
    )
    priorities_breakdown = {p.value: 0 for p in MoscowPriority}
    status_breakdown = {s.value: 0 for s in FeatureDevStatus}
    quadrant_breakdown = {
        "Quick Win": 0,
        "Major Bet": 0,
        "Fill-In": 0,
        "Defer / Avoid": 0,
    }

    if not serialized:
        return MVPAnalysisResponse(
            total_features=0,
            done_features=0,
            completion_pct=0.0,
            must_count=0,
            priorities_breakdown=priorities_breakdown,
            status_breakdown=status_breakdown,
            quadrant_breakdown=quadrant_breakdown,
            scope_warnings=[],
            ranked_features=[],
        )

    df = pd.DataFrame(
        [
            {
                "moscow": f.moscow.value,
                "dev_status": f.dev_status.value,
                "quadrant": f.quadrant,
                "linked": f.linked_hypothesis_id is not None,
            }
            for f in serialized
        ]
    )

    for k, v in df["moscow"].value_counts().items():
        priorities_breakdown[str(k)] = int(v)
    for k, v in df["dev_status"].value_counts().items():
        status_breakdown[str(k)] = int(v)
    for k, v in df["quadrant"].value_counts().items():
        quadrant_breakdown[str(k)] = int(v)

    total_features = len(serialized)
    done_features = status_breakdown[FeatureDevStatus.DONE.value]
    completion_pct = round((done_features / total_features) * 100.0, 1)
    must_count = priorities_breakdown[MoscowPriority.MUST.value]

    warnings: list[str] = []
    if must_count > 5:
        warnings.append(
            f"Scope creep warning: {must_count} 'Must-Have' features selected (recommended MVP max: 5)."
        )
    unlinked_must = int(((df["moscow"] == "must") & (~df["linked"])).sum())
    if unlinked_must > 0:
        warnings.append(
            f"{unlinked_must} 'Must-Have' feature(s) are not linked to a customer discovery hypothesis."
        )
    avoid_must = int(((df["moscow"] == "must") & (df["quadrant"] == "Defer / Avoid")).sum())
    if avoid_must > 0:
        warnings.append(
            f"{avoid_must} 'Must-Have' feature(s) fall in the Low-Impact / High-Effort quadrant—consider deferring."
        )

    return MVPAnalysisResponse(
        total_features=total_features,
        done_features=done_features,
        completion_pct=completion_pct,
        must_count=must_count,
        priorities_breakdown=priorities_breakdown,
        status_breakdown=status_breakdown,
        quadrant_breakdown=quadrant_breakdown,
        scope_warnings=warnings,
        ranked_features=serialized,
    )
