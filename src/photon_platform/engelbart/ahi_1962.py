"""Parser and Book Codex builder for Engelbart's 1962 Augmenting Human Intellect (AUGMENT,3906,)."""

from __future__ import annotations

import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

from .catalog import StatementNode

__all__ = [
    "AHI_SECTIONS",
    "build_ahi_codex_rst",
    "count_purple_statements",
    "parse_augment_html_statements",
]

_SID_PATTERN = re.compile(r"^[0-9]+(?:[a-z]+[0-9]*)*$")

AHI_SECTIONS: tuple[tuple[str, tuple[str, ...], str, str], ...] = (
    (
        "00-frontmatter",
        ("0", "9", "10"),
        "Abstract & Foreword",
        "Original October 1962 SRI Summary Report abstract (9) and foreword (10) "
        "for Contract AF 49(638)-1024.",
    ),
    (
        "01-introduction",
        ("1",),
        "I. Introduction & The Augmented Architect",
        "General orientation (1a), the 1962 'Augmented Architect' & his 'clerk' (1a10–1a19), "
        "and study objectives (1b).",
    ),
    (
        "02-conceptual-framework",
        ("2",),
        "II. Conceptual Framework (H-LAM/T)",
        "Augmentation means, process & repertoire hierarchies, executive capability, "
        "synergism, and detailed H-LAM/T system architecture.",
    ),
    (
        "03-examples-and-discussion",
        ("3",),
        "III. Examples and Discussion",
        "Vannevar Bush's Memex, optical-coincidence slip-card indexing, symbol-structuring "
        "evolution, and the fictional 'Joe' dialogue walkthrough.",
    ),
    (
        "04-research-recommendations",
        ("4",),
        "IV. Research Recommendations",
        "Bootstrapping strategy: equipping the augmentation research laboratory itself "
        "with real-time CRT workstations and programmer tools first.",
    ),
    (
        "05-summary",
        ("5",),
        "V. Summary",
        "Condensed synthesis of the H-LAM/T hypothesis, capability hierarchy redesign, "
        "and guided evolutionary research program.",
    ),
    (
        "06-conclusions",
        ("6",),
        "VI. Conclusions",
        "Core strategic conclusions on composite human-machine intellectual effectiveness "
        "and prototype workstation priorities.",
    ),
    (
        "07-endnotes-and-references",
        ("7", "8", "11"),
        "Endnotes, References & Illustrations",
        "Authorial notes (7), cited 1945–1962 literature including Bush and Licklider (8), "
        "and list of figures (11).",
    ),
)


def _sid_depth(sid: str) -> int:
    """Compute structural tree depth of an NLS statement identifier (e.g. ``1a11`` -> ``3``)."""
    groups = re.findall(r"[0-9]+|[a-z]+", sid)
    return max(1, len(groups))


def _sid_root_number(sid: str) -> str:
    """Return leading integer section token of a statement identifier (e.g. ``10a1`` -> ``10``)."""
    match = re.match(r"^([0-9]+)", sid)
    return match.group(1) if match else ""


class _AugmentStatementParser(HTMLParser):
    """Extract Purple Number statement blocks from AUGMENT-to-HTML (a2h) documents."""

    def __init__(self) -> None:
        super().__init__()
        self._in_script_or_style = False
        self._in_heading = False
        self._in_block = False
        self._heading_buf: list[str] = []
        self._block_buf: list[str] = []
        self._current_heading = "Frontmatter"
        self._block_sid: str = ""
        self._seen_sids: set[str] = set()
        self.nodes: list[StatementNode] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        low = tag.lower()
        if low in ("script", "style"):
            self._in_script_or_style = True
            return
        if low in ("h1", "h2", "h3", "h4"):
            self._flush_block()
            self._in_heading = True
            self._heading_buf = []
        elif low in ("p", "li", "dd", "blockquote"):
            self._flush_block()
            self._in_block = True
            self._block_buf = []
            self._block_sid = ""

        for candidate in (attr_map.get("name"), attr_map.get("id")):
            if candidate and _SID_PATTERN.match(candidate.strip()):
                if self._in_block and not self._block_sid:
                    self._block_sid = candidate.strip()

        if low == "a":
            href = attr_map.get("href") or ""
            if "#" in href:
                frag = href.rsplit("#", 1)[-1].strip()
                if _SID_PATTERN.match(frag) and self._in_block:
                    self._block_sid = frag

    def handle_endtag(self, tag: str) -> None:
        low = tag.lower()
        if low in ("script", "style"):
            self._in_script_or_style = False
            return
        if low in ("h1", "h2", "h3", "h4") and self._in_heading:
            self._in_heading = False
            raw_h = re.sub(r"\s+", " ", "".join(self._heading_buf)).strip()
            raw_h = re.sub(r"\s+[0-9]+(?:[a-z]+[0-9]*)*$", "", raw_h).strip()
            if raw_h:
                self._current_heading = raw_h
        elif low in ("p", "li", "dd", "blockquote") and self._in_block:
            self._flush_block()

    def handle_data(self, data: str) -> None:
        if self._in_script_or_style:
            return
        if self._in_heading:
            self._heading_buf.append(data)
        elif self._in_block:
            self._block_buf.append(data)

    def _flush_block(self) -> None:
        if not self._in_block:
            return
        self._in_block = False
        sid = self._block_sid
        if not sid or sid in self._seen_sids:
            return
        text = html.unescape(re.sub(r"\s+", " ", "".join(self._block_buf)).strip())
        suffix_pat = re.compile(rf"(?:\s*\[?{re.escape(sid)}\]?)+$")
        text = suffix_pat.sub("", text).strip()
        if len(text) < 12:
            return
        self._seen_sids.add(sid)
        self.nodes.append(
            StatementNode(
                sid=sid,
                depth=_sid_depth(sid),
                heading=self._current_heading,
                text=text,
            )
        )


