"""Public package interface for ``photon_platform.engelbart``."""

from __future__ import annotations

from .ahi_1962 import AHI_SECTIONS, count_purple_statements, parse_augment_html_statements
from .app import main, run
from .catalog import (
    ArchiveStats,
    EngelbartWork,
    SitePageRecord,
    StatementNode,
    compute_archive_stats,
    load_ahi_statements,
    load_site_catalog,
    load_works_catalog,
)
from .systems import AugmentationSystemSpec, get_engelbart_systems

__version__ = "0.1.0"

__all__ = [
    "AHI_SECTIONS",
    "ArchiveStats",
    "AugmentationSystemSpec",
    "EngelbartWork",
    "SitePageRecord",
    "StatementNode",
    "__version__",
    "compute_archive_stats",
    "count_purple_statements",
    "get_engelbart_systems",
    "load_ahi_statements",
    "load_site_catalog",
    "load_works_catalog",
    "main",
    "parse_augment_html_statements",
    "run",
]
