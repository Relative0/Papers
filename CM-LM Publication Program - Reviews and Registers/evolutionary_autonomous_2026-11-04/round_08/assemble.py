from pathlib import Path
from hashlib import sha256
import json,ast,re
H=Path(__file__).resolve().parent
B=H.parents[1]
# Freeze every registered earlier input and all round07 artifacts before assembly.
inputs=json.loads((H.parent/'round_07/input_hashes.json').read_text(encoding='utf-8'))
for p in (H.parent/'round_07').rglob('*'):
    if p.is_file():inputs[str(p.relative_to(B)).replace('\\','/')]=sha256(p.read_bytes()).hexdigest()
if not (H/'input_hashes.json').exists():
    (H/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n',encoding='utf-8')
t=(H.parent/'round_07/parameter_note.tex').read_text(encoding='utf-8')
t=t.replace('Parameter Robustness and an Obstruction for Protective Switching','Protective Switching and Sharp Observation Margins in a Two-Node Ordinal-Sum System')
t=t.replace('Research note prepared for Brian','Research manuscript prepared for Brian')
t=t.replace('4 November 2026 --- supplementary iteration 2 (round 07)','4 November 2026')
t=t.replace('we analyze the same two-node product-ordinal-sum','we analyze a two-node product-ordinal-sum')
intro=r'''
\section{Introduction}
Graded realizations of Boolean readouts distinguish a positive logical output
from its distance to the threshold. We study how switching changes that
distance in a concrete two-node network. The principal questions are global:
which initial states admit zero margin, whether an eventual protective mode
is sufficient, and which admissible schedule gives the smallest margin.
The answers involve an exact basin boundary, a realizable greedy envelope,
and an exchange inequality identifying a periodic worst word.

This system supplies one explicit dynamical realization relevant to evolutionary
CM/LM representations: the logical conjunction/disjunction readouts are retained
while a mode selects the graded operation. The representation alone does not
determine this dynamics; the state domain, ordinal sums, duality and switching
contracts below are additional declared choices. Finite compositions remain
maps of the invariant state domain, but are not asserted to remain in the
two-element family of one-step maps. No closure under a new matrix product or
inverse is needed or claimed. The mathematical results concern this specified
realization, rather than every evolutionary CM/LM system.

The local critical geometry belongs to established nilpotent-parabolic theory
\cite{CF}. Our proofs are elementary and self-contained; the model-specific
schedule comparison, terminal-margin transfer and certified obstruction are
the contribution examined here. Related constrained-switching and monotone
safety results \cite{PEDJ,SB} are distinguished in the final discussion.
Historical priority remains unresolved.

'''
t=t.replace(r'\section{Maps and contracts}',intro+r'\section{Maps and contracts}')
old='In original coordinates $x=(1+r)/2$, $y=(1+s)/2$, these correspond to product\nordinal sums with knots $0,1/2,(1+q)/2,1$ and standard-negation duals.'
new=r'''For completeness, let $b_q=(1+q)/2$ and define $T_q$ on $[0,1]^2$ as
the product ordinal sum with blocks $[0,1/2],[1/2,b_q],[b_q,1]$.
Within a block $[l,u]$, its value is $l+(x-l)(y-l)/(u-l)$; between
blocks it is $\min(x,y)$. Set $S_q(x,y)=1-T_q(1-x,1-y)$.
The original update is $(x',y')=(T_q(x,y),S_q(x,y))$ on $(1/2,1]^2$.
The normalization $r=2x-1$, $s=2y-1$ gives the displayed maps: complementary
inputs lie in the common lowest block, hence $V$ is independent of the mode.
All finite states stay strictly above the threshold $1/2$.
An observation error strictly smaller than the margin in each coordinate
preserves this positive threshold readout. No error is injected into the
state recurrence in this definition.'''
assert old in t;t=t.replace(old,new)
t=t.replace('The full-trajectory observation margin is', r'''A schedule is an infinite word on $\{\alpha,\beta\}$; adaptive choices also
produce such a word along each trajectory. It is called fair if each symbol
occurs infinitely often, with no bound on gaps.
The full-trajectory observation margin is''')
t=t.replace('$M_n$ permits exactly', '$M_n$ is the infimum of that margin over words permitting exactly')
t=t.replace('$G_K$, for $K\\ge2$, permits no', '$G_K$, for $K\\ge2$, is the infimum over words with no')
fair=r'''
\begin{proposition}[Fairness and uniform margin]\label{prop:fair}
For any strict parameter pair, the uniform infima over arbitrary and fair
words agree and equal $R_H/2$, where $R_H$ is the terminal first coordinate
of the greedy orbit. This value is positive exactly when that orbit reaches
$s\ge\beta$ at a finite time.
If $\beta/2\le\alpha<\beta$, every critical initial point has positive
individual margin under each fair word, but its uniform fair infimum is zero.
Below the critical graph a fair zero-margin word exists. Above it all words
share a positive uniform margin.
\end{proposition}
\begin{proof}
The envelope comparison gives the lower bound and an arbitrary attaining
word. Every finite greedy prefix admits a fair extension; taking increasingly
long prefixes proves equality of the uniform infima. Since $r_1\le s_0$,
the full-path infimum is the terminal first coordinate divided by two.
After $s\ge\beta$, either $r\le\alpha$ and both laws fix $r$, or
$r\ge\alpha$ and both preserve the floor $\alpha$. Conversely $R_H>0$
forces $S_H=1$ and therefore a finite crossing.

In the sufficient range, Theorem~\ref{thm:global} applies at the first alpha
of any fair word. Its finite preceding prefix has positive coordinates.
The constant-beta critical orbit gives zero arbitrary, hence zero uniform
fair margin. Below the graph the beta orbit tends to $(0,S)$ with $S<\beta$.
Choose $S<c<\beta$ and a sufficiently late prefix so that $r<c$, $s<c$,
and $2r/(1-c/\beta)<c-s$. Alternate beta-alpha from there. Before any
putative first exit above $c$, a pair contracts $r$ by at most $c/\beta$
and raises $s$ by at most twice its starting $r$. Summing the geometric
budget excludes both a whole-pair and a half-pair exit. Thus $s<c$ forever
and $r\to0$, giving a fair zero word. The above-graph assertion follows
from global basin equality. No fair attainment of a positive worst margin
is asserted by equality of infima alone.
\end{proof}

'''
t=t.replace(r'\begin{lemma}[Exchange for every strict pair]',fair+r'\begin{lemma}[Exchange for every strict pair]')
refinement=r'''
\section{A fixed-parameter logarithmic refinement}
\begin{proposition}\label{prop:log}
Only in this proposition, fix $(\alpha,\beta)=(2/5,3/5)$ and a fixed
beta-critical initial point. Then
\[
M_n=\frac3{n^3}-\frac{21\log n}{n^4}+O(n^{-4}).
\]
The remainder constant and onset may depend on the initial point.
\end{proposition}
\begin{proof}
Lemma~\ref{lem:energy} gives
$r=(25/12)d^2-(625/216)d^3+O(d^4)$.
Substitution into $d'=d-(2/5+d)r$ yields
$d'=d-(5/6)d^2-(25/27)d^3+O(d^4)$.
Consequently, for $w_n=1/d_n$,
\[
w_{n+1}-w_n=a+\frac b{w_n}+O(w_n^{-2}),
\qquad a=5/6,\quad b=175/108.
\]
Already $w_n\sim an$ by Lemma~\ref{lem:energy}. First summation gives
$w_n=an+O(\log n)$. Hence
$1/w_n-1/(an)=O(\log n/n^2)$ is absolutely summable, as are the
$O(w_n^{-2})$ terms. Summing once more gives
\[
w_n=\frac56n+\frac{35}{18}\log n+O(1),\qquad
d_n=\frac6{5n}-\frac{14\log n}{5n^2}+O(n^{-2}).
\]
The one-use transfer bound~\eqref{eq:single} implies
$M_n=(125/72)d_n^3+O(d_n^4)$. Expanding its cubic proves the stated
coefficients $3$ and $-21$. All estimates use fixed parameters and a fixed
critical orbit; no parameter-uniform logarithmic law or constant $250$
is asserted.
\end{proof}

'''
t=t.replace(r'\section{A certified failure outside the sufficient range}',refinement+r'\section{A certified failure outside the sufficient range}')
t=t.replace('The supplied directed rational checks prove','The rational certificates detailed below establish')
t=t.replace('alpha. Write $\\epsilon_{K,j}', 'alpha, and set $r_*=r(t_1)=r_{K-1}$. Write $\\epsilon_{K,j}')
t=t.replace('The bracket, finite iterations and cap are reproducible in the companion code.','The bracket, finite iterations and cap are reproduced by the current-round\naudit code. The finite dyadic computations use the full piecewise maps and\nround both coordinates outward after each update; isotonicity propagates\nthe resulting enclosures.')
t=t.replace('The same primary antecedents apply.','The primary antecedents have distinct scopes.')
t=t.replace('This is a parameter extension of a\nfocused technical note, not a new general fuzzy or matrix-algebra theory.','The result is a focused theorem for the declared model; its scope does not\nextend automatically to general fuzzy or matrix-algebra systems.')
t=t.replace('Source/text only: no PDF/layout\nvalidation or compiler retry was performed.','This manuscript is supplied as source and a matching reading copy;\ncompilation and PDF/layout validation have not been performed.')
evidence=r'''
\section{Reproducible certificates and limitations}
The companion audit uses exact symbolic arithmetic and directed rational
state bounds. In particular, at $\beta=1/10$, $\alpha=1/20$, a positive
critical-graph cubic coefficient is allowed; at $\alpha=1/4$, $\beta=1/2$
the sufficient-range endpoint is tested. At these and other stated parameter
pairs, the exact initial point is specified implicitly as
$(\phi_\beta(\beta/3),\beta/3)$. Rational inner/outer certificates bracket
its first coordinate, and outward full-map propagation certifies positive
period-two margins. The obstruction uses the different exact implicit state
specified in its section. These computations corroborate proofs; finite tests
do not establish the continuum theorems or historical novelty.

The core proofs above do not depend on earlier manuscripts. Earlier fixed-orbit
tables and the former constant $250$ are not imported as parameter-uniform
claims. The remaining open classification is the maximal good parameter/state
region below $\alpha=\beta/2$; no further result on that region is claimed.
Observation-margin robustness does not imply robustness to process disturbances.

'''
t=t.replace(r'\begin{thebibliography}',evidence+r'\begin{thebibliography}')
(H/'manuscript.tex').write_text(t,encoding='utf-8')
bib=r'\begin{thebibliography}'+t.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0]+r'\end{thebibliography}'+'\n'
(H/'bibliography.tex').write_text(bib,encoding='utf-8')
tree=ast.parse((H.parent/'round_04/revise_assembly.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
env={'re':re};exec(compile(ast.Module(body=[fn],type_ignores=[]),'converter','exec'),env)
txt=env['readable'](t).replace('DELAY-SENSITIVE READOUT ROBUSTNESS IN A SWITCHED GRADED NETWORK','PROTECTIVE SWITCHING AND SHARP OBSERVATION MARGINS IN A TWO-NODE ORDINAL-SUM SYSTEM').replace('Version 2, 4 November 2026','Integrated manuscript, 4 November 2026')
(H/'manuscript.txt').write_text(txt,encoding='utf-8')
hashes={n:sha256((H/n).read_bytes()).hexdigest() for n in ['manuscript.tex','manuscript.txt','bibliography.tex']}
(H/'review_snapshot_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
print(json.dumps(hashes,indent=2))
