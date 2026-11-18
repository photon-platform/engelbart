"""Command-line interface for ``photon_platform.engelbart``."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from .catalog import compute_archive_stats, load_works_catalog
from .harvester import harvest_dougengelbart_archive
from .systems import get_engelbart_systems

__all__ = [
    "build_parser",
    "main",
    "run",
]

_REPO_ROOT = Path(__file__).resolve().parents[3]


def build_parser() -> argparse.ArgumentParser:
    """Construct the ``engelbart`` command-line argument parser.

    Returns:
        Configured :class:`argparse.ArgumentParser` instance.
    """
    parser = argparse.ArgumentParser(
        prog="engelbart",
        description=(
            "Douglas C. Engelbart • Augmenting Human Intellect, NLS/AUGMENT "
            "& Bootstrapping • semantic digital archive"
        ),
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("summary", help="Display corpus statistics across harvested Engelbart works.")

    works_p = sub.add_parser("works", help="List cataloged Engelbart works and AUGMENT IDs.")
    works_p.add_argument("--category", default=None, help="Filter works by category slug.")

    sub.add_parser(
        "systems",
        help="List Engelbart's six generations of information-organization systems.",
    )

    harvest_p = sub.add_parser(
        "harvest",
        help="Mirror dougengelbart.org publications, PDFs, manuals, and rebuild catalogs.",
    )
    harvest_p.add_argument(
        "--force",
        action="store_true",
        help="Re-download files even if already cached in resources/mirror/.",
    )
    harvest_p.add_argument(
        "--root",
        type=Path,
        default=_REPO_ROOT,
        help="Override repository root directory.",
    )
    return parser


def _print_summary() -> None:
    """Print high-level Engelbart archive metrics."""
    stats = compute_archive_stats()
    mb = stats.total_mirror_bytes / (1024 * 1024)
    print("PHOTON • engelbart — Archive Summary")
    print(f"  Primary Works Cataloged:   {stats.total_works}")
    print(f"  Mirrored HTML Editions:    {stats.mirrored_html_works}")
    print(f"  Mirrored Archival PDFs:    {stats.mirrored_pdf_works}")
    print(f"  Mirrored Site/Doc Pages:   {stats.total_site_pages}")
    print(f"  Purple Number Statements:  {stats.total_purple_statements:,}")
    print(f"  Local Mirror Size:         {mb:.2f} MB")


def run(argv: Sequence[str] | None = None) -> int:
    """Execute the ``engelbart`` command-line workflow.

    Args:
        argv: Optional sequence of CLI arguments (defaults to empty list when ``None``).

    Returns:
        Exit code (``0`` on success).
    """
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else [])

    if args.command in (None, "summary"):
        _print_summary()
        return 0

    if args.command == "works":
        works = load_works_catalog()
        if args.category:
            works = [w for w in works if w.category == args.category]
        for w in works:
            jid = f" ({w.journal_id})" if w.journal_id else ""
            print(f"[{w.year or '----'}] {w.category:11s} | {w.title}{jid}")
        return 0

    if args.command == "systems":
        for sys_spec in get_engelbart_systems():
            print(f"{sys_spec.era:9s} | {sys_spec.name}")
            print(f"            Unit: {sys_spec.unit_of_thought}")
            print(f"            PHOTON: {sys_spec.photon_counterpart}")
        return 0

    if args.command == "harvest":
        works, pages = harvest_dougengelbart_archive(args.root, force=bool(args.force))
        print(
            f"Harvest complete: {len(works)} primary works and "
            f"{len(pages)} site/manual pages cataloged."
        )
        return 0

    return 0


def main() -> None:
    """Console-script entry point."""
    raise SystemExit(run())
