import json
import os
from typing import Any, List


DATA_DIR = "data"

SOURCES_FILE = os.path.join(DATA_DIR, "sources.json")
CLAIMS_FILE = os.path.join(DATA_DIR, "claims.json")
EVIDENCE_FILE = os.path.join(DATA_DIR, "evidence.json")
TRUTHS_FILE = os.path.join(DATA_DIR, "truths.json")


def ensure_data_dir() -> None:
    """Create the data directory if it does not exist."""
    os.makedirs(DATA_DIR, exist_ok=True)


def ensure_file(path: str) -> None:
    """Create a JSON file with an empty list if it does not exist."""
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as file:
            json.dump([], file, indent=2)


def initialize_storage() -> None:
    """Ensure the data directory and all required JSON files exist."""
    ensure_data_dir()
    ensure_file(SOURCES_FILE)
    ensure_file(CLAIMS_FILE)
    ensure_file(EVIDENCE_FILE)
    ensure_file(TRUTHS_FILE)


def load_json(path: str) -> List[dict]:
    """
    Load a list of dictionaries from a JSON file.
    Returns an empty list if the file is missing or invalid.
    """
    if not os.path.exists(path):
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, OSError):
        return []


def save_json(path: str, data: List[dict]) -> None:
    """Save a list of dictionaries to a JSON file."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def load_sources() -> List[dict]:
    return load_json(SOURCES_FILE)


def save_sources(data: List[dict]) -> None:
    save_json(SOURCES_FILE, data)


def load_claims() -> List[dict]:
    return load_json(CLAIMS_FILE)


def save_claims(data: List[dict]) -> None:
    save_json(CLAIMS_FILE, data)


def load_evidence() -> List[dict]:
    return load_json(EVIDENCE_FILE)


def save_evidence(data: List[dict]) -> None:
    save_json(EVIDENCE_FILE, data)


def load_truths() -> List[dict]:
    return load_json(TRUTHS_FILE)


def save_truths(data: List[dict]) -> None:
    save_json(TRUTHS_FILE, data)


def generate_id(prefix: str, existing_items: List[dict]) -> str:
    """
    Generate a sequential ID like src_001 or clm_014
    based on the number of existing items.
    """
    next_number = len(existing_items) + 1
    return f"{prefix}_{next_number:03d}"
