"""Structured catalog models and loaders for the Douglas C. Engelbart archive."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

__all__ = [
    "ArchiveStats",
    "EngelbartWork",
    "SitePageRecord",
    "StatementNode",
    "compute_archive_stats",
    "load_ahi_statements",
    "load_site_catalog",
    "load_works_catalog",
]

_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_WORKS_PATH = _REPO_ROOT / "resources" / "works_catalog.json"
_DEFAULT_SITE_PATH = _REPO_ROOT / "resources" / "site_catalog.json"
_DEFAULT_AHI_PATH = _REPO_ROOT / "resources" / "augment_3906" / "statements.json"


@dataclass(frozen=True, slots=True)
class EngelbartWork:
    """Metadata and mirror provenance for a primary work by Douglas C. Engelbart."""

    slug: str
    title: str
    year: str
    category: str
    journal_id: str = ""
    bib_locus: str = ""
    html_url: str = ""
    pdf_url: str = ""
    external_urls: tuple[str, ...] = ()
    html_mirror_rel: str = ""
    pdf_mirror_rel: str = ""
    html_sha256: str = ""
    pdf_sha256: str = ""
    html_bytes: int = 0
    pdf_bytes: int = 0
    statement_count: int = 0
    tags: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        """Serialize this work record into a JSON-compatible dictionary.

        Returns:
            JSON-serializable dictionary representation.
        """
        data = asdict(self)
        data["external_urls"] = list(self.external_urls)
        data["tags"] = list(self.tags)
        return data


@dataclass(frozen=True, slots=True)
class SitePageRecord:
    """Catalog entry for a conceptual, historical, or manual page on dougengelbart.org."""

    slug: str
    title: str
    section: str
    url: str
    mirror_rel: str = ""
    sha256: str = ""
    size_bytes: int = 0
    statement_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        """Serialize this site page record into a JSON-compatible dictionary.

        Returns:
            JSON-serializable dictionary representation.
        """
        return asdict(self)


@dataclass(frozen=True, slots=True)
class StatementNode:
    """Hierarchical NLS / Purple Number statement extracted from an Augment publication."""

    sid: str
    depth: int
    heading: str
    text: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize this statement node into a JSON-compatible dictionary.

        Returns:
            JSON-serializable dictionary representation.
        """
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ArchiveStats:
    """Aggregate statistics across the cataloged Engelbart corpus."""

    total_works: int
    mirrored_html_works: int
    mirrored_pdf_works: int
    total_site_pages: int
    total_purple_statements: int
    total_mirror_bytes: int
    by_category: dict[str, int]


def load_works_catalog(catalog_path: Path | None = None) -> list[EngelbartWork]:
    """Load the master catalog of Engelbart works from ``resources/works_catalog.json``.

    Args:
        catalog_path: Optional override path to ``works_catalog.json``.

    Returns:
        Ordered list of :class:`EngelbartWork` records.
    """
    target = catalog_path or _DEFAULT_WORKS_PATH
    if not target.is_file():
        return []
    payload = json.loads(target.read_text(encoding="utf-8"))
    raw_items = payload.get("works", []) if isinstance(payload, dict) else []
    return [
        EngelbartWork(
            slug=str(item["slug"]),
            title=str(item["title"]),
            year=str(item.get("year", "")),
            category=str(item.get("category", "article")),
            journal_id=str(item.get("journal_id", "")),
            bib_locus=str(item.get("bib_locus", "")),
            html_url=str(item.get("html_url", "")),
            pdf_url=str(item.get("pdf_url", "")),
            external_urls=tuple(str(u) for u in item.get("external_urls", [])),
            html_mirror_rel=str(item.get("html_mirror_rel", "")),
            pdf_mirror_rel=str(item.get("pdf_mirror_rel", "")),
            html_sha256=str(item.get("html_sha256", "")),
            pdf_sha256=str(item.get("pdf_sha256", "")),
            html_bytes=int(item.get("html_bytes", 0)),
            pdf_bytes=int(item.get("pdf_bytes", 0)),
            statement_count=int(item.get("statement_count", 0)),
            tags=tuple(str(t) for t in item.get("tags", [])),
        )
        for item in raw_items
    ]


def load_site_catalog(site_path: Path | None = None) -> list[SitePageRecord]:
    """Load mirrored conceptual and archival site pages from ``resources/site_catalog.json``.

    Args:
        site_path: Optional override path to ``site_catalog.json``.

    Returns:
        Ordered list of :class:`SitePageRecord` records.
    """
    target = site_path or _DEFAULT_SITE_PATH
    if not target.is_file():
        return []
    payload = json.loads(target.read_text(encoding="utf-8"))
    raw_pages = payload.get("pages", []) if isinstance(payload, dict) else []
    return [
        SitePageRecord(
            slug=str(item["slug"]),
            title=str(item["title"]),
            section=str(item.get("section", "Archive")),
            url=str(item["url"]),
            mirror_rel=str(item.get("mirror_rel", "")),
            sha256=str(item.get("sha256", "")),
            size_bytes=int(item.get("size_bytes", 0)),
            statement_count=int(item.get("statement_count", 0)),
        )
        for item in raw_pages
    ]


def load_ahi_statements(statements_path: Path | None = None) -> list[StatementNode]:
    """Load hierarchical Purple Number statements for the 1962 AHI report (``AUGMENT,3906,``).

    Args:
        statements_path: Optional override path to ``statements.json``.

    Returns:
        Ordered list of :class:`StatementNode` objects.
    """
    target = statements_path or _DEFAULT_AHI_PATH
    if not target.is_file():
        return []
    payload = json.loads(target.read_text(encoding="utf-8"))
    raw_nodes = payload.get("statements", []) if isinstance(payload, dict) else []
    return [
        StatementNode(
            sid=str(node["sid"]),
            depth=int(node.get("depth", 1)),
            heading=str(node.get("heading", "")),
            text=str(node.get("text", "")),
        )
        for node in raw_nodes
    ]


def compute_archive_stats(
    works: list[EngelbartWork] | None = None,
    pages: list[SitePageRecord] | None = None,
) -> ArchiveStats:
    """Compute aggregate metrics across cataloged works and mirrored site pages.

    Args:
        works: Optional pre-loaded list of works.
        pages: Optional pre-loaded list of site pages.

    Returns:
        Populated :class:`ArchiveStats` summary.
    """
    resolved_works = works if works is not None else load_works_catalog()
    resolved_pages = pages if pages is not None else load_site_catalog()

    by_cat: dict[str, int] = {}
    for work in resolved_works:
        by_cat[work.category] = by_cat.get(work.category, 0) + 1

    html_count = sum(1 for w in resolved_works if w.html_mirror_rel)
    pdf_count = sum(1 for w in resolved_works if w.pdf_mirror_rel)
    stmt_total = sum(w.statement_count for w in resolved_works) + sum(
        p.statement_count for p in resolved_pages
    )
    bytes_total = sum(w.html_bytes + w.pdf_bytes for w in resolved_works) + sum(
        p.size_bytes for p in resolved_pages
    )
    return ArchiveStats(
        total_works=len(resolved_works),
        mirrored_html_works=html_count,
        mirrored_pdf_works=pdf_count,
        total_site_pages=len(resolved_pages),
        total_purple_statements=stmt_total,
        total_mirror_bytes=bytes_total,
        by_category=by_cat,
    )
