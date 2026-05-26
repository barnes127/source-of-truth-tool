import json
import os
from typing import List

from models import TruthRecord
from storage import load_truths
from models import truth_from_dict


EXPORT_DIR = "exports"


def ensure_export_dir() -> None:
    """Create the exports directory if it does not exist."""
    os.makedirs(EXPORT_DIR, exist_ok=True)


def load_truth_records() -> List[TruthRecord]:
    """Load stored truth records as TruthRecord objects."""
    return [truth_from_dict(item) for item in load_truths()]


def format_truth_record_text(record: TruthRecord) -> str:
    """Format one truth record as readable plain text."""
    lines = [
        f"ID: {record.id}",
        f"Topic: {record.topic}",
        f"Status: {record.status}",
        f"Confidence: {record.confidence:.2f}",
        f"Summary: {record.summary}",
        f"Accepted Claims: {', '.join(record.accepted_claim_ids) if record.accepted_claim_ids else 'None'}",
        f"Conflicting Claims: {', '.join(record.conflicting_claim_ids) if record.conflicting_claim_ids else 'None'}",
        f"Rejected Claims: {', '.join(record.rejected_claim_ids) if record.rejected_claim_ids else 'None'}",
        f"Last Reviewed: {record.last_reviewed}",
    ]
    return "\n".join(lines)


def format_truth_record_markdown(record: TruthRecord) -> str:
    """Format one truth record as markdown."""
    return "\n".join(
        [
            f"## {record.topic}",
            f"- **ID:** {record.id}",
            f"- **Status:** {record.status}",
            f"- **Confidence:** {record.confidence:.2f}",
            f"- **Summary:** {record.summary}",
            f"- **Accepted Claims:** {', '.join(record.accepted_claim_ids) if record.accepted_claim_ids else 'None'}",
            f"- **Conflicting Claims:** {', '.join(record.conflicting_claim_ids) if record.conflicting_claim_ids else 'None'}",
            f"- **Rejected Claims:** {', '.join(record.rejected_claim_ids) if record.rejected_claim_ids else 'None'}",
            f"- **Last Reviewed:** {record.last_reviewed}",
        ]
    )


def export_truths_to_text(filename: str = "truth_report.txt") -> str:
    """Export all truth records to a plain text report."""
    ensure_export_dir()
    path = os.path.join(EXPORT_DIR, filename)

    records = load_truth_records()

    with open(path, "w", encoding="utf-8") as file:
        if not records:
            file.write("No truth records available.\n")
        else:
            for index, record in enumerate(records, start=1):
                file.write(format_truth_record_text(record))
                if index < len(records):
                    file.write("\n\n" + ("-" * 50) + "\n\n")

    return path


def export_truths_to_markdown(filename: str = "truth_report.md") -> str:
    """Export all truth records to a markdown report."""
    ensure_export_dir()
    path = os.path.join(EXPORT_DIR, filename)

    records = load_truth_records()

    with open(path, "w", encoding="utf-8") as file:
        file.write("# Source of Truth Report\n\n")

        if not records:
            file.write("No truth records available.\n")
        else:
            for record in records:
                file.write(format_truth_record_markdown(record))
                file.write("\n\n")

    return path


def export_truths_to_json(filename: str = "truth_report.json") -> str:
    """Export all truth records to a standalone JSON report."""
    ensure_export_dir()
    path = os.path.join(EXPORT_DIR, filename)

    records = load_truth_records()

    with open(path, "w", encoding="utf-8") as file:
        json.dump([record.to_dict() for record in records], file, indent=2, ensure_ascii=False)

    return path
