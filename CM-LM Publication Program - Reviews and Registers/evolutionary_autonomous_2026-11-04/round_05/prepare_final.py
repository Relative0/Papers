from pathlib import Path
from hashlib import sha256
import ast,json,re
H=Path(__file__).resolve().parent
P=H.parent
prior=P/'round_04'
def put(n,t): (H/n).write_text(t,encoding='utf-8')
base=P.parent
files=[p for d in [P/'round_01',P/'round_02',P/'round_03',prior,base/'EVOLUTIONARY_PROOF_PILOT_2026-11-04'] for p in d.rglob('*') if p.is_file()]
assert not (H/'input_hashes.json').exists()
put('input_hashes.json',json.dumps({str(p.relative_to(base)).replace('\\','/'):sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
t=(prior/'manuscript_v2.tex').read_text(encoding='utf-8')
t=t.replace('version 2, assembly corrections','final research source, iteration 5')
start=t.index("The closest local antecedent")
end=t.index('General parabolic-curve',start)
t=t[:start]+r'''The closest local antecedent is Cuf\'i-Cabr\'e and Fontich \cite{CF-2020}.
Set $u=d$, $v=-(h+d)r/h$. This locally invertible analytic change gives
\[
u'=u+hv,\qquad v'=v(1-u/\beta)(1+hv/(h+u)).
\]
Their reduced form (2.2) has $c=h>0$, $p=0$ (take $k=4$),
$q(u)=-u/\beta$, $l=2$, and analytic remainder
$hv^2(1-u/\beta)/(h+u)$. Thus $k>2l-1$ and $b_l=-1/\beta<0$:
the analytic case-3 hypotheses of Theorem 2.1 hold. That theorem supplies a
local invariant parameterization, $C^1$ at the origin and analytic away from
it, with $K^v_2=-1/(2\beta h)$ and restricted quadratic coefficient
$R_2=-1/(2\beta)$. These match our independently derived local coefficients.
This local existence result does not by itself identify the global basin or
prove the switched terminal-margin estimate. No additional global regularity
claim is imported. '''+t[end:]
needle='All asymptotic statements fix the critical initial state.'
comparison=r'''Two accessible discrete-control comparisons help delimit the claim.
Sadraddini and Belta \cite{SB-2016}, Theorem 1, construct a robust controlled
invariant lower set from a safe finite control sequence whose worst-disturbance
endpoint is below its start; Theorem 2 studies attraction under repetition.
Their state/disturbance monotonicity, rectangular disturbance bounds and
lower-set safety specification support a chosen repeated control policy.
Here the tail after one prescribed intervention is arbitrary and the objective
is its sharp infimum margin; their result does not establish our delay law or
justify a periodic worst schedule.

Liu, Yang and Ozay \cite{LYO-2020}, Theorem 1, reconstruct the maximal controlled
invariant set for a linear discrete system with persistent input delay from an
auxiliary set and finite-prefix constraints. Their setup has polytopic bounds
and uses the predecessor-limit assumption $C_{\max}=V_\infty$ (Proposition 1).
This is related methodology for handling a forced initial interval, but its
continuing feedback/disturbance quantifiers differ from our one-time first-use
deadline and adversarial switching tail. Neither comparison clears historical
priority. The present scope is best presented as a focused technical note or
companion analysis of this fixed graded realization.

'''
t=t.replace(needle,comparison+needle)
entries=r'''\bibitem{SB-2016}
Sadra Sadraddini and Calin Belta.
\emph{Safety Control of Monotone Systems with Bounded Uncertainties}.
IEEE CDC, 2016. DOI: 10.1109/CDC.2016.7799014.
\url{https://sadraddini.com/wp-content/uploads/2018/04/cdc16monotone.pdf}.
\bibitem{LYO-2020}
Zexiang Liu, Liren Yang and Necmiye Ozay.
\emph{Scalable Computation of Controlled Invariant Sets for Discrete-Time Linear Systems with Input Delays}.
ACC, 2020; arXiv:2003.04953.
\url{https://web.eecs.umich.edu/~necmiye/pubs/LiuYO_acc20.pdf}.
'''
t=t.replace(r'\end{thebibliography}',entries+r'\end{thebibliography}')
put('manuscript_final.tex',t)
# Extract only the pure text converter; do not execute the earlier revision script.
tree=ast.parse((prior/'revise_assembly.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
env={'re':re}; exec(compile(ast.Module(body=[fn],type_ignores=[]),'converter','exec'),env)
txt=env['readable'](t).replace('Version 2, 4 November 2026','Final research source, 4 November 2026')
put('manuscript_final.txt',txt)
put('bibliography.tex',r'\begin{thebibliography}'+t.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0]+r'\end{thebibliography}'+'\n')
bib=(prior/'references.bib').read_text(encoding='utf-8')
for key,author,title,url in [
('SB-2016','Sadra Sadraddini and Calin Belta','Safety Control of Monotone Systems with Bounded Uncertainties','https://sadraddini.com/wp-content/uploads/2018/04/cdc16monotone.pdf'),
('LYO-2020','Zexiang Liu and Liren Yang and Necmiye Ozay','Scalable Computation of Controlled Invariant Sets for Discrete-Time Linear Systems with Input Delays','https://web.eecs.umich.edu/~necmiye/pubs/LiuYO_acc20.pdf')]:
 bib+='\n@misc{'+key+',\n author={'+author+'},\n title={'+title+'},\n year={'+key[-4:]+'},\n url={'+url+'}\n}\n'
put('references.bib',bib)
put('CLAIM_SOURCE_NOVELTY_REGISTER.txt',(prior/'CLAIM_SOURCE_NOVELTY_REGISTER.txt').read_text(encoding='utf-8').replace('ROUND 04','FINAL ROUND 05')+'\nFINAL POSITIONING UPDATE\nDirect source checks and exact theorem comparisons are in PRIMARY_SOURCE_COMPARISON.txt\nand the final manuscript relation-to-prior-work section. The local critical geometry\nis an independently derived special case of established nilpotent-parabolic theory.\nThe specific global basin/fairness and terminal-margin transfer remain model-specific\nresults with unresolved historical priority. Recommended format: focused technical\nnote or companion, not a new matrix algebra/general fuzzy logic paper.\n')
put('PRIMARY_SOURCE_COMPARISON.txt','''FINAL BOUNDED PRIMARY-SOURCE COMPARISON — 2026-11-04
Actual documents opened; no new application or theorem was sought.

CF-2020: https://mat.uab.cat/dpt/Publ/prep/p04_20.pdf
Inspected PDF pp. 2-4, reduced form (2.2), case classification, Theorem 2.1.
Hypothesis-to-map and coefficient correspondence are explicitly written in the
final manuscript. The p=0 choice permits k=4; case 3 does not require a_k nonzero.
Classification: local special case, not new parabolic methodology.

SB-2016: https://sadraddini.com/wp-content/uploads/2018/04/cdc16monotone.pdf
Inspected problem formulation, Definition 4, Lemma 1, Theorems 1 and 2 (pp. 1-3).
Classification: related discrete monotone safety/control methodology. The manuscript
records its hypotheses and differing quantifiers; no direct delay-law implication.

LYO-2020: https://web.eecs.umich.edu/~necmiye/pubs/LiuYO_acc20.pdf
Inspected Section II, Proposition 1, construction (14)-(17), Theorem 1 and proof.
Classification: related persistent-input-delay invariant-set reconstruction.
The manuscript records the predecessor-limit assumption and contract distinction.

BOUNDED SEARCH
Queries included discrete switched terminal margin/delay, first switching time,
discrete monotone safety/intervention, and discrete terminal-cost sensitivity.
Initial results often concerned state delays, dwell time or stabilization; these
were not treated as exact antecedents merely because their titles mention delay.
The two accessible discrete papers above are relevant comparisons identified by
this search, not a claim that they are the uniquely closest papers in all literature.
No exact theorem with this fixed map, one protective update, arbitrary tail and
sharp cubic/logarithmic margin was identified. Non-detection is not priority proof.

DECISION
Inherited methods: monotone comparison, invariant-region/bracketing arguments,
parabolic expansions. Independently derived special case: local critical geometry.
Candidate contribution: explicit terminal-margin transfer with full-prefix accounting
and exact first-use delay/deadline statement for the declared network.
Recommend a technical note/companion. Historical priority and journal suitability
remain scholarly judgments requiring external review before publication claims.
No mathematical proof in the manuscript depends on importing these external theorems.
''')
put('M1_M4_CLOSURE.txt','''Final source checked against round_04/hostile_review_v1.txt and its frozen snapshot.
M1: outer certificate is mathcal B(s_0), not the later scalar B.
M2: uniqueness explicitly refers to the basin-separating graph.
M3: internal SM-2017 bibliography provenance removed; retained in source ledger.
M4: ARTIFACT_INDEX.txt and REPRODUCIBILITY.txt supplied with resolvable paths.
The round-04 v1-to-v2 delta contains these editorial changes and version identifier
only; the final mathematical body through the deadline section is byte-for-byte
unchanged from v2. Changes this round are positioning/references/version metadata.
The original hostile report is preserved unedited in round_04.
''')
put('REPRODUCIBILITY.txt','''FINAL REPRODUCIBILITY GUIDE
This package is source/text only; no compiler retry or PDF/layout validation.
Relative retained paths are from the parent evolutionary_autonomous_2026-11-04:
round_02/certified_checks.py and certified_results.json (663 retained assertions).
round_02/independent_round02_checks.py and independent_round02_checks.json (1426).
round_03/certified_checks.py and certified_results.json (226).
round_03/reviewer_independent_checks.py and reviewer_independent_checks.json (910).
round_04/reviewer_checks.py and reviewer_checks.json (1639).
These 4864 earlier assertions are retained evidence, not new round-05 executions.
Do not run earlier scripts in place because they write receipts. Copies or separate
audit implementations must write only inside round_05. Exact fractions, not display
approximations, certify bounds. Far fixed-orbit examples remain retained unless
the final audit explicitly says otherwise. Finite checks do not prove continuum
statements. Current audit code/results and exact command are identified in
final_audit.txt and audit/. No dependency installation is authorized.
Available author interpreter: C:/Users/brian/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe
Available SymPy interpreter: C:/Users/brian/AppData/Local/Programs/Python/Python310/python.exe
The latter already has SymPy 1.14.0. Runtime is confirmed by auditor if used.
input_hashes.json preserves earlier inputs; manifest.json identifies final outputs.
qa_final.py validates source structure, text correspondence, references and hashes.
''')
put('ARTIFACT_INDEX.txt','''FINAL ARTIFACT INDEX
manuscript_final.tex — final conventional editable source, full proofs and examples.
manuscript_final.txt — matching readable text, formulas retained in TeX notation.
bibliography.tex; references.bib — matching bibliographic keys and sources.
CLAIM_SOURCE_NOVELTY_REGISTER.txt; PRIMARY_SOURCE_COMPARISON.txt — claim positioning.
M1_M4_CLOSURE.txt — closure of prior reviewer findings.
REPRODUCIBILITY.txt — retained/fresh distinction, interpreter and path guidance.
review_snapshot.tex/.txt; snapshot_sha256.txt — exact final snapshot sent to auditor.
final_audit.txt; audit/ — unedited fresh audit and independently reproduced checks.
AUDIT_RESPONSE.txt — point-by-point response and final disposition.
FIVE_ROUND_OUTCOME.txt — final verdict, blockers and concise five-round outcome.
prepare_final.py; qa_final.py; qa_record.json — assembly and source checks.
input_hashes.json; manifest.json — prior/final SHA-256 provenance.
Retained originals: ../round_04/manuscript_v2.tex, hostile_review_v1.txt,
ISSUES_AND_RESPONSE.txt; ../round_02 and ../round_03 proofs/checks as listed in
REPRODUCIBILITY.txt. Earlier files are inputs and remain unchanged.
''')
for ext in ['tex','txt']:
 (H/('review_snapshot.'+ext)).write_bytes((H/('manuscript_final.'+ext)).read_bytes())
put('snapshot_sha256.txt',sha256((H/'review_snapshot.tex').read_bytes()).hexdigest()+'\n')
print('Final source assembled and frozen:',sha256((H/'review_snapshot.tex').read_bytes()).hexdigest())
