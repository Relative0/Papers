Iteration 2 — learned local actuator responses and compositional transfer

Start with report.txt. It contains the learning contract, full proofs, exact
risks, memory/code accounting, failure witnesses, primary-literature comparison,
limitations, and the focused question for iteration 3.

Files:
  report.txt                  Complete readable report.
  learning_checks.py          Exact learning/transfer calculations and ROM generator.
  check_rom.py                Independent bitstream decoder and exhaustive evaluator.
  exact-results.json          Fractions, sample threshold, risks, memory, worked path.
  rom-checks.json             Independent all-word verification results.
  modular-controller.rom      Fixed finite-state learning algorithm, 3,334 bytes.
  compiled-controller.rom     Same algorithm after encoding, identical 3,334 bytes.
  acquisition-ledger.json     Actual primary source URLs, access dates, hashes/depth.
  provenance.json             Preserved-input verification and source continuity.
  ai-review.txt               Fresh independent AI review; not peer review.
  deliverable-manifest.json   File hashes and sizes.

Reproduce with Python 3.10+ and no third-party packages, from this folder:
  python learning_checks.py --output-dir rerun
  python check_rom.py --directory rerun

These commands write only the named rerun directory. Main code uses exact
integers/Fractions and runs in seconds on CPU. Raw public source HTML/PDF/text
and acquisition tooling remain in work/iteration_02/sources and its parent.
Source files are research intermediates, not redistributed publications.

ROM format (MSB first): seven 16-bit integers d,n,m,S,total,eta_num,eta_den;
B=ceil(log2 S) initial-state bits; total*S*2 next-state entries of B bits;
S*2^d readouts of d bits; total addresses of ceil(log2 d)+1 bits (component,
local setting); trailing zero padding to whole bytes. The schedule address
means set the whole training context to that local setting, then read that
scalar component port. Known command is zero. Header and ROM are immutable;
unknown response values are acquired into the counted data register.

Preservation: iteration_01 and selected inherited inputs were hashed before
this work and checked again at packaging. Only iteration_02 directories were
written. No Git command, publication, outside messaging, GPU, paid API,
credential access, or security changes. This completes iteration 2 only.
