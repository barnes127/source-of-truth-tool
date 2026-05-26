import argparse
from typing import List

from automation import (
    suggest_claims_from_source,
    filter_new_claim_suggestions,
    build_source_summary,
)
from claim_manager import (
    add_claim,
    list_claims,
    get_claim_by_id,
    search_claims,
    update_claim_status,
    update_claim_text,
)

from evidence_manager import (
    add_evidence,
    list_evidence,
    get_evidence_by_id,
    update_evidence,
)

from exporter import (
    export_truths_to_text,
    export_truths_to_markdown,
    export_truths_to_json,
)
from source_manager import (
    add_source,
    list_sources,
    get_source_by_id,
    search_sources,
    update_source,
)

from truth_engine import build_all_truth_records
from storage import load_truths
from models import truth_from_dict


def parse_tags(tag_string: str) -> List[str]:
    """Convert a comma-separated tag string into a clean list."""
    if not tag_string.strip():
        return []
    return [tag.strip() for tag in tag_string.split(",") if tag.strip()]


def handle_add_source(args: argparse.Namespace) -> None:
    source = add_source(
        title=args.title,
        source_type=args.type,
        author=args.author,
        source_ref=args.ref,
        raw_text=args.text,
        tags=parse_tags(args.tags),
    )
    print(f"Added source: {source.id} - {source.title}")


def handle_list_sources(_: argparse.Namespace) -> None:
    sources = list_sources()
    if not sources:
        print("No sources found.")
        return

    for source in sources:
        print(f"ID: {source.id}")
        print(f"Title: {source.title}")
        print(f"Type: {source.type}")
        print(f"Author: {source.author}")
        print(f"Tags: {', '.join(source.tags) if source.tags else 'None'}")
        print("-" * 40)

def handle_search_sources(args: argparse.Namespace) -> None:
    results = search_sources(args.keyword)
    if not results:
        print("No matching sources found.")
        return

    for source in results:
        print(f"{source.id} | {source.title} | {source.type} | {source.author}")


def handle_get_source(args: argparse.Namespace) -> None:
    source = get_source_by_id(args.source_id)
    if source is None:
        print("Error: Source not found.")
        return

    print(f"ID: {source.id}")
    print(f"Title: {source.title}")
    print(f"Type: {source.type}")
    print(f"Author: {source.author}")
    print(f"Reference: {source.source_ref or 'None'}")
    print(f"Tags: {', '.join(source.tags) if source.tags else 'None'}")
    print(f"Created: {source.created_at}")
    print(f"Imported: {source.imported_at}")
    print(f"Raw Text: {source.raw_text or 'None'}")


def handle_get_claim(args: argparse.Namespace) -> None:
    claim = get_claim_by_id(args.claim_id)
    if claim is None:
        print("Error: Claim not found.")
        return

    print(f"ID: {claim.id}")
    print(f"Text: {claim.text}")
    print(f"Topic: {claim.topic}")
    print(f"Status: {claim.status}")
    print(f"Confidence: {claim.confidence:.2f}")
    print(f"Tags: {', '.join(claim.tags) if claim.tags else 'None'}")
    print(f"Source IDs: {', '.join(claim.source_ids) if claim.source_ids else 'None'}")
    print(f"Created: {claim.created_at}")
    print(f"Updated: {claim.updated_at}")


def handle_get_evidence(args: argparse.Namespace) -> None:
    evidence = get_evidence_by_id(args.evidence_id)
    if evidence is None:
        print("Error: Evidence not found.")
        return

    print(f"ID: {evidence.id}")
    print(f"Claim ID: {evidence.claim_id}")
    print(f"Source ID: {evidence.source_id}")
    print(f"Relation: {evidence.relation}")
    print(f"Strength: {evidence.strength}")
    print(f"Location: {evidence.location or 'None'}")
    print(f"Created: {evidence.created_at}")
    print(f"Snippet: {evidence.snippet}")


def handle_search_claims(args: argparse.Namespace) -> None:
    results = search_claims(args.keyword)
    if not results:
        print("No matching claims found.")
        return

    for claim in results:
        print(
            f"{claim.id} | {claim.topic} | {claim.status} | "
            f"{claim.confidence:.2f} | {claim.text}"
        )


def handle_add_claim(args: argparse.Namespace) -> None:
    claim = add_claim(
        text=args.text,
        topic=args.topic,
        status=args.status,
        confidence=args.confidence,
        tags=parse_tags(args.tags),
        source_ids=parse_tags(args.source_ids),
    )
    print(f"Added claim: {claim.id} - {claim.text}")


