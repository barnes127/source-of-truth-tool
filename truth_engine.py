from typing import List, Dict, Tuple

from claim_manager import list_claims, update_claim_status
from evidence_manager import (
    get_supporting_evidence,
    get_contradicting_evidence,
)
from models import Claim, TruthRecord
from storage import save_truths


def clamp_confidence(value: float) -> float:
    """Clamp confidence to the range 0.0 to 1.0."""
    return max(0.0, min(1.0, value))


def score_claim(claim: Claim) -> Tuple[str, float]:
    """
    Score a claim using simple rule-based logic based on its evidence.

    Returns:
        (status, confidence)
    """
    supporting = get_supporting_evidence(claim.id)
    contradicting = get_contradicting_evidence(claim.id)

    support_score = sum(item.strength for item in supporting)
    contradiction_score = sum(item.strength for item in contradicting)

    if support_score == 0 and contradiction_score == 0:
        return "needs_review", 0.4

    if contradiction_score > 0 and support_score > 0:
        if contradiction_score == support_score:
            return "conflicting", 0.5
        if contradiction_score > support_score:
            return "conflicting", 0.35
        return "conflicting", 0.55

    if contradiction_score > 0 and support_score == 0:
        return "rejected", 0.2

    if support_score >= 8:
        return "verified", 0.9
    if support_score >= 4:
        return "plausible", 0.75

    return "needs_review", 0.55


def evaluate_claim(claim: Claim) -> Claim:
    """Evaluate one claim and persist its updated status/confidence."""
    status, confidence = score_claim(claim)
    updated_claim = update_claim_status(
        claim_id=claim.id,
        status=status,
        confidence=clamp_confidence(confidence),
    )
    return updated_claim if updated_claim is not None else claim


def evaluate_all_claims() -> List[Claim]:
    """Evaluate every stored claim and return the updated results."""
    updated_claims = []

    for claim in list_claims():
        updated_claims.append(evaluate_claim(claim))

    return updated_claims


def group_claims_by_topic(claims: List[Claim]) -> Dict[str, List[Claim]]:
    """Group claims by topic."""
    grouped: Dict[str, List[Claim]] = {}

    for claim in claims:
        topic = claim.topic.strip().lower() if claim.topic.strip() else "general"
        grouped.setdefault(topic, []).append(claim)

    return grouped


def summarize_topic_claims(claims: List[Claim]) -> str:
    """
    Build a simple topic summary from accepted/plausible claims.
    Falls back to conflict or review messaging if needed.
    """
    verified_claims = [claim for claim in claims if claim.status == "verified"]
    plausible_claims = [claim for claim in claims if claim.status == "plausible"]
    conflicting_claims = [claim for claim in claims if claim.status == "conflicting"]

    selected = verified_claims or plausible_claims

    if selected:
        selected = sorted(selected, key=lambda claim: claim.confidence, reverse=True)
        top_texts = [claim.text for claim in selected[:3]]
        return " ".join(top_texts)

    if conflicting_claims:
        return "This topic contains conflicting claims and requires review."

    return "No strong truth record could be generated yet for this topic."


def determine_truth_status(claims: List[Claim]) -> Tuple[str, float]:
    """Determine overall truth record status/confidence from grouped claims."""
    if not claims:
        return "needs_review", 0.0

    if any(claim.status == "conflicting" for claim in claims):
        avg_confidence = sum(claim.confidence for claim in claims) / len(claims)
        return "conflicting", clamp_confidence(avg_confidence)

    accepted = [
        claim for claim in claims
        if claim.status in {"verified", "plausible"}
    ]
    if accepted:
        avg_confidence = sum(claim.confidence for claim in accepted) / len(accepted)
        if any(claim.status == "verified" for claim in accepted):
            return "verified", clamp_confidence(avg_confidence)
        return "plausible", clamp_confidence(avg_confidence)

    avg_confidence = sum(claim.confidence for claim in claims) / len(claims)
    return "needs_review", clamp_confidence(avg_confidence)


def build_truth_record(truth_id: str, topic: str, claims: List[Claim]) -> TruthRecord:
    """Build one truth record from a topic and its claims."""

    accepted_claim_ids = [
        claim.id for claim in claims
        if claim.status in {"verified", "plausible"}
    ]
    conflicting_claim_ids = [
        claim.id for claim in claims
        if claim.status == "conflicting"
    ]
    rejected_claim_ids = [
        claim.id for claim in claims
        if claim.status == "rejected"
    ]

    summary = summarize_topic_claims(claims)
    status, confidence = determine_truth_status(claims)

    return TruthRecord(
        id=truth_id,
        topic=topic,
        summary=summary,
        accepted_claim_ids=accepted_claim_ids,
        conflicting_claim_ids=conflicting_claim_ids,
        rejected_claim_ids=rejected_claim_ids,
        confidence=confidence,
        status=status,
    )


def build_all_truth_records() -> List[TruthRecord]:
    """
    Re-evaluate all claims, group them by topic,
    build truth records, and overwrite stored truths.
    """
    evaluated_claims = evaluate_all_claims()
    grouped = group_claims_by_topic(evaluated_claims)

    truth_records: List[TruthRecord] = []

    for index, (topic, claims) in enumerate(grouped.items(), start=1):
        truth_id = f"tru_{index:03d}"
        truth_records.append(build_truth_record(truth_id, topic, claims))

    save_truths([record.to_dict() for record in truth_records])
    return truth_records
