# Public verification and internal-review package

This archive accompanies Brian Theory, *Recoverable Memory Under Finite-State Endomorphic Replacement: Universal Permutation Quotients and Trusted Replacement Records*, site reading copy 1, 8 November 2026.

## Run the checks

From the `checks` directory, run:

```text
python run_all.py
```

The runner uses Python 3.10+ and the standard library. It executes five finite implementations in isolated temporary directories and checks the stable counts summarized in `verification-summary.json`.

The public copy of `continuity_check.py` has one path-neutral portability edit: an optional historical integrity root points to the distributed directory instead of the author's machine. The public `run_all.py` also omits the local interpreter path from its JSON receipt. Neither change affects the mathematical enumeration or the stable counts. Machine-specific path metadata and the full archival package remain in the internal research record and are not published here.

## Scope

The analytic proofs carry the mathematical claims. Finite enumeration is corroboration, not proof of an infinite family, literature priority, or external peer review.

The `reviews` directory contains the AI-assisted specialist-style algebraic and zero-error reviews, hostile-referee report, and issue-resolution record. These are internal computational assistance, not human peer review. The literature audit records the qualified contribution boundary; a human specialist priority check of the explicit single-idempotent component formula remains open.

`SHA256SUMS.txt` records the files in this archive.