def handle_list_claims(_: argparse.Namespace) -> None:
    claims = list_claims()
    if not claims:
        print("No claims found.")
        return

    for claim in claims:
        print(f"ID: {claim.id}")
        print(f"Topic: {claim.topic}")
        print(f"Status: {claim.status}")
        print(f"Confidence: {claim.confidence:.2f}")
        print(f"Text: {claim.text}")
        print(f"Tags: {', '.join(claim.tags) if claim.tags else 'None'}")
        print("-" * 40)


def handle_add_evidence(args: argparse.Namespace) -> None:
    evidence = add_evidence(
        claim_id=args.claim_id,
        source_id=args.source_id,
        snippet=args.snippet,
        location=args.location,
        relation=args.relation,
        strength=args.strength,
    )
    print(
        f"Added evidence: {evidence.id} | "
        f"claim={evidence.claim_id} | source={evidence.source_id}"
    )


def handle_list_evidence(_: argparse.Namespace) -> None:
    evidence_items = list_evidence()
    if not evidence_items:
        print("No evidence found.")
        return

    for item in evidence_items:
        print(f"ID: {item.id}")
        print(f"Claim ID: {item.claim_id}")
        print(f"Source ID: {item.source_id}")
        print(f"Relation: {item.relation}")
        print(f"Strength: {item.strength}")
        print(f"Snippet: {item.snippet}")
        print("-" * 40)


def handle_suggest_claims(args: argparse.Namespace) -> None:
    source = get_source_by_id(args.source_id)
    if source is None:
        print("Source not found.")
        return

    suggestions = suggest_claims_from_source(source)
    if args.only_new:
        suggestions = filter_new_claim_suggestions(suggestions)

    if not suggestions:
        print("No claim suggestions found.")
        return

    print(f"Source summary: {build_source_summary(source)}")
    print()

    for index, suggestion in enumerate(suggestions, start=1):
        duplicate_note = (
            f"duplicate_of={suggestion['duplicate_of']}"
            if suggestion["duplicate_of"]
            else "new"
        )
        print(
            f"{index}. {suggestion['text']}\n"
            f"   topic={suggestion['topic']} | "
            f"tags={', '.join(suggestion['tags']) if suggestion['tags'] else 'None'} | "
            f"{duplicate_note}"
        )


def handle_build_truths(_: argparse.Namespace) -> None:
    records = build_all_truth_records()
    if not records:
        print("No truth records were built.")
        return

    print(f"Built {len(records)} truth record(s).")
    for record in records:
        print(
            f"{record.id} | {record.topic} | {record.status} | "
            f"{record.confidence:.2f}"
        )


def handle_show_truths(_: argparse.Namespace) -> None:
    truths = [truth_from_dict(item) for item in load_truths()]
    if not truths:
        print("No truth records found.")
        return

    for record in truths:
        print(f"ID: {record.id}")
        print(f"Topic: {record.topic}")
        print(f"Status: {record.status}")
        print(f"Confidence: {record.confidence:.2f}")
        print(f"Summary: {record.summary}")
        print(
            f"Accepted Claims: "
            f"{', '.join(record.accepted_claim_ids) if record.accepted_claim_ids else 'None'}"
        )
        print(
            f"Conflicting Claims: "
            f"{', '.join(record.conflicting_claim_ids) if record.conflicting_claim_ids else 'None'}"
        )
        print(
            f"Rejected Claims: "
            f"{', '.join(record.rejected_claim_ids)if record.rejected_claim_ids else 'None'}"
        )
        print("-" * 40)


def handle_review_claim(args: argparse.Namespace) -> None:
    claim = get_claim_by_id(args.claim_id)
    if claim is None:
        print("Error: Claim not found.")
        return

    updated_claim = claim

    text_changed = (
        args.text is not None or
        args.topic is not None or
        args.tags is not None
    )
    if text_changed:
        updated = update_claim_text(
            claim_id=args.claim_id,
            text=args.text if args.text is not None else claim.text,
            topic=args.topic,
            tags=parse_tags(args.tags) if args.tags is not None else None,
        )
        if updated is None:
            print("Error: Failed to update claim text.")
            return
        updated_claim = updated

    status_changed = args.status is not None or args.confidence is not None
    if status_changed:
        updated = update_claim_status(
            claim_id=args.claim_id,
            status=args.status,
            confidence=args.confidence,
        )
        if updated is None:
            print("Error: Failed to update claim status.")
            return
        updated_claim = updated

    print("Updated claim:")
    print(f"ID: {updated_claim.id}")
    print(f"Text: {updated_claim.text}")
    print(f"Topic: {updated_claim.topic}")
    print(f"Status: {updated_claim.status}")
    print(f"Confidence: {updated_claim.confidence:.2f}")
    print(f"Tags: {', '.join(updated_claim.tags) if updated_claim.tags else 'None'}")
    print(f"Source IDs: {', '.join(updated_claim.source_ids) if updated_claim.source_ids else 'None'}")
    print(f"Created: {updated_claim.created_at}")
    print(f"Updated: {updated_claim.updated_at}")


