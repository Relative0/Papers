from pathlib import Path
import re,json,hashlib,shutil,difflib
H=Path(__file__).resolve().parent
P=H.parent
B=H/'companion_note'
for d in ['source','code','evidence','provenance']:(B/d).mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
snapshot=H/'prior_snapshot.json'
if not snapshot.exists():snapshot.write_text(json.dumps({str(p.relative_to(P)):sha(p) for i in range(1,7) for p in (P/f'round_{i:02d}').rglob('*') if p.is_file()},indent=2)+'\n')
old=(P/'round_06/draft/main.tex').read_text(encoding='utf-8')
def between(a,b):return old[old.index(a):old.index(b,old.index(a))]
pre=old[:old.index(r'\begin{abstract}')]
pre=pre.replace('Observable Contracts and Executable Acquisition', 'From Observable Answers to Executable Queries').replace('Technical companion working draft','Brian Theory').replace('4 November 2026\\quad---\\quad Round 6, version 1.1 (source edition)','5 November 2026\\quad---\\quad Technical report, version 1.0')
intro=r'''
\begin{abstract}
An answer can be determined by an abstract observation without being obtainable
from an available sensor library or executable measurement policy. This note
separates these three requirements for finite Boolean programs. It connects
static acquisition to weighted conflict covering, gives exact adaptive cost
recurrences, and proves that paid addressing requires at least $b+1$ queries
on every input, attaining the same optimum under every prior. A CM/LM example
shows why cancelled internal frames need not be observed; an outcome gate
shows why knowing a prerequisite differs from executing it. A small independent
verifier checks policy legality, outputs and costs. The contribution is an
expository synthesis with executable examples of established methods.
\end{abstract}

\section{Three questions about an observable answer}
For a program's required output, ask: what information determines it, which
available queries supply that information, and which query sequences are legal?
These questions become distinct when inputs must be acquired at a cost.
Tensor Logic's tensor-equation perspective motivates specifying the observable
interface of a computation \cite{domingos}. Correspondence and logical matrices
(CM/LM) make Boolean frames and pairing explicit \cite{cmlm}. Neither notation
alone supplies a measurement policy.

The underlying mathematics is established: functional dependency concerns
whether an answer is a function of given observations \cite{jiang}; relative
discernibility and test-cost reduction underlie static selection \cite{honko,min};
decision-tree certificates bound what a computation must learn
\cite{grossman}. This report connects these ideas through a common finite model,
worked counterexamples and reproducible code. Its addressing calculation is an
elementary certificate argument, not a claim of historical firstness. No
CM-exclusive algorithmic advantage or integrated Tensor Logic backend is claimed.

\section{Model and costs}
Fix a nonempty finite feasible set $\Omega$, required output $F:\Omega\to Y$,
free initial information $\alpha:\Omega\to A$, and binary coordinate or sensor
queries $s_j:\Omega\to\{0,1\}$. Write $m$ for the number of queries. Execution prices $c_j$ and installation prices
$a_j$ are nonnegative rationals; prior weights $p(x)$ sum to one. Exactness is
required on every feasible state, including those with zero prior weight.
Queries are deterministic, do not change the state, and occur at most once per
execution path. Policies use only $\alpha$ and acquired readings. A correct
leaf outputs $F(x)$ for every state reaching it. No extra action is required
after the answer is known. Unless specified otherwise, all queries are available.

An abstract representation $\beta$ suffices when $F=h\circ\beta$. In static
acquisition, $\beta=(\alpha,(s_j)_{j\in J})$ for one globally fixed subset $J$
chosen before $\alpha$ is revealed; every selected query is paid. Adaptive
policies start with $\alpha$ available and choose subsequent queries from their
readings. If $C_T(x)$ is path execution cost, the three objectives are
\[
 \max_x C_T(x),\qquad \sum_xp(x)C_T(x),\qquad
 \sum_{j\in U(T)}a_j,
\]
where $U(T)$ is the union of queries used across all feasible paths and initial
observations. Conditional static selection after learning $\alpha$ is a different
comparator. Storage, decoding, calibration and communication are not priced.

The coarsest abstract repair is $(\alpha,F)$: its classes are the nonempty
intersections of the original observation and target classes. Every refinement
determining $F$ must refine these intersections. This does not create a cheap
sensor for $F$. Likewise, replacing $F$ by an equal output leaves acquisition
optima unchanged when states, sensors, costs, prior and legal actions are fixed.

'''
cover=between(r'\section{Costed conflict covering}',r'\subsection{No coarsest attainable repair}')
cover=cover[:cover.index('For explicit tables, budgeted sufficiency')]
adaptive=between(r'\section{Exact adaptive acquisition}',r'\section{A paid-address separation}')
address=between(r'\section{A paid-address separation}',r'\section{A worked CM/LM interface')
address=address.replace('It replaces the weaker polynomial-degree proof in the preceding source edition.','')
matrix=between(r'\section{A worked CM/LM interface',r'\section{One outcome-gated availability rule}')
gate=r'''
\section{Sufficiency can fail to be executable}
Consider sensors $g,t$ with execution prices $0,1$, where $t$ is available only
after $g$ has actually been tested and returned $1$. On the full four-state
cube $(g,t)\in\{0,1\}^2$, target $t$ is statically determined by the single
sensor $t$. Nevertheless no exact legal policy exists: the only possible first
test is $g$, and its zero branch leaves both target values possible with no
legal remaining query. Giving that branch zero prior probability does not
remove its correctness obligation.

Now restrict feasibility to $(1,0),(1,1)$. Querying $g$ then $t$ is legal and
costs $1$. Every correct policy must acquire $t$, so this cost is optimal.
Although $g$ conveys no new information, its execution unlocks $t$. The belief
set before and after $g$ is the same; legal actions differ. Thus discarding
all non-splitting tests or recording only the belief set can destroy feasibility.

This outcome gate is stronger than a fixed precedence constraint, which requires
earlier tests irrespective of their answers \cite{szyfelbein}. No approximation
guarantee for that different model is imported. More general chronological
protocols require sufficient ordered history or an explicit protocol state.

\section{Checking a proposed policy}
The supplied verifier takes trusted explicit sensor/target tables, prices,
prior and prerequisite rules. Its certificate gives one root per attained
initial observation, test nodes with outcome branches, declared leaf answers,
and exact claims for worst, expected and installed costs. Prerequisites are
conjunctions of previously executed query outcomes. This restricted format
does not implement arbitrary history-dependent legal-action predicates.

For each feasible state, including every zero-prior state, the verifier follows
the proposed policy and checks prerequisites, branches and leaf answers. It
rejects repeated tests or cycles along a feasible execution path. Shared nodes
are checked under each reaching history; global graph acyclicity is not required.
The canonical serialization contains exactly the nodes and edges used by feasible
states. Unreachable branches must be omitted. A digest binds canonical model
JSON, not the authenticity or physical adequacy of those tables.

Acceptance certifies legal finite execution, exact answers and the three claimed
costs within this format. To see this, enumerate all feasible paths: their
individual price sums determine maximum and prior-weighted costs, and their
union of query labels determines installed cost. Every operational node and
edge is covered by the canonical check. Conversely, a legal canonical policy
with truthful answers and costs passes these checks. No comparison with other
policies occurs, so optimality is not certified. A retained fixture deliberately
accepts a correct three-query multiplexer policy although two queries suffice.

\section{Reproducibility and scope}
The accompanying Python 3.10+ package uses only the standard library. Run
\texttt{python -B code/run\_checks.py} from the package root. It reproduces
static selection, adaptive acquisition, matrix identities, policy verification
and the addressing certificate checks in temporary directories. Machine-readable
expected results are included. The README explains model formats, commands,
provenance and the distinction between validity and optimality.

The retained policy suite has five accepted fixtures and nineteen rejected
corruptions, including forged costs, missing branches and zero-prior failures.
The addressing audit exhausts 177,906 partial assignments for $b=0,1,2,3$ and
also checks sampled adaptive paths with repeated queries. These finite checks
support the proofs; they do not prove the all-$b$ statement. Full counts and
source hashes are supplied with the code, outside the report's narrative.

Explicit conflict construction costs $O(|\Omega|^2m)$ comparisons. Exhaustive
subset optimization is exponential in $m$; observed-outcome dynamic programming
has at most $3^m$ records, plus legal-action evaluation, protocol-state and
exact-arithmetic costs. The verifier traverses at most $|\Omega|m$ test steps,
plus schema, prerequisite and arithmetic work. Succinct encodings can have
large intermediates; none of these bounds proves a scalable tensor algorithm.

The examples distinguish semantic sufficiency, affordable acquisition and legal
execution. CM/LM supplies explicit frame and pairing structure for describing
the output contract; identical Boolean outputs with identical access assumptions
have identical acquisition optima. The report's value is this usable synthesis,
not a new learning result or exclusive computational advantage. No noisy sensing,
numerical-embedding guarantee, physical deployment or performance benchmark is
established.

\paragraph{Preparation and review.}
AI tools assisted with drafting, code and internal mathematical review. The
proofs and exact tests are available for inspection; internal AI reviews are
distinct from human peer review or proof-assistant verification. This source
edition has not been compiled or checked page by page.
'''
s=pre+intro+cover+adaptive+address+matrix+gate
bib=old[old.index(r'\begin{thebibliography}'):]
used={k for g in re.findall(r'\\cite(?:\[[^]]*\])?\{([^}]+)\}',s) for k in g.split(',')}
entries=re.split(r'(?=\\bibitem\{)',bib)
bib=entries[0]+''.join(e for e in entries[1:] if re.match(r'\\bibitem\{([^}]+)\}',e).group(1) in used)
if r'\end{thebibliography}' not in bib:bib+='\n'+r'\end{thebibliography}'+'\n'+r'\end{document}'+'\n'
# Keep publication prose free of development-history provenance details.
a=bib.index('Accessed 4 November 2026.')
b=bib.index(r'\bibitem{domingos}',a)
bib=bib[:a]+'Accessed 4 November 2026.\n'+bib[b:]
s+=bib
(B/'source/main.tex').write_text(s,encoding='utf-8')
t=s[s.index(r'\begin{abstract}'):s.index(r'\end{document}')]
t=re.sub(r'\\(?:subsection|section|paragraph)\{([^}]+)\}',r'\n\1\n',t)
t=re.sub(r'\\label\{[^}]+\}','',t)
t=re.sub(r'\\(?:cite(?:\[[^]]+\])?|ref)\{([^}]+)\}',r'[\1]',t)
t=re.sub(r'\\(?:emph|texttt|url)\{([^}]+)\}',r'\1',t)
t=re.sub(r'\\bibitem\{([^}]+)\}',r'\n[\1] ',t)
t=re.sub(r'\\(?:begin|end)\{[^}]+\}(?:\{10\})?','',t)
(B/'REPORT.txt').write_text('From Observable Answers to Executable Queries for CM/LM Programs\nBrian Theory | Technical report v1.0 | 5 November 2026\nText edition; equations retain TeX notation.\n'+t,encoding='utf-8')
(H/'editorial_delta.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile='round06/main.tex',tofile='technical_report/source/main.tex')),encoding='utf-8')
files={'static_selection.py':'round_01/sensor_repair.py','adaptive_acquisition.py':'round_02/adaptive.py','policy_checker.py':'round_05/policy_checker.py','test_certificates.py':'round_05/test_certificates.py','leaf_audit.py':'round_06/audit/leaf_audit.py'}
provenance={}
for dest,origin in files.items():
    shutil.copyfile(P/origin,B/'code'/dest)
    provenance['code/'+dest]={'origin':origin,'sha256':sha(P/origin),'change':'renamed only' if dest!=Path(origin).name else 'unchanged'}
for dest,origin in {'static_results.json':'round_01/results.json','adaptive_results.json':'round_02/results.json','certificate_fixtures.json':'round_05/certificate_fixtures.json','certificate_results.json':'round_05/certificate_results.json','leaf_audit_results.json':'round_06/audit/leaf_audit_results.json'}.items():shutil.copyfile(P/origin,B/'evidence'/dest)
for name in ['PROVENANCE.txt','PUBLIC_SOURCE_COMPARISON.json']:
    shutil.copyfile(P/'round_06'/name,B/'provenance'/name)
(B/'provenance/CODE_ORIGINS.json').write_text(json.dumps(provenance,indent=2)+'\n')
def words(x):return len(re.findall(r'\b[A-Za-z]+(?:[-\x27][A-Za-z]+)*\b',x[:x.index(r'\begin{thebibliography}')]))
(H/'EDITORIAL_RECORD.json').write_text(json.dumps({'source_word_tokens_before':words(old),'source_word_tokens_after':words(s),'measure':'English alphabetic tokens including TeX command names, excluding bibliography; not typeset word/page count','removed':'Development chronology, repeated review caveats, hardness/lazy-master exposition and secondary no-coarsest example. Prior full manuscript preserved.','retained':'Model, static cover, adaptive recurrence/installation proof, pointwise addressing theorem, CM/LM worked example, gate, verifier contract, sources and code.'},indent=2)+'\n')
print(json.dumps({'used_citations':sorted(used),'before_tokens':words(old),'after_tokens':words(s)}))
