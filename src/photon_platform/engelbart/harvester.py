"""Harvester and catalog builder for bringing down the dougengelbart.org corpus."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import ssl
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from pathlib import Path

from .ahi_1962 import build_ahi_codex_rst, count_purple_statements, parse_augment_html_statements
from .catalog import EngelbartWork, SitePageRecord

__all__ = [
    "build_archive_rst",
    "harvest_dougengelbart_archive",
]

_BASE_URL = "https://www.dougengelbart.org/"
_USER_AGENT = "PHOTON-Clerk-Archivist/0.1 (+https://github.com/photon-platform/engelbart)"

_SEED_URLS: tuple[tuple[str, str], ...] = (
    ("bibliography-summary", "https://www.dougengelbart.org/library/bibliography-summary.html"),
    ("sitemap", "https://www.dougengelbart.org/site/index.php?option=com_joomap&Itemid=28"),
    ("engelbart-archives", "https://www.dougengelbart.org/library/engelbart-archives.html"),
    ("nls-user-docs", "https://www.dougengelbart.org/library/content/view/107"),
    ("demos-catalog", "https://www.dougengelbart.org/library/demos.html"),
    ("about-1962-manifesto", "https://www.dougengelbart.org/library/about-1962-manifesto.html"),
    ("about-augment", "https://www.dougengelbart.org/about/augment.html"),
    ("1968-demo", "https://www.dougengelbart.org/firsts/dougs-1968-demo.html"),
    ("paradigm-map", "https://www.dougengelbart.org/vision/paradigm-map.html"),
    ("dce-bio", "https://www.dougengelbart.org/about/dce-bio.html"),
    ("books", "https://www.dougengelbart.org/library/books.html"),
    ("slides", "https://www.dougengelbart.org/library/slides.html"),
)

_JOURNAL_RE = re.compile(r"\(([A-Z]+,[0-9]+,)\)")
_YEAR_RE = re.compile(r"\b(19[5-9][0-9]|20[0-2][0-9])\b")


def _slugify(value: str) -> str:
    """Convert an arbitrary title or path into a clean kebab-case identifier."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return cleaned[:80] or "item"


def _normalize_dei_url(raw_url: str, page_url: str = _BASE_URL) -> str:
    """Resolve and canonicalize a dougengelbart.org URL (enforcing HTTPS, stripping fragments)."""
    cleaned = html.unescape(raw_url).strip()
    if not cleaned or cleaned.startswith(("javascript:", "mailto:", "#")):
        return ""
    joined = urllib.parse.urljoin(page_url, cleaned)
    defragged, _ = urllib.parse.urldefrag(joined)
    parsed = urllib.parse.urlsplit(defragged)
    host = parsed.netloc.lower()
    if host in ("dougengelbart.org", "www.dougengelbart.org"):
        path = re.sub(r"/library/library/", "/library/", parsed.path)
        path = re.sub(r"/pubs/pubs/", "/pubs/", path)
        # Encode spaces safely
        quoted_path = urllib.parse.quote(urllib.parse.unquote(path), safe="/:@!$&'()*+,;=-._~")
        return urllib.parse.urlunsplit(
            ("https", "www.dougengelbart.org", quoted_path, parsed.query, "")
        )
    return defragged


def _mirror_rel_for_url(url: str) -> str:
    """Compute deterministic relative path under ``resources/mirror/`` for a URL."""
    parsed = urllib.parse.urlsplit(url)
    host = parsed.netloc.lower() or "www.dougengelbart.org"
    raw_path = urllib.parse.unquote(parsed.path).lstrip("/")
    if not raw_path or raw_path.endswith("/"):
        raw_path = f"{raw_path}index.html"
    if parsed.query:
        q_slug = _slugify(parsed.query)
        stem, dot, ext = raw_path.rpartition(".")
        if dot and len(ext) <= 5:
            raw_path = f"{stem}_{q_slug}.{ext}"
        else:
            raw_path = f"{raw_path}_{q_slug}.html"
    elif "." not in Path(raw_path).name:
        raw_path = f"{raw_path}.html"
    safe_parts = [re.sub(r"[^A-Za-z0-9._-]+", "_", part) for part in raw_path.split("/") if part]
    return str(Path("resources") / "mirror" / host / Path(*safe_parts))


