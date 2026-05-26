from typing import List, Optional

from models import Claim, claim_from_dict, now_iso
from storage import load_claims, save_claims, generate_id


def normalize_claim_text(text: str) -> str:
    """Normalize claim text for simple duplicate comparison."""
    return " ".join(text.strip().lower().split())


def add_claim(
    text: str,
    topic: str = "general",
    status: str = "needs_review",
    confidence: float = 0.5,
    tags: Optional[List[str]] = None,
    source_ids: Optional[List[str]] = None,
) -> Claim:
    """Create and store a new claim."""
    claims = load_claims()
    claim_id = generate_id("clm", claims)

    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Claim text cannot be empty.")

    clean_topic = topic.strip().lower() if topic.strip() else "general"
    clean_status = status.strip().lower() if status.strip() else "needs_review"
    clean_confidence = max(0.0, min(1.0, confidence))
    clean_tags = [tag.strip().lower() for tag in (tags or [])if tag.strip()]
    clean_source_ids = [source_id.strip() for source_id in (source_ids or []) if source_id.strip()]

    new_claim = Claim(
        id=claim_id,
        text=clean_text,
        topic=clean_topic,
        status=clean_status,
        confidence=clean_confidence,
        tags=clean_tags,
        source_ids=clean_source_ids,
    )

    claims.append(new_claim.to_dict())
    save_claims(claims)
    return new_claim


def list_claims() -> List[Claim]:
    """Return all stored claims as Claim objects."""
    return [claim_from_dict(item) for item in load_claims()]


def get_claim_by_id(claim_id: str) -> Optional[Claim]:
    """Return a single claim by ID, or None if not found."""
    for item in load_claims():
        if item.get("id") == claim_id:
            return claim_from_dict(item)
    return None


def search_claims(keyword: str) -> List[Claim]:
    """
    Search claims by keyword across text, topic, status, and tags.
    """
    keyword = keyword.strip().lower()
    if not keyword:
        return []

    matches = []

    for item in load_claims():
        searchable_text = " ".join(
            [
                item.get("text", ""),
                item.get("topic", ""),
                item.get("status", ""),
                " ".join(item.get("tags", [])),
            ]
        ).lower()

        if keyword in searchable_text:
            matches.append(claim_from_dict(item))

    return matches


def find_duplicate_claim(text: str) -> Optional[Claim]:
    """
    Return an existing claim if the normalized text matches exactly.
    This is a simple v1 duplicate check.
    """
    normalized_input = normalize_claim_text(text)

    for item in load_claims():
        existing_text = normalize_claim_text(item.get("text", ""))
        if existing_text == normalized_input:
            return claim_from_dict(item)

    return None


def add_source_to_claim(claim_id: str, source_id: str) -> Optional[Claim]:
    """Attach a source ID to an existing claim if it is not already linked."""
    claims = load_claims()

    for item in claims:
        if item.get("id") == claim_id:
            source_ids = item.get("source_ids", [])
            clean_source_id = source_id.strip()
            if clean_source_id and clean_source_id not in source_ids:
                source_ids.append(clean_source_id)
                item["source_ids"] = source_ids
                item["updated_at"] = now_iso()

            save_claims(claims)
            return claim_from_dict(item)

    return None


def update_claim_status(
    claim_id: str,
    status: Optional[str] = None,
    confidence: Optional[float] = None,
) -> Optional[Claim]:
    """Update a claim's status and/or confidence."""
    claims = load_claims()

    for item in claims:
        if item.get("id") == claim_id:
            changed = False

            if status is not None:
                item["status"] = status.strip().lower()
                changed = True

            if confidence is not None:
                item["confidence"] =max(0.0, min(1.0,  confidence))
                changed = True

            if changed:
                item["updated_at"] = now_iso()

            save_claims(claims)
            return claim_from_dict(item)

    return None

def update_claim_text(
    claim_id: str,
    text: str,
    topic: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> Optional[Claim]:
    """Update a claim's text and optional topic/tags."""
    clean_text = text.strip()
    if not clean_text:
        return None

    claims = load_claims()

    for item in claims:
        if item.get("id") == claim_id:
            item["text"] = clean_text

            if topic is not None:
                item["topic"] = topic.strip().lower() if topic.strip() else "general"

            if tags is not None:
                item["tags"] = [tag.strip().lower() for tag in tags if tag.strip()]

            item["updated_at"] = now_iso()
            save_claims(claims)
            return claim_from_dict(item)

    return None
