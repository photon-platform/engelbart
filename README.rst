PHOTON • engelbart
==================

**Visit the Online Archive:** https://photon-platform.github.io/engelbart/

.. image:: docsrc/_static/hero_hlamt.svg
   :target: https://photon-platform.github.io/engelbart/
   :alt: Douglas C. Engelbart H-LAM/T Augmentation System

Douglas C. Engelbart • Augmenting Human Intellect, NLS/AUGMENT & Bootstrapping • semantic digital archive

Mission
-------

``photon-platform/engelbart`` honors the life, writings, demonstrations, and
information-structuring systems of **Douglas C. Engelbart (1925–2013)**—whose
October 1962 Stanford Research Institute report, *Augmenting Human Intellect:
A Conceptual Framework* (``AFOSR-3223`` / ``AUGMENT,3906,``), introduced the
concept of the **augmented architect** working in real-time dialogue with a
computer **"clerk"**, the direct inspiration for `PHOTON clerk <https://github.com/photon-platform/clerk>`_.

Highlights of This Archive
--------------------------

- `Augmenting Human Intellect (1962 Codex) <https://photon-platform.github.io/engelbart/augment_3906/>`_ — Multi-track Book Codex preserving canonical hierarchical **Purple Number** statement identifiers (``[1a1]``–``[6]``) alongside a 2026 *Augmented Architect* commentary track.
- `The Mother of All Demos (1968) <https://photon-platform.github.io/engelbart/mother_of_all_demos/>`_ — Act-by-act rhetorical and technical study of the December 9, 1968 FJCC presentation—from its humane grocery/errand-list opening to live Menlo Park split-screen collaboration—with an interactive **NLS Errand List & Viewspec Simulator**.
- `Systems of Organization (1958–2006) <https://photon-platform.github.io/engelbart/systems/>`_ — Analytical decomposition of six generations of Engelbart's knowledge tools: Peek-a-Boo optical slip cards, FLTS, NLS structured statement files & viewspecs, the NLS Journal & ARPANET NIC, AUGMENT CML, and ABC/CoDIAK/OHS bootstrapping.
- `Complete Harvested Archive Catalog <https://photon-platform.github.io/engelbart/archive/>`_ — Machine-readable bibliography and local mirror manifest across articles, books, SRI ARC reports, white papers, proposals, and NLS/AUGMENT manuals from ``dougengelbart.org``.

CLI & Verification
------------------

.. code-block:: bash

   uv run --no-sync engelbart summary
   uv run --no-sync engelbart works
   uv run --no-sync engelbart systems
   uv run --no-sync pytest
   ruff check src tests demos
   publish build
