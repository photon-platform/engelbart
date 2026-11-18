"""Taxonomy of Douglas Engelbart's information-organization and bootstrapping systems."""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "AugmentationSystemSpec",
    "get_engelbart_systems",
]


@dataclass(frozen=True, slots=True)
class AugmentationSystemSpec:
    """Architectural descriptor for one of Engelbart's knowledge-organization systems."""

    slug: str
    era: str
    name: str
    primary_locus: str
    unit_of_thought: str
    addressing_model: str
    viewing_and_linking: str
    photon_counterpart: str


_SYSTEMS: tuple[AugmentationSystemSpec, ...] = (
    AugmentationSystemSpec(
        slug="peek-a-boo-slips",
        era="1958–1962",
        name="Edge-Notched & Optical-Coincidence ('Peek-a-Boo') Slip Deck",
        primary_locus="AUGMENT,133181, (1961) & AUGMENT,3906, §3b (1962)",
        unit_of_thought="Atomic personal research note slip with source & concept descriptors",
        addressing_model="Serial slip accession numbers + drilled coordinate-grid holes",
        viewing_and_linking=(
            "Boolean optical intersection by holding stacked descriptor cards against light "
            "to reveal matching accession pinholes"
        ),
        photon_counterpart="geometor/elementarium passive optical reticle apertures & tag indices",
    ),
    AugmentationSystemSpec(
        slug="flts-cdc160a",
        era="1963–1965",
        name="CDC-160A Offline/Online Text Structuring (FLTS)",
        primary_locus="SRI ARC Report Mar 1965 (Experiments, Concepts, and Possibilities)",
        unit_of_thought="Paper-tape & CRT display text blocks under early pointer trials",
        addressing_model="Sequential record & screen-cursor selection coordinates",
        viewing_and_linking=(
            "Experimental evaluation of knee-control, Grafacon, joystick, light pen, "
            "and the first wooden prototype mouse + 5-key chord keyset"
        ),
        photon_counterpart="Voice-first spoken command streams + multimodal cursor/vision",
    ),
    AugmentationSystemSpec(
        slug="nls-structured-files",
        era="1965–1977",
        name="NLS (oN-Line System) Hierarchical Statement Files & Viewspecs",
        primary_locus="AUGMENT,3954, (1968 FJCC Demo) & AUGMENT,14724, (1973)",
        unit_of_thought=(
            "Discrete tree-structured Statement (up to ~2,000 chars, never scroll-blobs)"
        ),
        addressing_model=(
            "Dual addressing: mutable hierarchical Statement Number (e.g. 1a11) "
            "+ immutable Location Number ((0245)) surviving outline reorganization"
        ),
        viewing_and_linking=(
            "Single-keystroke Viewspecs (depth clipping, lines-per-statement, number visibility) "
            "embedded directly inside high-resolution indirect hypertext links"
        ),
        photon_counterpart=(
            "photon-platform/publish Book Codex (:layout: book) + section/ref anchors"
        ),
    ),
    AugmentationSystemSpec(
        slug="nls-journal-nic",
        era="1970–1984",
        name="NLS Journal & ARPANET Network Information Center (NIC)",
        primary_locus="AUGMENT,5255, (1970), AUGMENT,12445, (1973) & AUGMENT,33076, (1975)",
        unit_of_thought="Immutable, permanently cataloged Journal submission / dialogue item",
        addressing_model=(
            "Global catalog tuple (DOMAIN,NUMBER,STATEMENT) such as (AUGMENT,3906,1a11)"
        ),
        viewing_and_linking=(
            "Unbreakable cross-document citation, back-reference tracking, shared-screen "
            "teleconferencing, and distributed directory cataloging across ARPANET"
        ),
        photon_counterpart="clerk log + geometor/press shelf.yaml + intersphinx inventories",
    ),
    AugmentationSystemSpec(
        slug="augment-cml",
        era="1978–1992",
        name="AUGMENT Commercial Knowledge Workshop & Command Meta-Language (CML)",
        primary_locus="AUGMENT,27266, (1976), OAD,2221, & OAD,2250, (1984)",
        unit_of_thought="Multi-subsystem hyperdocument workspace (text, graphics, mail, code)",
        addressing_model="Unified AUGMENT path expressions across user, group, and journal worlds",
        viewing_and_linking=(
            "Consistent verb-noun Command Meta-Language grammar across subsystems with "
            "concurrent two-handed mouse + chord-keyset invocation"
        ),
        photon_counterpart="clerk CLI/TUI + specialized agent skills (clerk, studio, scriptorium)",
    ),
    AugmentationSystemSpec(
        slug="abc-codiak-ohs",
        era="1988–2006",
        name="ABC Bootstrapping, CoDIAK, Open Hyperdocument System (OHS) & HyperScope",
        primary_locus="AUGMENT,132082, (1990), AUGMENT,132811, (1992) & BI,2120, (2000)",
        unit_of_thought="Dynamic Knowledge Repository (DKR) statement with web Purple Numbers",
        addressing_model="Open URI fragment addressing (#1a11, #nid) + HyperScope viewspec specs",
        viewing_and_linking=(
            "Interoperable web-scale precision browsing, backlink registries, and Networked "
            "Improvement Communities (NICs) executing A/B/C organizational bootstrapping"
        ),
        photon_counterpart="PHOTON + GEOMETOR cross-repo hypergraph & H-LAM/T agent staff",
    ),
)


def get_engelbart_systems() -> tuple[AugmentationSystemSpec, ...]:
    """Return the chronological taxonomy of Engelbart's knowledge-organization systems.

    Returns:
        Immutable tuple of :class:`AugmentationSystemSpec` definitions.
    """
    return _SYSTEMS
