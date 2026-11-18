:navigation: header
:order: 4
:nav_title: Systems Atlas
:breadcrumb_title: Systems Atlas

.. _systems-atlas:

====================================
Systems of Organization (1958–2006)
====================================

.. rubric:: Decomposing Five Decades of Engelbart's Information & Bootstrapping Architectures

Across nearly fifty years, Douglas Engelbart designed, lived inside, and
iteratively evolved **six distinct generations of knowledge-structuring systems**.
Studying their internal mechanics reveals why so many modern flat-file and
scroll-page tools still fall short of 1968 **NLS**, and illuminates the architectural
lineage of **PHOTON** (``clerk``, ``publish``, ``studio``).

1. Edge-Notched & Optical-Coincidence ("Peek-a-Boo") Slip Decks (1958–1962)
---------------------------------------------------------------------------

Before SRI acquired interactive displays, Engelbart investigated how an individual
researcher generates, stores, and retrieves micro-thoughts (*Special Considerations
of the Individual as a User, Generator, and Retriever of Information*,
``(AUGMENT,133181,)``, 1961; detailed in ``(AUGMENT,3906,)`` Section III.B):

- **Atomic Unit**: Short, timestamped personal note slips rather than monolithic notebooks.
- **Coordinate Optical Indexing**: Descriptor cards were drilled at grid coordinates
  corresponding to note serial numbers. Stacking two or three concept cards in front
  of a light source let pinpoints of light shine directly through every slip satisfying
  the Boolean intersection (*echoed today in ``geometor/elementarium`` passive optical
  fused-silica reticles!*).

2. CDC-160A Display Selection & Ergonomic Trials (1963–1965)
------------------------------------------------------------

Before building a full hypertext workshop, Engelbart's team treated human-machine
coupling as an empirical systems-engineering problem:

- Tested light pens, joysticks, Grafacon digitizers, knee-actuated levers, and the
  first rolling-wheel **mouse** alongside a **five-key one-handed chord keyset**.
- Proved that **two-handed concurrent input** (right hand pointing spatially, left
  hand entering structured commands eyes-free) eliminated cognitive context-switching—a
  fluency surpassed today by **spoken executive voice commands** paired with live
  visual verification.

3. NLS Hierarchical Statement Files & Viewspecs (1965–1977)
-----------------------------------------------------------

In **NLS (oN-Line System)** on the SDS 940 and PDP-10 TENEX, Engelbart abolished
the unstructured "scroll of text":

- **Every File Is a Tree of Discrete Statements**: Every paragraph, heading, code
  block, or list item is a node in an explicit hierarchy.
- **Dual Statement Addressing**:

  1. *Structural Statement Number* (``1``, ``1a``, ``1a11``, ``2b3``) reflecting
     current outline position.
  2. *Immutable Location ID* (``(0245)``) assigned at creation so links targeting
     a thought **never break** even if the author reorganizes the entire chapter!

- **Viewspecs**: Composable single-character display filters controlling tree depth,
  lines displayed per statement, blank-line spacing, and statement-number visibility.
- **High-Resolution Indirect Links**: An NLS link did not merely point to a document;
  it targeted an exact statement *and carried a viewspec*, opening the destination
  folded to the precise conceptual view needed by the reader.

4. The NLS Journal & ARPANET Network Information Center (1970–1984)
-------------------------------------------------------------------

When SRI ARC became the second host on ARPANET and home of the **Network Information
Center (NIC)** under Jake Feinler, NLS gained a permanent collective memory:

- **Append-Only Immutable Cataloging**: Once submitted to the **NLS Journal**, a
  document, technical note, or short message received a permanent catalog serial
  (such as ``(AUGMENT,3906,)`` or ``(AUGMENT,33076,)``) and could never be silently
  overwritten.
- **Dialogue by Citation**: Subsequent memos superseded, critiqued, or extended
  prior entries by fine-grained statement link ``(AUGMENT,3906,1a11)``, creating an
  auditable scholarly graph across distributed teams.

5. AUGMENT & The Command Meta-Language (CML) (1978–1992)
--------------------------------------------------------

Commercialized at Tymshare (``OAD``) and McDonnell Douglas as **AUGMENT**:

- **Command Meta-Language (CML)**: A unified, formal grammar describing every
  subsystem's verb-noun operations so users experienced one coherent mental language
  across prose authoring, software development, graphics, and mail.
- **Shared-Screen Workshop**: Any two knowledge workers could link terminals to
  inspect and co-edit the same structured viewspec simultaneously while speaking by
  phone.

6. ABC Bootstrapping, CoDIAK, OHS & Purple Numbers (1988–2006)
--------------------------------------------------------------

At the Bootstrap Institute / Doug Engelbart Institute, Doug generalized software
tooling into a theory of **Collective IQ**:

- **The ABC Model of Organizational Improvement**:

  - **A-Activity**: Primary mission execution (designing buildings, proving theorems,
    shipping products).
  - **B-Activity**: Improving how the organization performs A-Activity (building
    domain studios, parametric libraries, verification pipelines).
  - **C-Activity**: *Improving how we improve*—evolving the meta-tools, hyperdocument
    repositories, and shared skill ecosystems across **Networked Improvement
    Communities (NICs)**.

- **CoDIAK & Open Hyperdocument System (OHS)**: *Concurrent Development, Integration,
  and Application of Knowledge* inside a **Dynamic Knowledge Repository (DKR)**,
  brought to the World Wide Web via **Purple Numbers** and **HyperScope**.

Mapping Engelbart's Architecture to PHOTON & phi ARCHITECT
----------------------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 28 36 36

   * - Engelbart Principle
     - Historical NLS / AUGMENT Form
     - PHOTON & phi ARCHITECT Realization
   * - **The Computer "Clerk" (`1a11`)**
     - Interactive CRT workstation executing compilation, catalog lookup & analysis
     - ``photon-platform/clerk`` + voice-directed agent staff (``clerk``, ``geometer``, ``studio``)
   * - **Structured Codices & Dual IDs**
     - Statement trees + ``(AUGMENT,3906,1a11)``
     - ``photon-platform/publish`` ``:layout: book`` codices, ``:folio:``, ``:ref:``, and ``intersphinx``
   * - **Parallel & Filtered Views**
     - Split CRT windows + single-key Viewspecs
     - Multi-track ``.book-reading-pane`` (Source, English, Summary, Notes)
   * - **Permanent Journal & Catalog**
     - Append-only NLS Journal & ARPANET NIC
     - ``clerk log`` journal entries + ``geometor/press`` ``shelf.yaml`` master catalog
   * - **A / B / C Bootstrapping**
     - ARC building NLS inside NLS
     - A: ``mountangel`` / ``euclid`` • B: ``studio`` / ``scriptorium-codex`` • C: ``clerk agents``
