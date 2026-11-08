"""Assemble a scholarly source draft from preserved proofs; no compiler invoked."""
from pathlib import Path
from hashlib import sha256
import json
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent

def read(round_, name):
    return (ROOT/round_/name).read_text(encoding='utf-8')

def section(text, start, stop):
    return text.split(start,1)[1].split(stop,1)[0]

basin=read('round_02','basin_note.tex')
delay=read('round_03','delay_note.tex')
header=basin.split(r'\title',1)[0]
front=r'''\title{Delay-Sensitive Readout Robustness in a Switched Graded Network}
\author{Scholarly working draft prepared for Brian}
\date{4 November 2026 --- version 1, source review draft}
\begin{document}
\maketitle
\begin{abstract}
We analyze a fixed two-node network switched between two product ordinal-sum
conjunctions and their dual disjunctions. A realizable monotone lower envelope
gives the exact worst-schedule readout margin. Its zero basin is bounded by a
continuous strictly decreasing involution with rational inner and outer
certificates. On this boundary every fair schedule has positive individual
margin, although the uniform infimum over fair schedules is zero. For a fixed
critical initial state, requiring a protective switch after $n$ uses of the
other mode gives the sharp full-trajectory margin
$M_n=3/n^3-21\log(n)/n^4+O(n^{-4})$.
A polynomial almost-invariant controls the transfer to the terminal margin
with an explicit error bound. A deadline on the first protective use has the
same asymptotics, supported by a proved late exchange comparison. The
contribution is model-specific switching-margin analysis; established monotone
and nilpotent-parabolic methods are acknowledged and historical priority
remains unresolved.
\end{abstract}

\section{Introduction and scope}
Boolean AND/OR readouts conceal how close a graded trajectory approaches its
threshold. In this example the readout stays positive at every finite time,
yet its worst observation margin can vanish. Switching assumptions matter:
fairness permits arbitrarily long initial delays, whereas a finite deadline
excludes them. We give both a global basin characterization and a quantitative
law for the cost of delaying the protective mode on its critical boundary.

The state, coupling and two modes are fixed throughout. The ordinal-sum
construction is standard \cite{KMP-III}. Monotone basin geometry and bracketing
have substantial antecedents \cite{BKP-2016,SM-2017,SKZA-2026}. Nilpotent-parabolic
theory closely anticipates the local critical geometry \cite{CF-2020}; the
particular switched terminal-margin transfer is the current candidate
contribution. The full comparison is given in Section~\ref{sec:position}.
No historical firstness is claimed.

'''
body=section(basin,r'\section{Declared system and quantities}',r'\section{Comparison and claim status}')
body=r'\section{Declared system and quantities}'+body
body=body.replace('A(s)',r'\mathcal A(s)').replace('B(s)',r'\mathcal B(s)')
body=body.replace('A(s_t)',r'\mathcal A(s_t)').replace('A(S)',r'\mathcal A(S)')
body=body.replace('$A$\n',r'$\mathcal A$'+'\n')
contract=r'''\section{Critical delay contract and main quantitative result}
A critical state is a point $(r_0,s_0)=(\phi(s_0),s_0)$ of
Theorem~\ref{thm:graph}. Fix one such state $z_0$ throughout this section and
all following asymptotics. Its constant-$\beta$ orbit has
$z_n=(r_n,\beta-d_n)$, $r_n,d_n>0$, and $(r_n,d_n)\to(0,0)$, with
\begin{equation}\label{eq:critical-low}
r'=r(1-d/\beta),\qquad d'=d-(h+d)r.
\end{equation}
The contract is exactly $n\ge0$ initial $\beta$ updates, then one $\alpha$
update, followed by arbitrary switching. Define $M_n$ as the infimum of
$\frac12\inf_{t\ge0}\min(r_t,s_t)$ over all such tails, including the entire
forced prefix. A first-use deadline $K$ permits the first $\alpha$ at any
index $0\le n\le K$, with no later restriction; denote its sharp margin by
$D_K$. Thus $K$ counts the allowed preceding $\beta$ updates, not the ordinal
number of the protective update.

'''
main=r'\section{Main result}'+section(delay,r'\section{Main result}',r'\section{Exact reduction, positivity and prefix accounting}')
prefix=section(delay,'At a critical state,',r'\section{A polynomial almost-invariant with explicit bounds}')
prefix=r'''\section{Reduction for the forced prefix}
Lemma~\ref{lem:envelope} applies after the forced prefix. The strict terminal
separation of Lemma~\ref{lem:separation} and the escape test of
Theorem~\ref{thm:escape} give the following argument.
At a critical state,'''+prefix
quant=r'\section{A polynomial almost-invariant with explicit bounds}'+section(delay,r'\section{A polynomial almost-invariant with explicit bounds}',r'\section{Status and limits}')
quant=quant.replace(r'\eqref{eq:low}',r'\eqref{eq:critical-low}')
quant=quant.replace('Use the constants','The scalar constants below are distinct from the certificate functions\n'+r'$\mathcal A,\mathcal B$. Use the constants')
quant=quant.replace('as round 2 established','by Theorem~'+r'\ref{thm:fairness}')
examples=r'\appendix'+'\n'+r'\section{Certified basin examples}'+'\n'+section(basin,r'\section{Certified numerical examples and independent agreement}',r'\section{Primary-source positioning}')
examples=examples.replace('A(9/25)',r'\mathcal A(9/25)')
examples+=r'\section{Certified delay computations}'+'\n'+section(delay,r'\section{Certified computations and their logical role}',r'\section{Primary-source comparison}')
position=r'''\section{Relation to prior work and limits}\label{sec:position}
The ordinal-sum inputs are established constructions \cite{KMP-III}. Related
decreasing basin boundaries occur in monotone difference equations
\cite{BKP-2016}; their equilibrium hypotheses differ from this map. Order
geometry and oracle bracketing are prior methodology \cite{SM-2017}.
Finite-abstraction invariant-set algorithms \cite{SKZA-2026} do not provide
finite exact continuum boundary membership here. All basin assertions above
were proved directly for the declared system.

The closest local antecedent is Cuf\'i-Cabr\'e and Fontich \cite{CF-2020}.
In our critical coordinates set $u=d$ and $v=-(h+d)r/h$. The low map becomes
\[
u'=u+hv,\qquad
v'=v(1-u/\beta)(1+hv/(h+u)).
\]
In their reduced-form notation this has $c=h$, pure-$u$ term $p=0$,
$q(u)=-u/\beta$, and $l=2$ (the zero $p$ can be represented with $k>3$).
The case-3 leading stable coefficient in their Theorem 2.1 is
$-1/(2\beta h)$; the restricted quadratic coefficient is $-1/(2\beta)$.
These match the local critical geometry. We therefore do not claim that
geometry or the parabolic mechanism as new. The global basin and switched
terminal-margin bounds here are proved separately. General parabolic-curve
asymptotics also have substantial theory \cite{LHS-2014}; its
tangent-to-identity hypothesis does not directly match our unreduced Jordan
linearization. No unproved smoothness of $\phi$ is imported.

The explicit transfer estimate~\eqref{eq:explicit}, full-prefix sharp margin
and first-use deadline law form the present candidate model-specific
contribution. The focused prior-source comparison does not establish priority.
First-use deadlines, bounded gaps and fairness are distinct from minimum or
average dwell-time contracts \cite{DRT-ADT}; no stability theorem from that
literature is applied here.

All asymptotic statements fix the critical initial state. No uniform entrance
index over the full curve, perturbation of the state at each update, stochastic
stability, or optimal periodic schedule under bounded gaps has been proved.
Observation margin refers to distance from the fixed threshold $1/2$ along an
exact trajectory. An observation error strictly smaller than that margin in
each coordinate preserves its positive readout; this is not a process-noise
claim. The labels remain AND/OR, and no new matrix multiplication, inverse,
matrix-specific algebra or general fuzzy-logic theorem is inferred.

\section{Reproducibility and evidence}
The proofs establish continuum assertions; finite checks corroborate algebra,
certificates and examples. Companion artifacts are indexed in
\texttt{ARTIFACT\_INDEX.txt} and \texttt{REPRODUCIBILITY.txt}. Retained
round-2 code checks the basin certificates and examples; retained round-3 code
checks the drift, transfer constants and critical-orbit enclosures. Independent
implementations and review reports accompany both. Appendix computations
identify which tests follow one fixed implicit critical state and which vary
the point on the curve. No rounded input is declared exactly critical.
This working draft is supplied as editable source and readable text.
Compilation and visual PDF/layout verification have not been performed.

'''
sources={}
for round_ in ['round_02','round_03']:
    for src in json.loads(read(round_,'sources.json'))['sources']:
        sources[src['id']]=src
