Iteration 01: integral K2,2 secondary maps

Read report.txt first. It includes the full construction and proof,
the explicit 35-state k=2 model, the all-k family, source comparisons,
limitations, and two proposed next questions.

checks.json: exact results for RP2 and uniform k=2,3,4,5.
independent-checks.json: independent geometry/matrix/certificate replay,
primitive dual-cocycle checks, and raw Smith checks for the RP2 links
and full relative complex.

Reproduce with Python 3.10+ and SymPy:
  python check_k22.py
  python verify_certificates.py
  python record_sources.py

The first two commands write only this folder's generated certificates
and result JSON. The third records source hashes and file hashes.
No network is used by these reproduction scripts.

certificates/ contains raw chain bases/matrices, actual coarse-poset
relations, and explicit signed chains. sources/ preserves the retrieved
manuscript source and two primary full-text HTML snapshots.
source-inventory.json records URLs, access dates, hashes, reading scope,
and the hashes of inherited read-only inputs. file-manifest.json hashes
all files except itself. ai-review.txt labels the independent AI review.

No inherited files were edited. No Git command, external write,
publication, deployment, GPU, or paid API was used.
Iteration 1 ends here; the coordinator should select iteration 2.
