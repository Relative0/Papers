Iteration 01: sensor reliability and metacognition
Date: 2026-11-04 (Asia/Bangkok)

Start with report.txt. It contains the physical contract, proofs, exact
decision result, calibration/risk distinction, literature comparison,
limitations, and the proposed iteration-02 question.

Reproduce the numerical results from the task directory in PowerShell:
  python outputs\iteration_01\exact_checks.py

Or run exact_checks.py by its full path from any working directory.
The script needs only Python's standard library and writes results.json and
policy_tree.txt beside itself. All probability/optimization/rank computations
use fractions.Fraction; logarithmic-score displays use floating point.
There is no network access, RNG, GPU, external service, or installation.

results.json: exact fractions and displayed decimals, full policy leaves,
matrix checks, reference-cost sensitivity, and independent policy enumeration.
policy_tree.txt: human-readable branch decisions and posteriors.
ai_review.txt: scope and findings of the independent AI reviewer.
sources/retrieval_manifest.json: public source URLs, access date, file hashes,
retrieval outcomes, and errors. See sources/access_notes.txt for content limits.
sources/inherited_inputs.json: read-only inherited paths and hashes.
verification.json: final verification outcomes and inherited hash comparison.

collect_sources.py records the bounded initial public-source retrieval process.
It uses requests and pypdf, already present on this host. It refuses to replace
an existing retrieval manifest. Source collection is not needed for the exact
checks and should not be rerun to overwrite this evidence packet. Follow-up
source retrievals are recorded in the manifest.

Only iteration 01 is completed here. The coordinator should choose the next
substantive prompt after reading its results; iteration 02 has not been run.
No inherited reports, manuscripts, or other research threads were modified.
