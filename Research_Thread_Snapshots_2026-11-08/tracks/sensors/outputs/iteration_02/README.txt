Iteration02: reliability change and mode-conditional reference guarantees
Read report.txt for the contract, proofs, policies, sources, and next question.

Main files:
  exact_model.py       exact likelihoods, Bayes policies, realization LP,
                       independent rational primal/dual certificate verifier
  certificates.json   nine rational primal and dual certificates
  results.json        exact fractions for comparisons, frontiers, failures
  compiled_policy.json 28-entry action/forecast table for updated h=1/4 policy
  iteration01_hashes.json complete iteration01 file hashes, before this work
  ai_review.txt       fresh independent AI review scope and findings
  verification.json  final verification and preservation results
  sources/            retrieval evidence, access notes, source PDFs/text

Verify existing certificates using Python standard library only:
  python -B outputs\iteration_02\exact_model.py --verify

Regenerate results and certificates using the installed scipy optimizer:
  python -B outputs\iteration_02\exact_model.py

Both commands can instead use the script's absolute path from any directory.
The optimizer only proposes candidates. Every claimed optimum is verified
using exact fractions, including primal feasibility, dual feasibility, reduced
costs and zero duality gap. --verify performs no optimization or network access.
No unbounded policy enumeration, GPU, paid service, or randomness is involved.

The staged interface mandates C before the transition and P after it, followed
by at most two reference readings. Certificates cover that interface only.
Costs of sensing are distinct from the total losses of the Bayes comparison.
Zero coverage has undefined selective error, not an accuracy claim.

Source retrieval is optional for reproduction and must not overwrite its saved
manifest. fetch_sources.py records the original requests. Direct MathNet access
failed403, but its primary abstract was read with the web tool. See access notes.

Iteration02 is complete. Iteration03 has not been performed.
