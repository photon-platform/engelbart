"""Tests for ``photon_platform.engelbart``."""

from __future__ import annotations

from pathlib import Path

import pytest

from photon_platform.engelbart import (
    __version__,
    compute_archive_stats,
    count_purple_statements,
    get_engelbart_systems,
    load_works_catalog,
    parse_augment_html_statements,
    run,
)
from photon_platform.engelbart.ahi_1962 import build_ahi_codex_rst


def test_version_and_cli() -> None:
    """Verify semantic version and zero-argument CLI execution."""
    assert __version__ == "0.1.0"
    assert run([]) == 0
    assert run(["systems"]) == 0
    assert run(["works"]) == 0


def test_cli_help_exits_cleanly() -> None:
    """Verify ``--help`` exits cleanly with code ``0``."""
    with pytest.raises(SystemExit) as exc_info:
        run(["--help"])
    assert exc_info.value.code == 0


def test_systems_taxonomy_completeness() -> None:
    """Verify all six generations of Engelbart's information systems are defined."""
    systems = get_engelbart_systems()
    assert len(systems) == 6
    slugs = [s.slug for s in systems]
    assert "peek-a-boo-slips" in slugs
    assert "nls-structured-files" in slugs
    assert "nls-journal-nic" in slugs
    assert "abc-codiak-ohs" in slugs


def test_purple_number_parser_and_codex_builder(tmp_path: Path) -> None:
    """Verify Purple Number extraction and RST codex emission on synthetic AHI HTML."""
    sample_html = """
    <html><body>
      <h1>A. GENERAL <a name="1a"></a></h1>
      <p><a name="1a11"></a>Let us consider an augmented architect at work,
      assisted by a computer (his "clerk"). <a href="#1a11">1a11</a></p>
      <h2>B. BASIC PERSPECTIVE <a name="2b"></a></h2>
      <p id="2b1">Individuals operate within an H-LAM/T system. [2b1]</p>
    </body></html>
    """
    assert count_purple_statements(sample_html) >= 2
    nodes = parse_augment_html_statements(sample_html)
    assert len(nodes) == 2
    assert nodes[0].sid == "1a11"
    assert "clerk" in nodes[0].text
    assert nodes[1].sid == "2b1"

    written = build_ahi_codex_rst(nodes, tmp_path)
    assert (tmp_path / "resources" / "augment_3906" / "statements.json").is_file()
    front = tmp_path / "docsrc" / "augment_3906" / "00-frontmatter" / "index.rst"
    intro = tmp_path / "docsrc" / "augment_3906" / "01-introduction" / "index.rst"
    assert front.is_file()
    assert intro.is_file()
    assert ":tracks: Paper: index | Summary: summary" in front.read_text(encoding="utf-8")
    assert ":tracks: Paper: index | Summary: summary" in intro.read_text(encoding="utf-8")
    assert len(written) == 9


def test_catalog_stats_consistency() -> None:
    """Verify archive stats computation works whether catalog is empty or populated."""
    works = load_works_catalog()
    stats = compute_archive_stats(works=works)
    assert stats.total_works == len(works)
