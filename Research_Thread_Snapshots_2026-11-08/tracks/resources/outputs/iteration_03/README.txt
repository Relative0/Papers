RESOURCE-LIMITED SELF-MODELS — FINAL PACKAGE (ITERATION 3 OF 3)

Read report.html in a browser, or report.txt as plain text. Both contain the
consolidated claim ledger, proof arguments, assumptions, exact findings, primary
sources, limitations, and a five-minute video storyboard. No rendered video is
included. No additional experiment is required to complete this request.

Directory:
C:\Users\brian\Documents\Codex\2026-11-04\b-theory-resources\outputs\iteration_03

Replication (PowerShell, Python 3.10+ standard library, CPU only):
Set-Location 'C:\Users\brian\Documents\Codex\2026-11-04\b-theory-resources'
python outputs/iteration_03/audit_checks.py --output-dir work/iteration_03/recheck
python outputs/iteration_03/independent_checks.py --directory work/iteration_03/recheck

These commands put rerun artifacts in work/iteration_03/recheck, preserving the
delivered files. No network, credentials, external service, GPU, or installation
is needed. The main run writes two ROMs and exact-results.json. The second run
reads those files and writes independent-results.json. Expected status: passed.
Run times are not expected to reproduce exactly; the ROM bytes and risk fractions
are deterministic. Tests use exact integer/Fraction weights, no Monte Carlo seed.

ROM contract:
MSB-first bits. Header: eight unsigned 16-bit integers
(d=3,n=3,r=3,m=8,S=384,T=24,noise numerator=1,denominator=5).
Next: initial state in B=9 bits; then next-state values in B bits, ordered
t=0..23, state=0..383, y=0..1; then five output bits for each state=0..383 and
context=000..111. Outputs are (F1,F2,F3,gamma_A,gamma_B); unused terminal states
256..383 output zero. Then 24 addresses: context in 3 bits and zero-based
component in 2 bits. Seven trailing zero padding bits. Logical size 181505 bits,
file size 22689 bytes. The common interpreter and clock are separate resources.
Both ROMs must hash to:
14f6719798a978e3b5f930ff6111f7b12a7cf9c00d7d6aeb7b81b2a5718abc6b

Prior reports preserved unchanged:
C:\Users\brian\Documents\Codex\2026-11-04\b-theory-resources\outputs\iteration_01\report.txt
C:\Users\brian\Documents\Codex\2026-11-04\b-theory-resources\outputs\iteration_02\report.txt

Evidence sources retained from earlier iterations:
C:\Users\brian\Documents\Codex\2026-11-04\b-theory-resources\work\iteration_01\sources
C:\Users\brian\Documents\Codex\2026-11-04\b-theory-resources\work\iteration_02\sources
See acquisition-ledger.json for exact reading depth and raw hashes where acquired.
See provenance.json for prior-file preservation and deliverable-manifest.json
for final file hashes. The manifest omits itself to avoid a self-hash cycle.

Key distinctions: final response risk .104 versus gamma diagnosis error .186368;
joint reporting peak384 states versus prediction-only peak96; the 1/24 hidden
interaction bound is a loss contribution, not a universal total-risk formula.
All optimality claims are conditional on the specified finite world class and
fixed experiment. This is a reproducible research draft, not a consciousness
claim, novelty certification, or general architecture advantage.