def handle_review_source(args: argparse.Namespace) -> None:
    source = get_source_by_id(args.source_id)
    if source is None:
        print("Error: Source not found.")
        return

    updated_source = update_source(
        source_id=args.source_id,
        title=args.title,
        source_type=args.type,
        author=args.author,
        source_ref=args.ref,
        raw_text=args.text,
        tags=parse_tags(args.tags) if args.tags is not None else None,
    )

    if updated_source is None:
        print("Error: Failed to update source.")
        return

    print("Updated source:")
    print(f"ID: {updated_source.id}")
    print(f"Title: {updated_source.title}")
    print(f"Type: {updated_source.type}")
    print(f"Author: {updated_source.author}")
    print(f"Reference: {updated_source.source_ref or 'None'}")
    print(f"Tags: {', '.join(updated_source.tags) if updated_source.tags else 'None'}")
    print(f"Created: {updated_source.created_at}")
    print(f"Imported: {updated_source.imported_at}")
    print(f"Raw Text: {updated_source.raw_text or 'None'}")


def handle_review_evidence(args: argparse.Namespace) -> None:
    evidence = get_evidence_by_id(args.evidence_id)
    if evidence is None:
        print("Error: Evidence not found.")
        return

    updated_evidence = update_evidence(
        evidence_id=args.evidence_id,
        snippet=args.snippet,
        location=args.location,
        relation=args.relation,
        strength=args.strength,
    )

    if updated_evidence is None:
        print("Error: Failed to update evidence.")
        return

    print("Updated evidence:")
    print(f"ID: {updated_evidence.id}")
    print(f"Claim ID: {updated_evidence.claim_id}")
    print(f"Source ID: {updated_evidence.source_id}")
    print(f"Relation: {updated_evidence.relation}")
    print(f"Strength: {updated_evidence.strength}")
    print(f"Location: {updated_evidence.location or 'None'}")
    print(f"Created: {updated_evidence.created_at}")
    print(f"Snippet: {updated_evidence.snippet}")


