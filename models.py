from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional


def now_iso() -> str:
    """Return the current UTC timestamp in ISO format."""
    return datetime.utcnow().isoformat()


@dataclass
class Source:
    id: str
    title: str
    type: str
    author: str = "Unknown"
    source_ref: str = ""
    raw_text: str = ""
    tags: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=now_iso)
    imported_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Claim:
    id: str
    text: str
    topic: str = "general"
    status: str = "needs_review"
    confidence: float = 0.5
    tags: List[str] = field(default_factory=list)
    source_ids: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=now_iso)
    updated_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Evidence:
    id: str
    claim_id: str
    source_id: str
    snippet: str
    location: str = ""
    relation: str = "supports"
    strength: int = 3
    created_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TruthRecord:
    id: str
    topic: str
    summary: str
    accepted_claim_ids: List[str] = field(default_factory=list)
    conflicting_claim_ids: List[str] = field(default_factory=list)
    rejected_claim_ids: List[str] = field(default_factory=list)
    confidence: float = 0.5
    status: str = "needs_review"
    last_reviewed: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        return asdict(self)


def source_from_dict(data: dict) -> Source:
    return Source(**data)


def claim_from_dict(data: dict) -> Claim:
    return Claim(**data)


def evidence_from_dict(data: dict) -> Evidence:
    return Evidence(**data)


def truth_from_dict(data: dict) -> TruthRecord:
    return TruthRecord(**data)
