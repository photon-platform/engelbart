:navigation: header
:order: 20
:nav_title: About

=====
About
=====

.. rubric:: Extracting Historical Semantic Knowledge & Repurposing It for Exact Symbolic Reasoning

About This Edition
------------------

Douglas C. Engelbart • Augmenting Human Intellect, NLS/AUGMENT & Bootstrapping • semantic digital archive

Digital Edition of *Augmenting Human Intellect* (Douglas C. Engelbart), structured under :ref:`augment_3906-index` with prosopographical, source, and bibliographic apparatus in :ref:`persons`, :ref:`sources`, and :ref:`bibliography`.


Sources, Provenance & Repository Architecture
---------------------------------------------

- **Python Package**: ``src/photon_platform/engelbart/`` (Python 3.13)
- **Digital Edition Track**: ``docsrc/augment_3906/`` (``:layout: book``)
- **Edition Structure Map**: ``resources/augment_3906/structure_map.json``
- **Archival PDFs & Folios**: ``resources/augment_3906/pdfs/`` (parsed via ``publish folio-ingest``)
- **Scholarly Apparatus**: ``resources/persons.json``, ``resources/citations.json``, ``resources/glossary.json``
- **Automated Verification**: ``tests/`` (``pytest`` + ``ruff``) and ``docsrc/`` (``publish build``)