def _sha256_bytes(data: bytes) -> str:
    """Compute lowercase hexadecimal SHA-256 digest."""
    return hashlib.sha256(data).hexdigest()


def _download_one(
    url: str,
    repo_root: Path,
    *,
    force: bool = False,
    timeout: float = 30.0,
) -> tuple[str, str, int, str]:
    """Download a single URL into ``resources/mirror/`` if not already cached.

    Returns:
        Tuple of ``(url, mirror_rel, byte_length, sha256_hex)``; empty ``mirror_rel`` on error.
    """
    rel = _mirror_rel_for_url(url)
    dest = repo_root / rel
    if dest.is_file() and dest.stat().st_size > 0 and not force:
        existing = dest.read_bytes()
        return (url, rel, len(existing), _sha256_bytes(existing))

    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            status = getattr(resp, "status", 200)
            if status and int(status) >= 400:
                return (url, "", 0, "")
            payload: bytes = resp.read()
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return (url, "", 0, "")

    if not payload:
        return (url, "", 0, "")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(payload)
    return (url, rel, len(payload), _sha256_bytes(payload))


class _BibliographyHTMLParser(HTMLParser):
    """Parse structured ``<li>`` bibliography items from ``bibliography-summary.html``."""

    def __init__(self, base_url: str = _BASE_URL) -> None:
        super().__init__()
        self.base_url = base_url
        self._in_h1 = False
        self._in_li = False
        self._h1_buf: list[str] = []
        self._li_buf: list[str] = []
        self._link_buf: list[str] = []
        self._current_href: str = ""
        self._section = "General"
        self._links: list[tuple[str, str]] = []
        self.entries: list[dict[str, object]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        low = tag.lower()
        if low == "base" and attr_map.get("href"):
            self.base_url = str(attr_map["href"])
        elif low in ("h1", "h2"):
            self._in_h1 = True
            self._h1_buf = []
        elif low == "li":
            self._in_li = True
            self._li_buf = []
            self._links = []
        elif low == "a" and self._in_li and attr_map.get("href"):
            self._current_href = _normalize_dei_url(str(attr_map["href"]), self.base_url)
            self._link_buf = []

    def handle_endtag(self, tag: str) -> None:
        low = tag.lower()
        if low in ("h1", "h2") and self._in_h1:
            self._in_h1 = False
            sec = re.sub(r"\s+", " ", "".join(self._h1_buf)).strip()
            if sec:
                self._section = sec
        elif low == "a" and self._in_li and self._current_href:
            ltxt = re.sub(r"\s+", " ", "".join(self._link_buf)).strip()
            self._links.append((ltxt, self._current_href))
            self._current_href = ""
        elif low == "li" and self._in_li:
            self._in_li = False
            full_txt = html.unescape(re.sub(r"\s+", " ", "".join(self._li_buf)).strip())
            if full_txt and self._links and self._section != "General":
                self.entries.append(
                    {
                        "section": self._section,
                        "text": full_txt,
                        "links": list(self._links),
                    }
                )

    def handle_data(self, data: str) -> None:
        if self._in_h1:
            self._h1_buf.append(data)
        if self._in_li:
            self._li_buf.append(data)
            if self._current_href:
                self._link_buf.append(data)


def _classify_section(sec: str) -> str:
    """Map a ``bibliography-summary.html`` heading into a canonical category slug."""
    low = sec.lower()
    if "article" in low:
        return "article"
    if "book" in low:
        return "book"
    if "video" in low:
        return "video"
    if "white paper" in low:
        return "white_paper"
    if "report" in low:
        return "report"
    if "proposal" in low:
        return "proposal"
    return "reference"


def _infer_tags(title: str, journal_id: str) -> tuple[str, ...]:
    """Infer thematic PHOTON tags from an Engelbart work title and journal ID."""
    low = title.lower()
    tags: list[str] = []
    if "augmenting human intellect" in low or journal_id == "AUGMENT,3906,":
        tags.extend(["h-lam-t", "clerk", "augmented-architect"])
    if "research center" in low or "3954" in journal_id or "1968" in low:
        tags.append("mother-of-all-demos")
    if any(k in low for k in ("display", "terminal", "line processor", "interface")):
        tags.append("workstation")
    if any(
        k in low for k in ("journal", "teleconferencing", "network", "community", "collaboration")
    ):
        tags.extend(["nls-journal", "nic"])
    if "command meta-language" in low:
        tags.append("cml")
    if any(k in low for k in ("open hyperdocument", "ohs", "a2h", "interoperability")):
        tags.extend(["ohs", "purple-numbers"])
    if any(k in low for k in ("bootstrap", "collective iq", "improving", "organization")):
        tags.extend(["bootstrapping", "abc-model", "collective-iq"])
    return tuple(dict.fromkeys(tags))


def _extract_dei_links(html_text: str, page_url: str) -> list[tuple[str, str]]:
    """Extract ``(anchor_text, normalized_url)`` pairs pointing to ``dougengelbart.org``."""
    base_match = re.search(r'<base\s+href=["\']([^"\']+)["\']', html_text, flags=re.IGNORECASE)
    effective_base = base_match.group(1) if base_match else page_url
    results: list[tuple[str, str]] = []
    for match in re.finditer(
        r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',
        html_text,
        flags=re.IGNORECASE | re.DOTALL,
    ):
        raw_href, inner = match.group(1), match.group(2)
        norm = _normalize_dei_url(raw_href, effective_base)
        if not norm or "www.dougengelbart.org" not in norm:
            continue
        if any(
            ext in norm.lower()
            for ext in (".css", ".js", ".png", ".jpg", ".gif", ".ico", "mailto:", "facebook")
        ):
            continue
        clean_label = html.unescape(re.sub(r"<[^>]+>", " ", inner))
        clean_label = re.sub(r"\s+", " ", clean_label).strip()
        results.append((clean_label, norm))
    return results


def harvest_dougengelbart_archive(
    repo_root: Path,
    *,
    force: bool = False,
    max_workers: int = 6,
) -> tuple[list[EngelbartWork], list[SitePageRecord]]:
    """Download and catalog ``dougengelbart.org`` publications, PDFs, manuals, and site map.

    Args:
        repo_root: Root directory of ``photon-platform/engelbart``.
        force: Re-download files even if already cached under ``resources/mirror/``.
        max_workers: Concurrent HTTP download worker count.

    Returns:
        Tuple ``(works, site_pages)`` written to ``resources/works_catalog.json``
        and ``resources/site_catalog.json``.
    """
    # Phase 1: Download seed index pages
    seed_results: dict[str, tuple[str, str, int, str]] = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        fut_map = {
            pool.submit(_download_one, url, repo_root, force=force): (slug, url)
            for slug, url in _SEED_URLS
        }
        for fut in as_completed(fut_map):
            slug, _ = fut_map[fut]
            seed_results[slug] = fut.result()

    # Phase 2: Parse bibliography-summary.html for canonical works
    bib_html = ""
    bib_rel = seed_results.get("bibliography-summary", ("", "", 0, ""))[1]
    if bib_rel:
        bib_html = (repo_root / bib_rel).read_text(encoding="utf-8", errors="replace")

    bib_parser = _BibliographyHTMLParser(_BASE_URL)
    bib_parser.feed(bib_html)

    # Collect all dougengelbart.org URLs to mirror (HTML pubs, PDFs, NLS docs, Site Map pages)
    urls_to_fetch: dict[str, tuple[str, str]] = {}
    for slug, url in _SEED_URLS:
        urls_to_fetch[url] = (slug, "Seed Portal")

    for entry in bib_parser.entries:
        for label, u in entry["links"]:  # type: ignore[union-attr]
            if "www.dougengelbart.org" in u and "content/view/164" not in u:
                urls_to_fetch.setdefault(u, (label or "Publication", "Bibliography"))

    # Discover all Site Map, NLS User Docs, and Archive links
    for seed_slug, section_label in (
        ("sitemap", "Site Map"),
        ("nls-user-docs", "NLS & AUGMENT Docs"),
        ("engelbart-archives", "Archives"),
        ("demos-catalog", "Demos"),
    ):
        s_rel = seed_results.get(seed_slug, ("", "", 0, ""))[1]
        if not s_rel:
            continue
        raw_seed = (repo_root / s_rel).read_text(encoding="utf-8", errors="replace")
        for label, norm_u in _extract_dei_links(raw_seed, dict(_SEED_URLS)[seed_slug]):
            if "option=com_joomap" in norm_u:
                continue
            urls_to_fetch.setdefault(norm_u, (label or Path(norm_u).stem, section_label))

    # Phase 3: Download all discovered dougengelbart.org HTML & PDF assets
    downloaded: dict[str, tuple[str, int, str]] = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        dl_futs = {
            pool.submit(_download_one, u, repo_root, force=force): u
            for u in sorted(urls_to_fetch)
        }
        for fut in as_completed(dl_futs):
            u, rel, size, digest = fut.result()
            if rel:
                downloaded[u] = (rel, size, digest)

    # Phase 4: Assemble structured EngelbartWork records
    seen_slugs: set[str] = set()
    works: list[EngelbartWork] = []
    for entry in bib_parser.entries:
        raw_txt = str(entry["text"])
        if raw_txt.startswith("(Duplicate from"):
            continue
        sec_cat = _classify_section(str(entry["section"]))
        links: list[tuple[str, str]] = entry["links"]  # type: ignore[assignment]

        j_match = _JOURNAL_RE.search(raw_txt)
        journal_id = j_match.group(1) if j_match else ""
        y_match = _YEAR_RE.search(raw_txt)
        year = y_match.group(1) if y_match else ""

        locus_tokens = raw_txt.rsplit(" ", 1)
        bib_locus = (
            locus_tokens[-1]
            if len(locus_tokens) == 2 and re.match(r"^[1-6][a-z][0-9]*$", locus_tokens[-1])
            else ""
        )

        title = links[0][0] if links and links[0][0] else raw_txt[:90]
        if title.lower() in ("pdf", "ereader", "print-version", "above"):
            title = re.split(r"\.\s+(?:19|20)[0-9]{2}", raw_txt)[0].strip()

        dei_html_url = ""
        dei_pdf_url = ""
        ext_urls: list[str] = []

        for _, u in links:
            if "content/view/164" in u:
                continue
            if "www.dougengelbart.org" in u:
                if u.lower().endswith(".pdf") and not dei_pdf_url:
                    dei_pdf_url = u
                elif not u.lower().endswith(".pdf") and not dei_html_url:
                    dei_html_url = u
            else:
                if u not in ext_urls:
                    ext_urls.append(u)

        # Canonicalize 1962 AHI HTML URL to pubs/augment-3906.html when present
        if journal_id == "AUGMENT,3906,":
            canonical_3906 = "https://www.dougengelbart.org/pubs/augment-3906.html"
            if canonical_3906 not in downloaded:
                _, r3906, s3906, d3906 = _download_one(canonical_3906, repo_root, force=force)
                if r3906:
                    downloaded[canonical_3906] = (r3906, s3906, d3906)
            if canonical_3906 in downloaded:
                dei_html_url = canonical_3906

        html_rel, html_sz, html_sha = downloaded.get(dei_html_url, ("", 0, ""))
        pdf_rel, pdf_sz, pdf_sha = downloaded.get(dei_pdf_url, ("", 0, ""))

        stmt_count = 0
        if html_rel:
            html_body = (repo_root / html_rel).read_text(encoding="utf-8", errors="replace")
            stmt_count = count_purple_statements(html_body)

        raw_slug = (
            f"{year}-{journal_id.rstrip(',').lower()}-{title}"
            if journal_id
            else f"{year}-{title}"
        )
        base_slug = _slugify(raw_slug)
        slug = base_slug
        idx = 2
        while slug in seen_slugs:
            slug = f"{base_slug}-{idx}"
            idx += 1
        seen_slugs.add(slug)

        works.append(
            EngelbartWork(
                slug=slug,
                title=title,
                year=year,
                category=sec_cat,
                journal_id=journal_id,
                bib_locus=bib_locus,
                html_url=dei_html_url,
                pdf_url=dei_pdf_url,
                external_urls=tuple(ext_urls),
                html_mirror_rel=html_rel,
                pdf_mirror_rel=pdf_rel,
                html_sha256=html_sha,
                pdf_sha256=pdf_sha,
                html_bytes=html_sz,
                pdf_bytes=pdf_sz,
                statement_count=stmt_count,
                tags=_infer_tags(title, journal_id),
            )
        )

    # Copy 1962 AHI PDF into canonical codex resources/augment_3906/pdfs/ location
    for work in works:
        if work.journal_id == "AUGMENT,3906," and work.pdf_mirror_rel:
            src_pdf = repo_root / work.pdf_mirror_rel
            dst_pdf = (
                repo_root
                / "resources"
                / "augment_3906"
                / "pdfs"
                / "Doug_Engelbart-AugmentingHumanIntellect.pdf"
            )
            if src_pdf.is_file():
                dst_pdf.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_pdf, dst_pdf)
        if work.journal_id == "AUGMENT,3906," and work.html_mirror_rel:
            ahi_html = (repo_root / work.html_mirror_rel).read_text(
                encoding="utf-8", errors="replace"
            )
            ahi_nodes = parse_augment_html_statements(ahi_html)
            if ahi_nodes:
                build_ahi_codex_rst(ahi_nodes, repo_root)

    # Phase 5: Build SitePageRecord catalog for non-bibliography mirrored pages & manuals
    work_urls = {w.html_url for w in works if w.html_url} | {w.pdf_url for w in works if w.pdf_url}
    site_pages: list[SitePageRecord] = []
    seen_page_slugs: set[str] = set()
    for url, (rel, size, digest) in sorted(downloaded.items()):
        if url in work_urls:
            continue
        label, sec_name = urls_to_fetch.get(url, (Path(url).stem, "Archive"))
        stmt_cnt = 0
        if not url.lower().endswith(".pdf"):
            body = (repo_root / rel).read_text(encoding="utf-8", errors="replace")
            stmt_cnt = count_purple_statements(body)
            if not label or label in ("index", "Publication"):
                t_match = re.search(r"<title>(.*?)</title>", body, flags=re.IGNORECASE | re.DOTALL)
                if t_match:
                    label = html.unescape(re.sub(r"\s+", " ", t_match.group(1))).strip()
        p_slug = _slugify(label or Path(rel).stem)
        idx = 2
        orig_slug = p_slug
        while p_slug in seen_page_slugs:
            p_slug = f"{orig_slug}-{idx}"
            idx += 1
        seen_page_slugs.add(p_slug)
        site_pages.append(
            SitePageRecord(
                slug=p_slug,
                title=label or Path(rel).name,
                section=sec_name,
                url=url,
                mirror_rel=rel,
                sha256=digest,
                size_bytes=size,
                statement_count=stmt_cnt,
            )
        )

    # Persist JSON catalogs
    works_out = repo_root / "resources" / "works_catalog.json"
    works_out.parent.mkdir(parents=True, exist_ok=True)
    works_out.write_text(
        json.dumps(
            {
                "source": "https://www.dougengelbart.org/library/bibliography-summary.html",
                "work_count": len(works),
                "works": [w.to_dict() for w in works],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    site_out = repo_root / "resources" / "site_catalog.json"
    site_out.write_text(
        json.dumps(
            {
                "source": "https://www.dougengelbart.org/",
                "page_count": len(site_pages),
                "pages": [p.to_dict() for p in site_pages],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    build_archive_rst(works, site_pages, repo_root)
    return (works, site_pages)


def _clean_rst_cell(value: str) -> str:
    """Escape characters that could break RST list-table cells."""
    return value.replace("`", "'").replace("*", "\\*").replace("|", "\\|").strip()


def build_archive_rst(
    works: list[EngelbartWork],
    site_pages: list[SitePageRecord],
    repo_root: Path,
) -> Path:
    """Generate ``docsrc/archive/index.rst`` displaying the full harvested Engelbart catalog.

    Args:
        works: Cataloged primary works.
        site_pages: Mirrored conceptual, manual, and site-map pages.
        repo_root: Root directory of ``photon-platform/engelbart``.

    Returns:
        Path to the generated ``docsrc/archive/index.rst`` file.
    """
    html_mirrored = sum(1 for w in works if w.html_mirror_rel)
    pdf_mirrored = sum(1 for w in works if w.pdf_mirror_rel)
    total_stmts = sum(w.statement_count for w in works) + sum(p.statement_count for p in site_pages)
    total_mb = (
        sum(w.html_bytes + w.pdf_bytes for w in works) + sum(p.size_bytes for p in site_pages)
    ) / (1024 * 1024)

    lines: list[str] = [
        ":navigation: header",
        ":order: 5",
        ":nav_title: Archive Catalog",
        ":breadcrumb_title: Archive Catalog",
        "",
        ".. _archive-catalog:",
        "",
        "===============",
        "Archive Catalog",
        "===============",
        "",
        ".. rubric:: Complete Harvested Corpus from the Doug Engelbart Institute",
        "",
        f"- **Cataloged Primary Works:** {len(works)} "
        f"({html_mirrored} HTML Purple-Number editions, {pdf_mirrored} archival PDFs mirrored)",
        f"- **Mirrored Conceptual, NLS/AUGMENT Manual & Portal Pages:** {len(site_pages)}",
        f"- **Indexed Purple Number Statements Across Corpus:** {total_stmts:,}",
        f"- **Local Mirror Volume (``resources/mirror/``):** {total_mb:.1f} MB",
        "",
    ]

    category_labels = (
        ("article", "Published Articles & Conference Papers (1958–2004)"),
        ("book", "Books & Seminar Binders"),
        ("white_paper", "Strategic White Papers"),
        ("report", "SRI Augmentation Research Center (ARC) Technical Reports"),
        ("proposal", "Historic Research Proposals & OHS Plans"),
        ("video", "Landmark Filmed Demonstrations & Seminars"),
        ("reference", "Field Guides & Reference Collections"),
    )

    for cat_key, cat_heading in category_labels:
        cat_items = [w for w in works if w.category == cat_key]
        if not cat_items:
            continue
        lines.extend(
            [
                cat_heading,
                "-" * len(cat_heading),
                "",
                ".. list-table::",
                "   :header-rows: 1",
                "   :widths: 8 18 46 14 14",
                "",
                "   * - Year",
                "     - Journal ID",
                "     - Title",
                "     - Statements",
                "     - Witnesses",
            ]
        )
        for item in cat_items:
            yr = item.year or "—"
            jid = f"``{item.journal_id}``" if item.journal_id else "—"
            safe_t = _clean_rst_cell(item.title)
            if item.html_url:
                title_cell = f"`{safe_t} <{item.html_url}>`__"
            elif item.pdf_url:
                title_cell = f"`{safe_t} <{item.pdf_url}>`__"
            elif item.external_urls:
                title_cell = f"`{safe_t} <{item.external_urls[0]}>`__"
            else:
                title_cell = safe_t
            stmt_str = f"{item.statement_count:,}" if item.statement_count else "—"
            badges: list[str] = []
            if item.html_mirror_rel:
                badges.append("HTML")
            if item.pdf_mirror_rel:
                badges.append("PDF")
            if not badges and item.external_urls:
                badges.append("External")
            wit_str = " + ".join(badges) if badges else "—"
            lines.extend(
                [
                    f"   * - {yr}",
                    f"     - {jid}",
                    f"     - {title_cell}",
                    f"     - {stmt_str}",
                    f"     - {wit_str}",
                ]
            )
        lines.append("")

    if site_pages:
        sec_heading = "Mirrored Concept Maps, NLS/AUGMENT Manuals & Institute Pages"
        lines.extend(
            [
                sec_heading,
                "-" * len(sec_heading),
                "",
                ".. list-table::",
                "   :header-rows: 1",
                "   :widths: 22 54 12 12",
                "",
                "   * - Collection",
                "     - Page Title",
                "     - Statements",
                "     - Size",
            ]
        )
        for page in site_pages:
            safe_sec = _clean_rst_cell(page.section)
            safe_pt = _clean_rst_cell(page.title)
            kb = max(1, round(page.size_bytes / 1024))
            sc = f"{page.statement_count:,}" if page.statement_count else "—"
            lines.extend(
                [
                    f"   * - {safe_sec}",
                    f"     - `{safe_pt} <{page.url}>`__",
                    f"     - {sc}",
                    f"     - {kb} KB",
                ]
            )
        lines.append("")

    out_path = repo_root / "docsrc" / "archive" / "index.rst"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
