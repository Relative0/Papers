Continuous predictive robustness — iteration 02 of 03

Read report.txt for complete operational contracts, four theorem statements
and proofs, exact minimum budgets and obstructions, stochastic trace laws,
source comparisons, limitations, and the proposed final-iteration question.

checks.py              Self-contained standard-library exact rational checks.
checks_final.json      Final passing run with both independent continuous oracles.
checks.json            Preserved first passing run before the moment cross-check.
ai_review.txt          Fresh independent AI review; not external peer review.
source_registry.json   Actual primary URLs, access date and reading depth.
evidence_manifest.json Output integrity and inherited-file preservation checks.

Run with Python >=3.10, from this directory:
  python checks.py --output a_new_result_filename.json
The script refuses to overwrite a result. CPU runtime is about five seconds.
It uses no network, external packages, randomness, or paid resources.

The exact H=3 minimum is two probes for BOTH batch and online coverage. The
general closed form is a batch result. The compatible-grid theorem concerns
fixed-word universal certification, not arbitrary trace or sensing-history
equivalence. The stochastic example supplies a new explicit iid noise law;
it is not inferred from bounded adversarial uncertainty.

Iteration 01 and all inherited files are preserved. No Git commands were used.
This completes iteration 02 only. Coordinator selection precedes iteration 03.