(HERE/'source_register.json').write_text(json.dumps(sources,indent=2)+'\n',encoding='utf-8')
bib=[]
for key,src in sources.items():
    bib.append(r'\bibitem{'+key+'}\n'+src['authors']+'. '+r'\emph{'+src['title']+'}.\n'+str(src.get('version',src.get('year','')))+'.\n'+r'\url{'+src['url']+'}.\n')
bibliography=r'\begin{thebibliography}{9}'+'\n'+''.join(bib)+r'\end{thebibliography}'+'\n'
tex=header+front+body+contract+main+prefix+quant+position+examples+bibliography+r'\end{document}'+'\n'
(HERE/'manuscript_v1.tex').write_text(tex,encoding='utf-8')
(HERE/'bibliography.tex').write_text(bibliography,encoding='utf-8')
# Keep a readable companion with the complete formulas, proof text and labels.
# Math is retained in conventional TeX notation; no formulas are discarded.
def readable(tex):
    t=tex.split(r'\begin{document}',1)[1].replace(r'\maketitle','')
    t='DELAY-SENSITIVE READOUT ROBUSTNESS IN A SWITCHED GRADED NETWORK\nVersion 1, 4 November 2026\nPlain-text companion. Equations retain TeX notation.\n\n'+t
    t=re.sub(r'\\(?:section|subsection)\{([^}]+)\}',lambda m:'\n\n'+m[1].upper()+'\n',t)
    t=re.sub(r'\\begin\{(theorem|lemma|proposition|corollary)\}(?:\[([^]]+)\])?',lambda m:'\n'+m[1].upper()+(': '+m[2] if m[2] else '')+'\n',t)
    t=t.replace(r'\begin{proof}','\nPROOF\n').replace(r'\end{proof}','\nEND PROOF\n')
    t=re.sub(r'\\end\{(?:theorem|lemma|proposition|corollary|document)\}','',t)
    t=re.sub(r'\\(?:texttt|emph|textbf)\{([^{}]+)\}',r'\1',t)
    t=t.replace(r'\_', '_')
    return t
