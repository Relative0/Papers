# Research preservation checkpoint, 8 November 2026

This checkpoint preserves the current Papers working changes and the specified missing research packages as local Git commits. Nothing was pushed, published, deployed, moved, or deleted.

## Preserved work

- Finite-jet date/revision records, source/PDF, and review/QA evidence.
- Evolutionary research rounds and terminal-response proofs/manuscript/production history.
- Observable Answers, tensor-logic, quantum-instrument, chain-ring and related research sources, checks, results, reviews, and PDFs.
- Course integration sources, local lab, browser QA, and staged terminal-response site assets.
- [Research thread snapshots](../Research_Thread_Snapshots_2026-11-08/README.md): ten B-Theory research tracks, all 30 coordinator round reports, authored scripts/certificates/reviews, and the stable main self-diagnosis v0.3 and distinct companion v0.2.5 source/PDF packages. Copies have source-path and SHA-256 provenance; originals remain unchanged.

## Detached website worktree

The nested site checkout is a separate worktree of B-Theory Website. Its 13 existing changes were committed locally as `9b0ecfcc79057fdd34cfbb60f54212ad348665be`. No branch was switched and no website main branch was changed. Its detached worktree was clean after committing.

The 352,708-byte [checkpoint bundle](../site_integration_terminal_2026-11-08/parabolic-switching-checkpoint.bundle) stores only that new commit and required new objects, not the Website history. Git verified it successfully. It requires base commit `9006860e1b4ef15013382ceb70e6efdd64983e25`, available in the Website repository. The bundle and [file-hash receipt](../site_integration_terminal_2026-11-08/COMMIT_PRESERVATION_RECEIPT.json) protect the detached commit if the worktree is later removed.

To recover in an authorized Website repository that contains the prerequisite, run `git bundle verify <bundle-path>`, then `git fetch <bundle-path> HEAD:refs/heads/recovered/parabolic-switching-2026-11-08`. This creates a local recovery branch without publishing it. Check for an existing branch first. Integration/publication remains a separate task.

## Verification and boundaries

The [preservation receipt](COMMIT_PRESERVATION_2026-11-08.json) records exact scope. All baseline changed/untracked ordinary file bytes were preserved. Sources, PDFs, research evidence and QA screenshots were retained; only 14 reproducible MathML compiler intermediates were left ignored and unchanged. General duplicate ZIPs remain local. One unique source-archive README was extracted; the nested site bundle also contains its exact source/verification ZIPs.

Two frozen self-diagnosis source ZIPs are explicit archival exceptions to the collection's ZIP ignore. They preserve complete package/review lineage without importing compiler caches. Selected new text and nested archive contents passed a credential-pattern scan (not a guarantee that no secret could ever be present). Imported sources were rehashed after copying; each commit's staged bytes were checked against the working files. Existing mathematical claims and review statuses were not edited, and proof tests/site builds were not rerun for this preservation task.

The active `krichen-comparison-v025-2026-11-08` work was not frozen, to avoid claiming a completed snapshot of a running research task. Other unenumerated historical threads, the existing ignored archive vault, and older independent website repositories are not covered by an exhaustive recovery claim. Earlier historical uncertainties remain in [the existing access/coverage record](UNRESOLVED_AND_ACCESS.md). Completed future research requires another checkpoint.

Local commits alone are not an off-computer backup. Review the commit series and current remote status before a separately authorized push.
