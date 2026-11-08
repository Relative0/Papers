Evolutionary CM/LM proof pilot — 4 November 2026

Read proof_pilot.tex for complete statements, proofs, limitations, and literature boundaries.
Run verify.py with Python 3.10 or newer; it uses only the standard library.
The generated verification_results.json records the bounded checks actually run.

Main finding: exact Boolean closure does not imply persistent threshold margin.
Strongest result: for a finite switched gate library, the optimal uniform margin
is determined by the greatest COMMON idempotent below the input bound. Two
ordinal-product laws individually guarantee margins 1/5 and 3/10 from input
9/10, but their alternation has zero uniform margin. The Boolean trajectory
and operator label remain true and AND throughout. Full proofs are in the note.
For a continuous conjunction T preserving the strict half-threshold and its
standard-negation dual, the greatest idempotent e <= a gives the exact optimal
uniform output margin e - 1/2 over all finite formulas with inputs in
[0,1-a] union [a,1]. The result extends to feedback networks. Repeated
conjunction proves sharpness. A coupled two-node example has positive uniform
readout margin exactly when x0+y0 > 3/2, although its Boolean orbit is always 11.

These are proved statements in the working note, but historical novelty is not
established. Standard t-norm powers, ordinal sums, cut domains, and deterministic
quotient criteria have strong antecedents. A September 2026 IJAR paper on
threshold-preserving companion logics requires a detailed specialist comparison.

The result covers formulas over T, its dual S, standard negation, and constants
0 and 1. It does NOT automatically cover residual implication, weighted pairing,
the Boolean frame inverse, or perturbations fed back into the state dynamics.
The latter require separate contracts. A counterexample shows that even a small
polynomial two-node map may admit no finite deterministic quotient refining the
observed bits; finite-horizon and nondeterministic abstractions remain possible.

No original manuscript was edited. This is a reviewable research note, not a
submission manuscript or independently refereed proof certification.

Build limitation: the app LaTeX compiler was attempted and failed before
compilation (MiKTeX internal error and bundled Tectonic access denied).
No PDF was produced or visually verified. The TeX source remains available.
