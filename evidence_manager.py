from typing import List, Optional

from models import Evidence, evidence_from_dict
from storage import load_evidence, save_evidence, generate_id
from claim_manager import get_claim_by_id
from source_manager import get_source_by_id


VALID_RELATIONS = {"supports", "contradicts", "mentions"}


def add_evidence(
    claim_id: str,
    source_id: str,
    snippet: str,
    location: str = "",
    relation: str = "supports",
    strength: int = 3,
) -> Evidence:
    """Create and store a new evidence record."""
    evidence_items = load_evidence()

    clean_claim_id = claim_id.strip()
    clean_source_id = source_id.strip()
    clean_snippet = snippet.strip()
    clean_location = location.strip()
    clean_relation = relation.strip().lower()

    if not clean_claim_id:
        raise ValueError("Claim ID cannot be empty.")
    if not clean_source_id:
        raise ValueError("Source ID cannot be empty.")
    if not clean_snippet:
        raise ValueError("Evidence snippet cannot be empty.")

    if get_claim_by_id(clean_claim_id) is None:
        raise ValueError(f"Claim '{clean_claim_id}' does not exist.")
    if get_source_by_id(clean_source_id) is None:
        raise ValueError(f"Source '{clean_source_id}' does not exist.")

    if clean_relation not in VALID_RELATIONS:
        clean_relation = "supports"

    clean_strength = max(1, min(5, strength))
    evidence_id = generate_id("evd", evidence_items)

    new_evidence = Evidence(
        id=evidence_id,
        claim_id=clean_claim_id,
        source_id=clean_source_id,
        snippet=clean_snippet,
        location=clean_location,
        relation=clean_relation,
        strength=clean_strength,
    )

    evidence_items.append(new_evidence.to_dict())
    save_evidence(evidence_items)
    return new_evidence


def list_evidence() -> List[Evidence]:
    """Return all stored evidence records as Evidence objects."""
    return [evidence_from_dict(item) for item in load_evidence()]


def get_evidence_by_id(evidence_id: str) -> Optional[Evidence]:
    """Return one evidence record by ID, or None if not found."""
    for item in load_evidence():
        if item.get("id") == evidence_id:
            return evidence_from_dict(item)
    return None


def get_evidence_for_claim(claim_id: str) -> List[Evidence]:
    """Return all evidence linked to a specific claim."""
    matches = []

    for item in load_evidence():
        if item.get("claim_id") == claim_id:
            matches.append(evidence_from_dict(item))

    return matches


def get_evidence_for_source(source_id: str) -> List[Evidence]:
    """Return all evidence linked to a specific source."""
    matches = []

    for item in load_evidence():
        if item.get("source_id") == source_id:
            matches.append(evidence_from_dict(item))

    return matches


def get_supporting_evidence(claim_id: str) -> List[Evidence]:
    """Return only evidence records that support a claim."""
    return [
        evidence
        for evidence in get_evidence_for_claim(claim_id)
        if evidence.relation == "supports"
    ]


def get_contradicting_evidence(claim_id: str) -> List[Evidence]:
    """Return only evidence records that contradict a claim."""
    return [
        evidence
        for evidence in get_evidence_for_claim(claim_id)
        if evidence.relation == "contradicts"
    ]

def update_evidence(
    evidence_id: str,
    snippet: Optional[str] = None,
    location: Optional[str] = None,
    relation: Optional[str] = None,
    strength: Optional[int] = None,
) -> Optional[Evidence]:
    """Update an existing evidence record."""
    evidence_items = load_evidence()

    for item in evidence_items:
        if item.get("id") == evidence_id:
            if snippet is not None:
                clean_snippet = snippet.strip()
                if not clean_snippet:
                    return None
                item["snippet"] = clean_snippet

            if location is not None:
                item["location"] = location.strip()

            if relation is not None:
                clean_relation = relation.strip().lower()
                item["relation"] = (
                    clean_relation if clean_relation in VALID_RELATIONS else "supports"
                )

            if strength is not None:
                item["strength"] = max(1, min(5, strength))

            save_evidence(evidence_items)
            return evidence_from_dict(item)

    return None
