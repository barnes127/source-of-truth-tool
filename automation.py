import re
from typing import List, Dict

from claim_manager import find_duplicate_claim
from models import Source


MIN_SENTENCE_LENGTH = 25
MAX_SENTENCE_LENGTH = 300

STOPWORD_TOPICS = {
    "the", "and", "or", "but", "with", "from", "into", "that", "this",
    "have", "has", "had", "were", "was", "are", "is", "been", "being",
    "for", "about", "over", "under", "between", "through", "during",
    "a", "an", "of", "to", "in", "on", "at", "by", "as", "it", "its",
    "if", "then", "than", "so", "no", "not", "can", "could", "should",
    "would", "will", "may", "might", "we", "you", "they", "he", "she",
    "them", "his", "her", "their", "our", "your", "because", "looks",
    "look", "seems", "appears", "appear"
}


def split_into_sentences(text: str) -> List[str]:
    """Split raw text into rough sentence candidates."""
    if not text.strip():
        return []

    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [part.strip() for part in parts if part.strip()]


def is_claim_candidate(sentence: str) -> bool:
    """Return True if a sentence looks like a usable factual claim candidate."""
    cleaned = sentence.strip()

    if len(cleaned) < MIN_SENTENCE_LENGTH or len(cleaned) > MAX_SENTENCE_LENGTH:
        return False

    if cleaned.endswith(":"):
        return False

    lower = cleaned.lower()

    weak_starts = (
        "maybe",
        "perhaps",
        "i think",
        "i believe",
        "in my opinion",
        "question:",
        "todo",
        "note:",
    )
    if lower.startswith(weak_starts):
        return False

    if cleaned.count(" ") < 4:
        return False

    return True


def clean_claim_text(sentence: str) -> str:
    """Normalize spacing and remove trailing punctuation clutter."""
    cleaned = " ".join(sentence.strip().split())
    cleaned = re.sub(r"\s+([,.!?;:])", r"\1", cleaned)
    return cleaned


def extract_keywords(text: str, limit: int = 5) -> List[str]:
    """Extract simple keyword candidates from text."""
    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9_-]+\b", text.lower())

    filtered = [
        word for word in words
        if word not in STOPWORD_TOPICS and len(word) > 2
    ]

    frequencies: Dict[str, int] = {}
    for word in filtered:
        frequencies[word] = frequencies.get(word, 0) + 1

    sorted_words = sorted(
        frequencies.items(),
        key=lambda item: (-item[1], item[0])
    )

    return [word for word, _ in sorted_words[:limit]]


def suggest_topic(sentence: str) -> str:
    """Suggest a simple topic label from a sentence."""
    keywords = extract_keywords(sentence, limit=3)
    if not keywords:
        return "general"
    return keywords[0]


def suggest_tags(sentence: str, limit: int = 5) -> List[str]:
    """Suggest basic tags from a sentence."""
    return extract_keywords(sentence, limit=limit)


def suggest_claims_from_source(source: Source) -> List[dict]:
    """
    Generate claim suggestions from a source's raw text.

    Each suggestion contains:
    - text
    - topic
    - tags
    - duplicate_of
    """
    suggestions = []
    seen = set()

    sentences = split_into_sentences(source.raw_text)

    for sentence in sentences:
        if not is_claim_candidate(sentence):
            continue

        cleaned = clean_claim_text(sentence)
        normalized = cleaned.lower()

        if normalized in seen:
            continue
        seen.add(normalized)

        duplicate = find_duplicate_claim(cleaned)

        suggestions.append(
            {
                "text": cleaned,
                "topic": suggest_topic(cleaned),
                "tags": suggest_tags(cleaned),
                "duplicate_of": duplicate.id if duplicate else None,
                "source_id": source.id,
            }
        )

    return suggestions


def filter_new_claim_suggestions(suggestions: List[dict]) -> List[dict]:
    """Return only suggestions that are not exact duplicates of existing claims."""
    return [item for item in suggestions if item.get("duplicate_of") is None]


def build_source_summary(source: Source, max_sentences: int = 3) -> str:
    """
    Build a short summary from the first few claim-like sentences
    in a source.
    """
    sentences = split_into_sentences(source.raw_text)
    selected = []

    for sentence in sentences:
        if is_claim_candidate(sentence):
            selected.append(clean_claim_text(sentence))
        if len(selected) >= max_sentences:
            break

    if not selected:
        return f"No strong claim candidates found in source {source.id}."

    return " ".join(selected)
