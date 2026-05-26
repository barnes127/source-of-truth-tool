from typing import List, Optional

from models import Source, source_from_dict
from storage import load_sources, save_sources, generate_id


def add_source(
    title: str,
    source_type: str,
    author: str = "Unknown",
    source_ref: str = "",
    raw_text: str = "",
    tags: Optional[List[str]] = None,
) -> Source:
    """Create and store a new source."""
    sources = load_sources()
    source_id = generate_id("src", sources)

    clean_title = title.strip()
    clean_type = source_type.strip().lower()
    clean_author = author.strip() if author.strip() else "Unknown"
    clean_source_ref = source_ref.strip()
    clean_raw_text = raw_text.strip()
    clean_tags = [tag.strip().lower() for tag in (tags or []) if tag.strip()]

    if not clean_title:
        raise ValueError("Source title cannot be empty.")
    if not clean_type:
        raise ValueError("Source type cannot be empty.")

    new_source = Source(
        id=source_id,
        title=clean_title,
        type=clean_type,
        author=clean_author,
        source_ref=clean_source_ref,
        raw_text=clean_raw_text,
        tags=clean_tags,
    )

    sources.append(new_source.to_dict())
    save_sources(sources)
    return new_source


def list_sources() -> List[Source]:
    """Return all stored sources as Source objects."""
    return [source_from_dict(item) for item in load_sources()]


def get_source_by_id(source_id: str) -> Optional[Source]:
    """Return a single source by ID, or None if not found."""
    for item in load_sources():
        if item.get("id") == source_id:
            return source_from_dict(item)
    return None


def search_sources(keyword: str) -> List[Source]:
    """
    Search sources by keyword across title, author,
    type, raw_text, and tags.
    """
    keyword = keyword.strip().lower()
    if not keyword:
        return []

    matches = []

    for item in load_sources():
        searchable_text = " ".join(
            [
                item.get("title", ""),
                item.get("author", ""),
                item.get("type", ""),
                item.get("raw_text", ""),
                " ".join(item.get("tags", [])),
            ]
        ).lower()

        if keyword in searchable_text:
            matches.append(source_from_dict(item))

    return matches

def update_source(
    source_id: str,
    title: Optional[str] = None,
    source_type: Optional[str] = None,
    author: Optional[str] = None,
    source_ref: Optional[str] = None,
    raw_text: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> Optional[Source]:
    """Update an existing source and return the updated object."""
    sources = load_sources()

    for item in sources:
        if item.get("id") == source_id:
            if title is not None:
                clean_title = title.strip()
                if not clean_title:
                    return None
                item["title"] = clean_title

            if source_type is not None:
                clean_type = source_type.strip().lower()
                if not clean_type:
                    return None
                item["type"] = clean_type

            if author is not None:
                item["author"] = author.strip() if author.strip() else "Unknown"

            if source_ref is not None:
                item["source_ref"] = source_ref.strip()

            if raw_text is not None:
                item["raw_text"] = raw_text.strip()

            if tags is not None:
                item["tags"] = [tag.strip().lower() for tag in tags if tag.strip()]

            save_sources(sources)
            return source_from_dict(item)

    return None
