:navigation: header
:order: 2
:nav_title: Mother of All Demos
:breadcrumb_title: Mother of All Demos

.. _mother-of-all-demos:

===========================
The Mother of All Demos
===========================

.. rubric:: December 9, 1968 • Fall Joint Computer Conference, Civic Auditorium, San Francisco

On Monday afternoon, December 9, 1968, **Douglas C. Engelbart** sat at a custom
Herman Miller console onstage in San Francisco—connected via dedicated microwave
video and 1200-baud leased lines to an SDS 940 time-sharing computer 30 miles
south at **SRI Menlo Park**—and delivered a 90-minute live demonstration titled
*A Research Center for Augmenting Human Intellect* (``(AUGMENT,3954,)``).

Why It Remains a Master Class in Humane Presentation
----------------------------------------------------

Doug opened with a single disarming question:

   *"If in your office, you, as an intellectual worker, were supplied with a
   computer display backed up by a computer that was alive for you all day and
   was instantaneously responsive to every action you had, how much value could
   you derive from that?"*

And then—before showing compiler source code, ARPANET packet switching, or
systems engineering—**he brought the future down to the humane scale of driving
home with a grocery and errand list**:

1. **Everyday Human Orientation**: Imagine your spouse asks you to pick up a
   few dozen items across town on the way home. First you jot down an unstructured
   scratch list (*apples, bananas, library books, faucet washers, milk, stamps...*).
2. **Emergent Hierarchy**: With two-handed selection (3-button mouse in the right
   hand, 5-key chord keyset in the left), items snap into categorized substatements
   by stop (*Market*, *Hardware Store*, *Public Library*, *Post Office*) and sub-aisle
   (*Produce*, *Dairy*, *Plumbing*).
3. **Instant Viewspecs (Cognitive Zoom)**: With single-letter **Viewspecs**, the
   same file collapses instantly to top-level stops only, expands one branch to check
   produce items, clips long notes to 1 line per statement, or projects onto a
   **topological street-route diagram** on screen.
4. **Universal Principle**: Managing a 50,000-line operating system, an architectural
   commission, or a multi-decade research laboratory uses *the exact same elementary
   mental moves* as organizing Saturday's errands.

The Six Acts of the 90-Minute Choreography
------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 12 28 60

   * - Act
     - Theme & Crew
     - Capabilities Demonstrated Live Onstage
   * - **Act I**
     - *The Humane Hook: Errand List & Viewspecs* (Doug Engelbart)
     - Blank-screen text entry, copy/move/delete, statement hierarchy folding,
       depth/line clipping viewspecs, and linked topological route graphics.
   * - **Act II**
     - *Bootstrapping NLS Inside NLS* (Doug Engelbart)
     - Navigating actual NLS design specifications and high-level ``MOL940`` / ``Tree Meta``
       source code via instant indirect hypertext jump-links and frozen split windows.
   * - **Act III**
     - *Hardware & Two-Handed Ergonomics* (Doug Engelbart & Bill English)
     - Camera cut to the 3-button rolling-wheel mouse, 5-key chord keyset (31 binary
       combinations without taking eyes off the CRT), and Menlo Park video mixer.
   * - **Act IV**
     - *Live Shared-Screen Telecollaboration* (Doug in SF ↔ Jeff Rulifson / Bill Paxton at SRI)
     - Live split-screen video + shared dual-cursor document editing, audio dialogue,
       and real-time handoff of control across 30 miles.
   * - **Act V**
     - *Information Retrieval, Keyword Filtering & The Journal*
     - Content-directed filtering, dynamic view compilation, and cataloged dialogue
       records anticipating ``AUGMENT`` Journals.
   * - **Act VI**
     - *ARPANET & The Network Information Center (NIC)*
     - Announcement of SRI ARC as Node #2 on the forthcoming ARPA network and home
       of the community-wide Network Information Center.

Interactive Studio: 1968 NLS Errand List & Viewspec Simulator
-------------------------------------------------------------

Experience how NLS **Viewspecs** and **Statement Addressing** turned a humble
errand list into a precision instrument—toggle tree depth, clip lines, reveal
immutable statement numbers, or switch to the topological route map:

