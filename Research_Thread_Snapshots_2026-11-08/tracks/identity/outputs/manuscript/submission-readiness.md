# Submission readiness

Date: 8 November 2026

## Current status

**Revised after specialist-style and hostile internal review; ready for human specialist review, but not journal submission.**

The manuscript is now a visually checked 15-page paper with a narrowed endomorphic-replacement scope, a standard universal-group-reflection framing, expanded proofs, a complete Moore-machine-to-record example, portable verification, and explicit AI-review disclosure.

## Internal review outcome

Three independent AI referee simulations were run:

- finite-semigroup/algebraic-automata specialist: no counterexample; major framing revision required;
- zero-error/combinatorics specialist: no counterexample; minor clarifications required;
- hostile referee: reject as an original JALC paper before revision, principally for unresolved novelty, disconnected halves, and nonportable verification.

The reports and resolution are preserved under `reviews/`. Every actionable mathematical, expository, integration, and reproducibility issue was addressed. The reviews are internal computational assistance, not human peer review.

## Completed

- [x] Universal group-action quotient identified as established structure rather than claimed as a new general theorem.
- [x] Explicit factorization proposition through the maximal group image.
- [x] Minimum-idempotent proof expanded and terminology aligned with minimal-ideal theory.
- [x] Replacement restricted explicitly to endomorphisms of a fixed behavioral architecture.
- [x] Deterministic zero-error contract and functional characteristic-graph terminology clarified.
- [x] Exact cyclic boundary cases and singleton proof case clarified.
- [x] End-to-end Moore-machine family connecting the quotient and record halves.
- [x] Portable `python run_all.py` harness executes five implementations and verifies all reported stable counts.
- [x] PDF compiled and rendered page by page; no clipping, overlap, unresolved references, or LaTeX warnings.
- [x] B-Theory/The MIND relevance retained without consciousness or personal-identity overclaim.

## Required before submission

1. **Human finite-semigroup priority review.** Determine whether the exact one-minimum-idempotent component graph is published under another name and whether it offers a defensible incremental contribution beyond the standard group reflection.
2. **Contribution/venue decision.** Without a positive priority determination or an additional theorem, treat the work as a rigorous synthesis or B-Theory technical research manuscript rather than an original JALC article.
3. **Author verification.** Brian should check every theorem, proof, citation, interpretive claim, author detail, and AI disclosure.
4. **Submission infrastructure.** Add stable public artifact links or an archival DOI, ORCID/institutional details if applicable, and the selected venue’s template and declarations.

## Venue decision

### Conditional technical route: Journal of Automata, Languages and Combinatorics

The subject matter fits its automata/algebra/graph/coding scope. This route is justified only if human review identifies a publishable increment or a new technical result is added. The internal hostile review does not support submitting the current synthesis as an original JALC article.

Official scope: https://jalc.de/aims_and_scope.html

### Research-note route

If the component formula is standard or elementary, retain the paper as a transparent B-Theory/The MIND mathematical research manuscript or seek a venue that accepts expository/interdisciplinary synthesis.

### Conceptual route

`Minds and Machines` would require a separate substantial revision with a broader philosophy-of-mind and machine-identity literature review. The current paper is not shaped for that route.

## Current recommendation

Use the revised PDF and `specialist-review-request.md` for a real human priority check. Do not submit the paper to a journal until that response and the author verification are complete.

## Reproducibility

From the supplement directory, run:

```text
python run_all.py
```

The portable harness passed all five implementations under Python 3.10.11 and verified every stable count cited in the manuscript.
