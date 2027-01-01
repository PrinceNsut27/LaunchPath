"""Domain enums shared across SQLAlchemy models and Pydantic schemas."""

from enum import Enum


class EvidenceSource(str, Enum):
    CUSTOMER_INTERVIEW = "customer_interview"
    EXTERNAL_RESEARCH = "external_research"
    EXPERIMENT_RESULT = "experiment_result"
    FOUNDER_ASSUMPTION = "founder_assumption"
    SYNTHETIC_SAMPLE = "synthetic_sample"


class EvidenceStatus(str, Enum):
    VERIFIED = "verified"
    PARTIALLY_VALIDATED = "partially_validated"
    ASSUMPTION = "assumption"
    UNVERIFIED = "unverified"


class FeedbackCategory(str, Enum):
    PAIN_POINT = "pain_point"
    WORKAROUND = "workaround"
    FEATURE_REQUEST = "feature_request"
    PRICING_SIGNAL = "pricing_signal"
    OBJECTION = "objection"
    OTHER = "other"


class VentureStage(str, Enum):
    IDEA = "idea"
    DISCOVERY = "discovery"
    VALIDATION = "validation"
    MVP = "mvp"
    EARLY_TRACTION = "early_traction"


class HypothesisStatus(str, Enum):
    UNTESTED = "untested"
    TESTING = "testing"
    VALIDATED = "validated"
    INVALIDATED = "invalidated"


class SupportDirection(str, Enum):
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    NEUTRAL = "neutral"


class CompetitorType(str, Enum):
    DIRECT = "direct"
    INDIRECT = "indirect"
    WORKAROUND = "workaround"


class CanvasBlock(str, Enum):
    CUSTOMER_SEGMENTS = "customer_segments"
    VALUE_PROPOSITION = "value_proposition"
    CHANNELS = "channels"
    CUSTOMER_RELATIONSHIPS = "customer_relationships"
    REVENUE_STREAMS = "revenue_streams"
    KEY_ACTIVITIES = "key_activities"
    KEY_RESOURCES = "key_resources"
    KEY_PARTNERS = "key_partners"
    COST_STRUCTURE = "cost_structure"


class MoscowPriority(str, Enum):
    MUST = "must"
    SHOULD = "should"
    COULD = "could"
    WONT = "wont"


class FeatureDevStatus(str, Enum):
    BACKLOG = "backlog"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"


class ExperimentStatus(str, Enum):
    PLANNED = "planned"
    RUNNING = "running"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ExperimentOutcome(str, Enum):
    PENDING = "pending"
    VALIDATED = "validated"
    INCONCLUSIVE = "inconclusive"
    INVALIDATED = "invalidated"


class MilestoneHorizon(str, Enum):
    DAY_30 = "30_day"
    DAY_60 = "60_day"
    DAY_90 = "90_day"


class MilestoneStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    DONE = "done"
