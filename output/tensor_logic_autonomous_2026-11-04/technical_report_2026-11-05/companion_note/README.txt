From Observable Answers to Executable Queries for CM/LM Programs
Brian Theory | Technical report v1.1 | 8 November 2026

START HERE
REPORT.txt is the readable text edition (equations retain TeX notation).
source/main.tex is the complete editable report with inline bibliography.
This package is self-contained: no original workspace files, network, account,
third-party Python dependencies or paid services are needed for its checks.
Python 3.10 or later is required. Run from the extracted package directory:

  python -B code/demo.py
  python -B code/run_checks.py

The demo checks three saved policies, including a correct suboptimal one.
Its fixture prices are explicit: address queries cost 1 each and installation
prices are 2,3,5; the unlock fixture has execution prices 0,2. These exercise
the checker and differ from the report's illustrative unit-price models.
The full command reproduces the supplied expected results in a temporary
directory, checks the matrix identities, and prints PASS. It leaves bundled
code/evidence unchanged. On this preparation run all checks passed; see
VERIFICATION.json. Finite execution counts are evidence for the supplied
examples, not substitutes for the general proofs.

CONTENTS AND CONNECTION TO THE REPORT
code/static_selection.py: direct grouping, exact conflict covering and lazy
  constraints. Includes the historical four-state no-coarsest example as an
  additional code exercise; that secondary result is omitted from this note.
code/adaptive_acquisition.py: exact worst/unnormalized expected recurrence,
  independent small tree-vector enumeration, addressing and availability cases.
code/policy_checker.py: standalone policy validity/cost verifier, no optimizer.
code/test_certificates.py: five valid fixtures and nineteen deliberate failures.
code/leaf_audit.py: full partial-assignment audit for b=0..3 and sampled adaptive
  transcripts, including repeats and promise-versus-prior counterexamples.
code/run_checks.py: disposable-copy orchestration plus 32 matrix valuations.
evidence/: expected outputs and complete model/policy fixtures.
provenance/: exact code origins, source-access/version comparison and claim map.
MANIFEST.json: hashes of package files, excluding itself.

QUICK API EXAMPLE
From code/ or after adding it to Python's module path:
  from policy_checker import verify
  result = verify(model, certificate)
Use evidence/certificate_fixtures.json for fully populated examples. The model
contains alpha (string labels), target (integer labels), sensors (binary tables),
execution/installation/prior (exact rational strings), and requires (lists of
[sensor_index, observed_value] prerequisites). Prior weights sum to one.
The certificate contains model_id, roots, nodes and claims. The digest is
computed by model_id(model); it binds canonical JSON, not physical truth.
Roots cover every attained alpha. Nodes are tests with sensor/branches or
leaves with answer. Claims are worst, expected and installed rational strings.
Every stored node/edge must be used by a feasible state. Zero-prior states
remain feasible. Repeats/cycles on feasible paths are rejected. Shared graph
nodes are checked per actual history; global graph acyclicity is not required.
Acceptance certifies this policy's legal answers/costs, never its optimality.
The trusted explicit-table interface is not a hardened hostile-JSON parser.

REPRODUCTION SCOPE
Expected static results retain 9216 exhaustive instances, 400 sampled cases
and 4096 subset-reduction equivalences. Adaptive results retain 300 main
enumerator comparisons. The leaf audit exhausts 177906 partial assignments,
53768 constant-output subcubes, and checks 48 sampled adaptive trees.
The five/19 fixture counts are unchanged; new packaging runs are not new
research cases. Missing historical reviewer harnesses/counts are not claimed
as bundled reproducible evidence. Code is intended as a small exact reference,
not a scalable production optimizer or Tensor Logic runtime.

API SCOPE
adaptive_acquisition.solve operates on one initial observation fiber (or
constant alpha), with a normalized prior. To obtain a conditional expected
optimum for a positive-mass fiber, normalize within that fiber, then multiply
by its original mass before summing across fibers. A zero-mass feasible fiber
still needs a legal exact policy: solve with any normalized auxiliary prior
to check feasibility, and contribute zero to global expectation. Do not pass
all-zero weights to solve. The report gives the
unnormalized mathematical recurrence. The code is not a multi-alpha optimizer
frontend. policy_checker.verify does support multiple alpha roots.

DOCUMENT STATUS AND USE
This is a local source/text report package, prepared for author review. No
publication, deposit or outreach occurred. No DOI/report identifier, affiliation,
publication license or external endorsement has been invented. A distribution
license remains for the author to choose; the presence of source code here
does not by itself grant an open-source license.
The report now includes source/main.pdf (seven pages), compiled with direct
MiKTeX pdflatex and checked visually on all pages. References resolve and the
final log has no LaTeX warnings or overfull/underfull boxes.
Rebuild from a normal PowerShell session: .\build.ps1
This runs pdflatex twice with automatic package installation disabled. It uses
the existing installation; no Perl or latexmk is needed. An alternative
pdflatex executable can be supplied with -PdfLaTeX.
The editor's built-in compiler still fails in latexmk/MiKTeX initialization;
its Tectonic fallback reports access denied. Direct compilation succeeds with
normal MiKTeX profile/cache access. No system settings were changed.
AI-assisted preparation and internal checks are disclosed in the report;
author responsibility and human scholarly review are not replaced by them.

FINAL HUMAN REVIEW HANDOFF (8 November 2026)
Use source/main.pdf as the current manuscript and this package as its supplement.
review/ contains the final hostile AI review and response. FINAL_BUILD_RECORD.json
binds compilation/page inspection to source/PDF hashes; VERIFICATION.json and
CURRENT_CHECK_RUN.json record reproduction. Historical provenance files retain
their original dates/status and are superseded by these current records for
compilation and packaging. This is ready for human assessment, not a claim of
human peer-review approval, exhaustive priority clearance or journal acceptance.
The older Round 6 working draft is preserved outside this standalone package at
../round_06/draft/main.tex (relative to the technical_report directory). It has
background, secondary results and development material omitted from this report.
Article/paper are overlapping labels; technical report describes present release
status. A venue may call this a short article, technical note or companion.
Choose a venue accepting expository/reproducibility contributions; do not claim
a new CM-exclusive algorithm. Author must choose a license before public code
distribution. No public release or submission has occurred.