(HERE/'manuscript_v1.txt').write_text(readable(tex),encoding='utf-8')
if not (HERE/'input_hashes.json').exists():
    base=ROOT.parent
    files=[p for name in ['round_01','round_02','round_03'] for p in (ROOT/name).rglob('*') if p.is_file()]
    files += [p for p in (base/'EVOLUTIONARY_PROOF_PILOT_2026-11-04').rglob('*') if p.is_file()]
    (HERE/'input_hashes.json').write_text(json.dumps({str(p.relative_to(base)).replace('\\','/'):sha256(p.read_bytes()).hexdigest() for p in sorted(files)},indent=2)+'\n',encoding='utf-8')
snapshot=HERE/'review_snapshot_v1.tex'
assert not snapshot.exists(), 'Preserve existing snapshot; never overwrite it.'
snapshot.write_bytes((HERE/'manuscript_v1.tex').read_bytes())
(HERE/'review_snapshot_v1.txt').write_bytes((HERE/'manuscript_v1.txt').read_bytes())
(HERE/'snapshot_sha256.txt').write_text(sha256(snapshot.read_bytes()).hexdigest()+'  review_snapshot_v1.tex\n',encoding='utf-8')
print('Complete draft and frozen review snapshot:',len(tex.splitlines()),'lines;',sha256(snapshot.read_bytes()).hexdigest())