def handle_export_summary(args: argparse.Namespace) -> None:
    export_format = args.format.lower()

    if export_format == "txt":
        path = export_truths_to_text()
    elif export_format == "md":
        path = export_truths_to_markdown()
    elif export_format == "json":
        path = export_truths_to_json()
    else:
        print("Unsupported export format. Use txt, md, or json.")
        return

    print(f"Exported truth report to: {path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Source of Truth Tool CLI"
    )
    subparsers = parser.add_subparsers(dest="command")

    add_source_parser = subparsers.add_parser("add-source", help="Add a source")
    add_source_parser.add_argument("--title", required=True, help="Source title")
    add_source_parser.add_argument("--type", required=True, help="Source type")
    add_source_parser.add_argument("--author", default="Unknown", help="Author name")
    add_source_parser.add_argument("--ref", default="", help="Source reference")
    add_source_parser.add_argument("--text", default="", help="Raw source text")
    add_source_parser.add_argument("--tags", default="", help="Comma-separated tags")
    add_source_parser.set_defaults(func=handle_add_source)

    list_sources_parser = subparsers.add_parser("list-sources", help="List all sources")
    list_sources_parser.set_defaults(func=handle_list_sources)

    get_source_parser = subparsers.add_parser("get-source", help="Show one source")
    get_source_parser.add_argument("--source-id", required=True, help="Source ID")
    get_source_parser.set_defaults(func=handle_get_source)

    review_source_parser = subparsers.add_parser(
        "review-source",
        help="Update an existing source"
    )
    review_source_parser.add_argument("--source-id", required=True, help="Source ID")
    review_source_parser.add_argument("--title", help="Updated source title")
    review_source_parser.add_argument("--type", help="Updated source type")
    review_source_parser.add_argument("--author", help="Updated author")
    review_source_parser.add_argument("--ref", help="Updated source reference")
    review_source_parser.add_argument("--text", help="Updated raw source text")
    review_source_parser.add_argument("--tags", help="Updated comma-separated tags")
    review_source_parser.set_defaults(func=handle_review_source)

    search_sources_parser = subparsers.add_parser("search-sources", help="Search sources")
    search_sources_parser.add_argument("keyword", help="Keyword to search for")
    search_sources_parser.set_defaults(func=handle_search_sources)

    add_claim_parser = subparsers.add_parser("add-claim", help="Add a claim")
    add_claim_parser.add_argument("--text", required=True, help="Claim text")
    add_claim_parser.add_argument("--topic", default="general", help="Claim topic")
    add_claim_parser.add_argument("--status", default="needs_review", help="Claim status")
    add_claim_parser.add_argument(
        "--confidence", type=float, default=0.5, help="Initial confidence"
    )
    add_claim_parser.add_argument("--tags", default="", help="Comma-separated tags")
    add_claim_parser.add_argument(
        "--source-ids", default="", help="Comma-separated linked source IDs"
    )
    add_claim_parser.set_defaults(func=handle_add_claim)

    list_claims_parser = subparsers.add_parser("list-claims", help="List all claims")
    list_claims_parser.set_defaults(func=handle_list_claims)

    get_claim_parser = subparsers.add_parser("get-claim", help="Show one claim")
    get_claim_parser.add_argument("--claim-id", required=True, help="Claim ID")
    get_claim_parser.set_defaults(func=handle_get_claim)


    get_evidence_parser = subparsers.add_parser("get-evidence", help="Show one evidence record")
    get_evidence_parser.add_argument("--evidence-id", required=True, help="Evidence ID")
    get_evidence_parser.set_defaults(func=handle_get_evidence)

    review_evidence_parser = subparsers.add_parser(
        "review-evidence",
        help="Update an existing evidence record"
    )
    review_evidence_parser.add_argument("--evidence-id", required=True, help="Evidence ID")
    review_evidence_parser.add_argument("--snippet", help="Updated evidence snippet")
    review_evidence_parser.add_argument("--location", help="Updated source location")
    review_evidence_parser.add_argument("--relation", help="Updated relation")
    review_evidence_parser.add_argument(
        "--strength",
        type=int,
        help="Updated strength from 1 to 5"
    )
    review_evidence_parser.set_defaults(func=handle_review_evidence)

    search_claims_parser = subparsers.add_parser("search-claims", help="Search claims")
    search_claims_parser.add_argument("keyword", help="Keyword to search for")
    search_claims_parser.set_defaults(func=handle_search_claims)

    review_claim_parser = subparsers.add_parser(
        "review-claim",
        help="Update an existing claim"
    )
    review_claim_parser.add_argument("--claim-id", required=True, help="Claim ID")
    review_claim_parser.add_argument("--text", help="Updated claim text")
    review_claim_parser.add_argument("--topic", help="Updated topic")
    review_claim_parser.add_argument("--tags", help="Updated comma-separated tags")
    review_claim_parser.add_argument("--status", help="Updated status")
    review_claim_parser.add_argument(
        "--confidence",
        type=float,
        help="Updated confidence from 0.0 to 1.0"
    )
    review_claim_parser.set_defaults(func=handle_review_claim)

    add_evidence_parser = subparsers.add_parser("add-evidence", help="Add evidence")
    add_evidence_parser.add_argument("--claim-id", required=True, help="Claim ID")
    add_evidence_parser.add_argument("--source-id", required=True, help="Source ID")
    add_evidence_parser.add_argument("--snippet", required=True, help="Evidence snippet")
    add_evidence_parser.add_argument("--location", default="", help="Source location")
    add_evidence_parser.add_argument(
        "--relation",
        default="supports",
        help="Relation: supports, contradicts, or mentions",
    )
    add_evidence_parser.add_argument(
        "--strength", type=int, default=3, help="Evidence strength from 1 to 5"
    )
    add_evidence_parser.set_defaults(func=handle_add_evidence)

    list_evidence_parser = subparsers.add_parser("list-evidence", help="List all evidence")
    list_evidence_parser.set_defaults(func=handle_list_evidence)

    suggest_claims_parser = subparsers.add_parser(
        "suggest-claims", help="Suggest claims from a source"
    )
    suggest_claims_parser.add_argument("--source-id", required=True, help="Source ID")
    suggest_claims_parser.add_argument(
        "--only-new",
        action="store_true",
        help="Show only non-duplicate claim suggestions",
    )
    suggest_claims_parser.set_defaults(func=handle_suggest_claims)

    build_truths_parser = subparsers.add_parser(
        "build-truths", help="Evaluate claims and build truth records"
    )
    build_truths_parser.set_defaults(func=handle_build_truths)

    show_truths_parser = subparsers.add_parser("show-truths", help="Show truth records")
    show_truths_parser.set_defaults(func=handle_show_truths)

    export_summary_parser = subparsers.add_parser(
        "export-summary", help="Export truth report"
    )
    export_summary_parser.add_argument(
        "--format",
        default="txt",
        help="Export format: txt, md, or json",
    )
    export_summary_parser.set_defaults(func=handle_export_summary)

    return parser


def run_cli() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not hasattr(args, "func"):
        parser.print_help()
        return

    try:
        args.func(args)
    except ValueError as error:
        print(f"Error: {error}")
