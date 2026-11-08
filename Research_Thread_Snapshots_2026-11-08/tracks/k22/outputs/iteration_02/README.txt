ITERATION 02 — lowest-degree primitivity and adversarial audit

Read report.txt for the full theorem, proof, exact scope, sources, and
recommended final-iteration question. audit-and-errata.txt explains the
iteration_01 audit; no substantive correction was required.

The main theorem covers exclusive graph K2,2 plus optional isolated
vertices, allowing extra E1 terms and nontrivial d1 quotients. It proves
that a surviving source E2_(4,0) has a zero or primitive image in the
free target E2_(2,1). Rank-one scalars are only 0,+1,-1.

Reproduce from this folder, with Python 3.10+ and SymPy:
  python check_low_degree.py
  python reviewer/audit_certificates.py
  python reviewer/audit_low_degree.py

All three write only iteration_02. They read iteration_01 data/utilities
without invoking the old writing entry points. The archive contains
iteration_01 as an unchanged dependency beside iteration_02. Extract
both directories to the same parent directory before reproducing.

Evidence:
  low-degree-checks.json: four new realizable examples, all link SNFs,
    d1 matrices, secondary vectors, component quotients, crossing map.
  examples/: exact posets/profiles, link matrices, signed chain certificates.
  reviewer/review.txt: independent adversarial AI mathematical review.
  reviewer/audit-results.json: reconstruction of all five old certificates.
  reviewer/low-degree-audit-results.json: independent new-example checks,
    including d1 lattices computed from graph fundamental cycles.
  sources/live-source-verification.json: fresh source.zip equals old archive.
  source-inventory.json: actual source URLs, dates, and reading scope.
  preservation.json: original iteration_01 hashes verified unchanged.
  file-manifest.json: hashes of new deliverables, excluding archive and caches.

Research status: mathematical proof and exact CPU evidence, independently
AI-reviewed; not human peer-reviewed or priority-certified. No Git command,
publication, external mutation, GPU, paid API, or credential access used.

Iteration 2 stops here. Coordinator selection is required for iteration 3.
