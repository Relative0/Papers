from pathlib import Path
import json
H=Path(__file__).resolve().parent
A=H/'audit';A.mkdir(exist_ok=True)
old=(H.parent/'round_07/certified_checks.py').read_text(encoding='utf-8')
# Deliberately exclude the historical finite-word sweep. Reproduce only the
# selected parameter boxes, algebra, full-map arithmetic and obstruction.
start=old.index('for alpha,beta in parameters:')
end=old.index('BITS=112')
code=old[:start]+old[end:]
code=code.replace('Round07 parameter identities, legal-word checks, and certified orbit boxes.','Round08 targeted parameter identities and certified orbit boxes.')
code=code.replace('for alpha,beta in parameters[:-1]:','for alpha,beta in [parameters[0],parameters[1],parameters[4]]:')
(A/'targeted_checks.py').write_text(code,encoding='utf-8')
register=(H.parent/'round_07/SOURCES_AND_CLAIMS.txt').read_text(encoding='utf-8')
register=register.replace('ROUND 07 — PRIMARY SOURCES AND CLAIM REGISTER','ROUND 08 — INTEGRATED CLAIM/SOURCE REGISTER')
register=register.replace('No expansion beyond the stated orders or','No parameter-general logarithmic expansion or')
register+='''

ROUND08 INTEGRATION ADDITIONS AND SOURCE STATUS
The preceding primary comparisons were verified directly in round07 and are
reconciled here with the actual integrated source. No new historical priority
search is represented as performed in this assembly turn.

prop:fair: complete proof now includes arbitrary/fair uniform-infimum equality,
finite escape, critical individual positivity in the sufficient range, and a
strictly subcritical fair-zero construction. No positive fair attainment follows
merely from equality of infima.

prop:log: the fixed pair (2/5,3/5) has M_n=3 n^-3-21 log(n)n^-4+O(n^-4).
The full reciprocal-summation proof is included in this source, using the
proved general critical expansion and transfer. Its scope fixes both parameters
and the critical initial state. No old appendix or universal 250 is needed.

Introduction/model: CM/LM relevance is explicitly a declared graded dynamical
realization. Domain closure under compositions does not assert closure inside
the two-mode family, a new matrix algebra, or a general fuzzy theorem.

The obsolete earlier statement that periodic worst words remain unproved is
not imported. The maximal good small-alpha region remains open. Earlier tables
are not republished as fresh evidence. Fresh targeted certificates are kept
in audit/, separate from all preserved historical results.
'''
(H/'CLAIM_SOURCE_REGISTER.txt').write_text(register,encoding='utf-8')
print('Prepared targeted audit and integrated claim/source register.')