.. raw:: html

   <div id="nls-sim" style="border:1px solid rgba(128,128,128,0.35); border-radius:10px; padding:1.1rem; margin:1.25rem 0; background:rgba(107,70,193,0.04); font-family:ui-monospace,SFMono-Regular,Menlo,monospace;">
     <div style="display:flex; flex-wrap:wrap; gap:0.5rem; align-items:center; justify-content:space-between; margin-bottom:0.9rem; padding-bottom:0.7rem; border-bottom:1px solid rgba(128,128,128,0.25);">
       <div>
         <strong style="font-size:0.95rem;">NLS CRT CONSOLE • (AUGMENT,ERRANDS,)</strong>
         <span id="nls-viewspec-readout" style="margin-left:0.6rem; padding:0.15rem 0.45rem; border-radius:4px; background:rgba(107,70,193,0.18); font-size:0.8rem;">Viewspec: [Depth: ALL | Clip: FULL | IDs: ON]</span>
       </div>
       <div style="display:flex; flex-wrap:wrap; gap:0.35rem;">
         <button type="button" onclick="window.nlsSetDepth(1)" style="cursor:pointer; padding:0.25rem 0.55rem; border-radius:5px; border:1px solid rgba(128,128,128,0.4); background:transparent; color:inherit; font-family:inherit; font-size:0.78rem;">[y1] Stops Only</button>
         <button type="button" onclick="window.nlsSetDepth(2)" style="cursor:pointer; padding:0.25rem 0.55rem; border-radius:5px; border:1px solid rgba(128,128,128,0.4); background:transparent; color:inherit; font-family:inherit; font-size:0.78rem;">[y2] + Aisles</button>
         <button type="button" onclick="window.nlsSetDepth(3)" style="cursor:pointer; padding:0.25rem 0.55rem; border-radius:5px; border:1px solid rgba(128,128,128,0.4); background:transparent; color:inherit; font-family:inherit; font-size:0.78rem;">[y3] All Items</button>
         <button type="button" onclick="window.nlsToggleClip()" style="cursor:pointer; padding:0.25rem 0.55rem; border-radius:5px; border:1px solid rgba(128,128,128,0.4); background:transparent; color:inherit; font-family:inherit; font-size:0.78rem;">[z] 1-Line Clip</button>
         <button type="button" onclick="window.nlsToggleNums()" style="cursor:pointer; padding:0.25rem 0.55rem; border-radius:5px; border:1px solid rgba(128,128,128,0.4); background:transparent; color:inherit; font-family:inherit; font-size:0.78rem;">[m] Purple IDs</button>
         <button type="button" onclick="window.nlsToggleMap()" style="cursor:pointer; padding:0.25rem 0.55rem; border-radius:5px; border:1px solid #805ad5; background:rgba(128,90,213,0.16); color:inherit; font-family:inherit; font-size:0.78rem; font-weight:600;">[g] Route Graph</button>
       </div>
     </div>
     <div id="nls-outline-pane" style="font-size:0.86rem; line-height:1.55;"></div>
     <div id="nls-map-pane" style="display:none; padding-top:0.4rem;">
       <svg viewBox="0 0 760 210" width="100%" style="max-height:220px;">
         <path d="M 70 110 L 215 55 L 390 55 L 545 145 L 690 105" fill="none" stroke="#805ad5" stroke-width="2.5" stroke-dasharray="6 4"/>
         <g style="cursor:pointer" onclick="window.nlsJumpBranch('1')">
           <circle cx="215" cy="55" r="18" fill="#6b46c1"/><text x="215" y="60" text-anchor="middle" fill="#fff" font-size="12">1</text>
           <text x="215" y="92" text-anchor="middle" fill="currentColor" font-size="12">Market (1)</text>
         </g>
         <g style="cursor:pointer" onclick="window.nlsJumpBranch('2')">
           <circle cx="390" cy="55" r="18" fill="#6b46c1"/><text x="390" y="60" text-anchor="middle" fill="#fff" font-size="12">2</text>
           <text x="390" y="92" text-anchor="middle" fill="currentColor" font-size="12">Hardware (2)</text>
         </g>
         <g style="cursor:pointer" onclick="window.nlsJumpBranch('3')">
           <circle cx="545" cy="145" r="18" fill="#6b46c1"/><text x="545" y="150" text-anchor="middle" fill="#fff" font-size="12">3</text>
           <text x="545" y="182" text-anchor="middle" fill="currentColor" font-size="12">Library (3)</text>
         </g>
         <circle cx="70" cy="110" r="10" fill="#718096"/><text x="70" y="136" text-anchor="middle" fill="currentColor" font-size="11">SRI Lab</text>
         <circle cx="690" cy="105" r="10" fill="#38a169"/><text x="690" y="132" text-anchor="middle" fill="currentColor" font-size="11">Home</text>
       </svg>
       <div style="font-size:0.78rem; opacity:0.8; text-align:center;">Click any numbered stop node in the route graph to jump &amp; focus its statement branch.</div>
     </div>
   </div>
   <script>
   //<![CDATA[
   (function() {
     var DATA = [
       {sid:"1", depth:1, head:"Country Market — Stop #1 before 5:30 PM", note:"Pick up weekend produce and dairy along Alma Street."},
       {sid:"1a", depth:2, head:"Produce Counter", note:"Check ripeness for Sunday dinner."},
       {sid:"1a1", depth:3, head:"Apples (Granny Smith, 6) & Bananas (1 bunch)", note:"Requested on morning kitchen slip."},
       {sid:"1a2", depth:3, head:"Carrots, Celery & Fresh Parsley", note:"For soup stock."},
       {sid:"1b", depth:2, head:"Dairy & Bakery", note:"Cold bag in trunk."},
       {sid:"1b1", depth:3, head:"Half-gallon Whole Milk, Sweet Butter & Sourdough Loaf", note:"Check date stamp."},
       {sid:"2", depth:1, head:"Menlo Hardware — Stop #2", note:"Closes promptly at 6:00 PM; bring old brass washer sample."},
       {sid:"2a", depth:2, head:"Plumbing & Fasteners", note:"Aisle 4 bin drawers."},
       {sid:"2a1", depth:3, head:"3/8-inch Neoprene Faucet Washers (box of 12) + Brass Wood Screws", note:"For utility sink & workbench jig."},
       {sid:"3", depth:1, head:"Public Library & Post Office — Stop #3", note:"Drop return books before heading up the hill home."},
       {sid:"3a", depth:2, head:"Circulation Desk", note:"Renew interlibrary loan if available."},
       {sid:"3a1", depth:3, head:"Return Bush (1945) bound volume & pick up reserved architecture monograph", note:"Library card in coat pocket."},
       {sid:"3b", depth:2, head:"Post Office Lobby", note:"Roll of 6-cent airmail stamps."}
     ];
     var state = { maxDepth: 3, clipOneLine: false, showNums: true, showMap: false, focusPrefix: "" };
     function render() {
       var pane = document.getElementById("nls-outline-pane");
       var mapPane = document.getElementById("nls-map-pane");
       var readout = document.getElementById("nls-viewspec-readout");
       if (!pane) return;
       mapPane.style.display = state.showMap ? "block" : "none";
       readout.textContent = "Viewspec: [Depth: " + state.maxDepth +
         " | Clip: " + (state.clipOneLine ? "1-LINE" : "FULL") +
         " | IDs: " + (state.showNums ? "ON" : "OFF") +
         (state.focusPrefix ? " | Branch: " + state.focusPrefix : "") + "]";
       var html = "";
       for (var i = 0; i < DATA.length; i++) {
         var row = DATA[i];
         if (row.depth > state.maxDepth) continue;
         if (state.focusPrefix && row.sid.indexOf(state.focusPrefix) !== 0) continue;
         var indent = (row.depth - 1) * 1.6;
         var numBadge = state.showNums
           ? '<span style="color:#805ad5; font-weight:700; margin-right:0.45rem;">' + row.sid + '</span>'
           : '';
         var body = state.clipOneLine
           ? '<span>' + row.head + '</span>'
           : '<span><strong>' + row.head + '</strong> — <span style="opacity:0.82;">' + row.note + '</span></span>';
         html += '<div style="padding:0.18rem 0 0.18rem ' + indent + 'rem;">' + numBadge + body + '</div>';
       }
       if (state.focusPrefix) {
         html += '<div style="margin-top:0.55rem;"><button type="button" onclick="window.nlsJumpBranch(\'\')" style="cursor:pointer; padding:0.2rem 0.5rem; font-family:inherit; font-size:0.76rem;">[Reset Branch Filter]</button></div>';
       }
       pane.innerHTML = html;
     }
     window.nlsSetDepth = function(d) { state.maxDepth = d; render(); };
     window.nlsToggleClip = function() { state.clipOneLine = !state.clipOneLine; render(); };
     window.nlsToggleNums = function() { state.showNums = !state.showNums; render(); };
     window.nlsToggleMap = function() { state.showMap = !state.showMap; render(); };
     window.nlsJumpBranch = function(prefix) { state.focusPrefix = prefix; state.maxDepth = 3; render(); };
     render();
   })();
   //]]>
   </script>