def count_purple_statements(html_text: str) -> int:
    """Count distinct hierarchical Purple Number anchors in an HTML document.

    Args:
        html_text: Raw HTML content from ``dougengelbart.org``.

    Returns:
        Count of unique statement identifiers (e.g. ``1a1``, ``2b3``).
    """
    found: set[str] = set()
    for match in re.finditer(
        r'(?:name|id)=["\']([1-9][0-9]*(?:[a-z]+[0-9]*)*)["\']',
        html_text,
    ):
        found.add(match.group(1))
    for match in re.finditer(r'#([1-9][0-9]*(?:[a-z]+[0-9]*)*)["\']', html_text):
        found.add(match.group(1))
    return len(found)


def parse_augment_html_statements(html_text: str) -> list[StatementNode]:
    """Parse ordered Purple Number statements from an AUGMENT HTML publication.

    Args:
        html_text: Raw HTML string of ``augment-3906.html`` or sibling ``pubs/*.html``.

    Returns:
        Ordered list of :class:`StatementNode` items.
    """
    parser = _AugmentStatementParser()
    parser.feed(html_text)
    parser._flush_block()
    return parser.nodes


def _escape_rst_inline(text: str) -> str:
    """Sanitize extracted plain text so inline RST characters never trigger warnings."""
    cleaned = text.replace("\\", "\\\\")
    cleaned = cleaned.replace("`", "'")
    cleaned = cleaned.replace("*", "\\*")
    cleaned = cleaned.replace("_", "\\_")
    cleaned = cleaned.replace("|", "\\|")
    return cleaned


