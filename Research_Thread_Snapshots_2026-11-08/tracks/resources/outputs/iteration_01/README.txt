Iteration 1: resource-limited self-models

Read report.txt first. It contains assumptions, proofs, exact risk tables,
counterexamples, primary-source comparison, limitations, and the next question.

Deliverables:
  report.txt                Complete readable research report.
  exact_frontier.py         Standard-library exhaustive optimizer and witnesses.
  exact-results.json        Exact fractions, grids, state counts, controllers.
  independent_checks.py     Separate literal-table two-state verification.
  independent-checks.json   Successful independent implementation results.
  acquisition-ledger.json   Source URLs, dates, hashes, and reading-depth notes.
  provenance.json           Inherited-input hashes and fresh-source comparisons.
  ai-review.txt             Independent AI review and incorporated qualifications.
  deliverable-manifest.json SHA-256 hashes for this output bundle.

From this iteration_01 folder, with Python 3.10 or newer:
  python exact_frontier.py --output recomputed-results.json
  python independent_checks.py --results recomputed-results.json --output recomputed-independent.json

Only the explicitly named output JSON files are written by these commands.
All arithmetic comparisons are exact. The scripts use no third-party package,
network, GPU, API, paid compute, credential, Git action, or publication operation.
The recorded run covered the entire stated bounded search; it is not a random
sample of controllers. Timing is local verification time, not policy latency.

Fresh public source HTML/text was retained under the task's work/iteration_01/
sources directory for audit, not copied into this deliverable bundle. The source
acquisition utility is work/iteration_01/acquire_sources.py. Inherited files in
task-4 and task-2 were read only. No PDF was created or compiled.

This is iteration 1 only. The coordinator should read the findings and choose
the next substantive prompt before iteration 2. No follow-on experiment has
been started. The separate Mathematical Papers novelty investigation was not
modified or contacted.
