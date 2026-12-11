# Binary certificate replay

Use a scratch extraction. Python 3 and SymPy check the mixed witness. A C compiler builds the proof checker. Run these commands from the extracted root. Each DRAT check must print s VERIFIED. The computations certify the stated propositional exclusions and integer witnesses. Review the mathematical coverage argument in Section 7 of the accompanying revised Binary manuscript.

    sha256sum -c SHA256SUMS
    cc -O2 round-next-2026-11-26/checker/drat-trim.c -o drat-trim
    python -B central-2026-11-26/scripts/verify_rank_k.py
    python -B continuation-2026-11-26/scripts/binary_integer.py
    for p in round-next-2026-11-26/results/single-torsion-8 round-next-2026-11-26/results/rank-two-pruned-12 continuation-2026-11-26/results/binary-direct-none; do ./drat-trim "$p.cnf" "$p.drat" || exit 1; done