def build_ahi_codex_rst(
    statements: list[StatementNode],
    repo_root: Path,
) -> list[Path]:
    """Write ``statements.json`` and multi-chapter ``:layout: book`` RST files for AHI (1962).

    Args:
        statements: Parsed :class:`StatementNode` list from ``augment-3906.html``.
        repo_root: Root path of ``photon-platform/engelbart``.

    Returns:
        List of generated file paths.
    """
    written: list[Path] = []
    stmt_json = repo_root / "resources" / "augment_3906" / "statements.json"
    stmt_json.parent.mkdir(parents=True, exist_ok=True)
    stmt_json.write_text(
        json.dumps(
            {
                "work_id": "AUGMENT,3906,",
                "report_number": "AFOSR-3223",
                "date": "1962-10",
                "title": "Augmenting Human Intellect: A Conceptual Framework",
                "author": "Douglas C. Engelbart",
                "statement_count": len(statements),
                "statements": [s.to_dict() for s in statements],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    written.append(stmt_json)

    codex_dir = repo_root / "docsrc" / "augment_3906"
    codex_dir.mkdir(parents=True, exist_ok=True)

    for order_idx, (slug, prefixes, title, summary) in enumerate(AHI_SECTIONS, start=1):
        unit_dir = codex_dir / slug
        unit_dir.mkdir(parents=True, exist_ok=True)

        sec_nodes = [n for n in statements if _sid_root_number(n.sid) in prefixes]
        loc_label = ",".join(prefixes)

        lines: list[str] = [
            ":layout: book",
            ":type: chapter",
            f":order: {order_idx}",
            f":title: {title}",
            f":nav_title: {title}",
            f":breadcrumb_title: {title}",
            f":excerpt: {summary}",
        ]
        if slug == "01-introduction":
            lines.append(":tracks: English=index.rst, Notes=commentary.rst")
        lines.extend(
            [
                "",
                f".. _ahi-{slug}:",
                "",
                "=" * len(title),
                title,
                "=" * len(title),
                "",
                f".. rubric:: {summary}",
                "",
                f"| **NLS Journal Locator:** ``(AUGMENT,3906,{loc_label})``",
                f"| **Statements in Section:** {len(sec_nodes)} hierarchical Purple Number nodes",
                "",
            ]
        )

        last_heading = ""
        for node in sec_nodes:
            if node.heading and node.heading != last_heading and node.heading != "Frontmatter":
                last_heading = node.heading
                clean_h = _escape_rst_inline(node.heading)
                lines.extend(
                    [
                        clean_h,
                        "-" * len(clean_h),
                        "",
                    ]
                )
            safe_body = _escape_rst_inline(node.text)
            lines.extend(
                [
                    f".. _ahi-{node.sid}:",
                    "",
                    f"**[{node.sid}]** {safe_body}",
                    "",
                ]
            )

        chapter_path = unit_dir / "index.rst"
        chapter_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        written.append(chapter_path)

    comm_title = "Commentary: From the 1962 'Augmented Architect' to Mount Angel (2026)"
    comm_lines = [
        ":layout: book",
        f":title: {comm_title}",
        f":nav_title: {comm_title}",
        ":breadcrumb_title: Notes",
        ":tracks: English=index.rst, Notes=commentary.rst",
        "",
        ".. _ahi-01-commentary:",
        "",
        "=" * len(comm_title),
        comm_title,
        "=" * len(comm_title),
        "",
        ".. rubric:: Six Decades of the 'Clerk' — "
        "SRI Menlo Park (1962) to Mount Angel Bluff (2026)",
        "",
        "In statements :ref:`[1a10] <ahi-1a10>` through :ref:`[1a19] <ahi-1a19>`, "
        "Douglas Engelbart chose **architecture**—not accounting or ballistic tables—as his "
        "inaugural concrete picture of an augmented human intellect.",
        "",
        "Line-by-Line Concordance with Modern Voice-Driven Modeling",
        "----------------------------------------------------------",
        "",
        "1. **The Workstation & the 'Clerk' (`[1a11]`)**:",
        "   Engelbart names the architect's computer partner his **\"clerk\"**—the direct "
        "   etymological inspiration for ``photon-platform/clerk``. Where 1962 required a "
        "   one-handed chord keyset and light-pen pointer, today's executive dialogue occurs "
        "   primarily through **spoken natural language** coupled to specialized agent skills.",
        "2. **Steep Hillside Contours & Survey Datum (`[1a12]`–`[1a13]`)**:",
        "   Engelbart's fictional architect loads survey contours of a *steep hillside building "
        "   site* and establishes reference lines. In ``phiarchitect/mountangel``, Alvar Aalto's "
        "   1970 Mount Angel Abbey Library—stepping down the north bluff—was registered from 47 "
        "   archival drawing sheets onto a single 3D origin (Working Point #4 on Level 3, grid "
        "   line 6) with automated SVG overlay proofs.",
        "3. **Parametric Slabs, Curved Surfaces & Catalog Recall (`[1a14]`–`[1a15]`)**:",
        "   Engelbart describes specifying floor slabs, walls, planes, and curved surfaces while "
        "   querying catalog standards. In Mount Angel, modular Python builders in **IngeTrazo** "
        "   generated a watertight 134,737-face assembly across site terrain, retaining walls, "
        "   the fan-shaped reading room, sloped roof tiers, and north daylight scoop in two days.",
        "4. **Interior Slices, Custom Fixtures & Midsummer Sun Angles (`[1a16]`)**:",
        "   Statement :ref:`[1a16] <ahi-1a16>` predicts slicing the interior, inspecting custom "
        "   fixtures in situ, and computing exact seasonal solar angles. The Mount Angel WebGL2 "
        "   model provides live architectural section cuts, custom Artek seating and parapet "
        "   mushroom lamps built from photographs, and continuous day/hour sun-path simulation.",
        "5. **The Living Design Manual (`[1a18]`)**:",
        "   Statement :ref:`[1a18] <ahi-1a18>` envisions storing both the 3D geometry and its "
        "   interlinked *\"thought structure\"* as an interactive design manual that clients, "
        "   builders, and visitors can navigate directly—realized today as a zero-install browser "
        "   archive and printable Abbey visitor guide.",
        "",
        ".. seealso::",
        "",
        "   Read the full illustrated case study and 14-capability audit in "
        ":ref:`The Augmented Architect: 1962 Prophecy Meets Mount Angel "
        "<augmented-architect-story>`.",
        "",
    ]
    comm_path = codex_dir / "01-introduction" / "commentary.rst"
    comm_path.write_text("\n".join(comm_lines), encoding="utf-8")
    written.append(comm_path)

    return written
