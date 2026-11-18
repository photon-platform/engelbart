# PHOTON • `engelbart` (`photon-platform/engelbart`)

Semantic digital archive, multi-track Book Codex, systems decomposition, and `dougengelbart.org` corpus catalog honoring **Douglas C. Engelbart (1925–2013)**—foundational inspiration for `photon-platform/clerk`, `photon-platform/publish`, and the voice-first H-LAM/T staff architecture of **phi ARCHITECT**.

## Key Modules & Paths

- `src/photon_platform/engelbart/catalog.py` — Frozen dataclasses (`EngelbartWork`, `SitePageRecord`, `StatementNode`, `ArchiveStats`) and JSON catalog loaders.
- `src/photon_platform/engelbart/systems.py` — Six-generation chronological taxonomy of Engelbart's information-organization systems (`1958` Peek-a-Boo cards through `2006` OHS / HyperScope).
- `src/photon_platform/engelbart/ahi_1962.py` — Canonical Purple Number statement parser and `:layout: book` multi-track Codex generator for *Augmenting Human Intellect* (`AFOSR-3223` / `AUGMENT,3906,`).
- `src/photon_platform/engelbart/harvester.py` — Polite concurrent downloader (`harvest_dougengelbart_archive`) mirroring `dougengelbart.org` publications, scanned PDFs, NLS/AUGMENT manuals, and Site Map concept pages into git-ignored `resources/mirror/` while writing verified SHA-256 catalogs in `resources/works_catalog.json` and `resources/site_catalog.json`.
- `src/photon_platform/engelbart/app.py` — `engelbart` CLI (`summary`, `works`, `systems`, `harvest`).
- `docsrc/` — Tribute website, `augment_3906/` Book Codex, interactive 1968 *Mother of All Demos* study, *Systems of Organization* atlas, and *Archive Catalog*.

## Guardrails

1. **Do NOT modify `photon-platform/publish` without explicit user permission.** Keep hypertext/viewspec simulations self-contained within `engelbart/docsrc/`.
2. **Never commit PDFs or `resources/mirror/` raw downloads to git.** Track structured JSON metadata, transcriptions, apparatus registries, and Python/RST source only.

## Verification Gates (Offline Sandbox)

```bash
uv run --no-sync pytest
ruff check src tests demos
publish build
```
