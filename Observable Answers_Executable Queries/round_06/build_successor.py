"""Controlled source/text successor; no compilation or earlier-round writes."""
from pathlib import Path
import hashlib,json,re,difflib
H=Path(__file__).resolve().parent
P=H.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
snap=H/'PRIOR_SNAPSHOT.json'
if not snap.exists():
    snap.write_text(json.dumps({str(p.relative_to(P)):sha(p) for i in range(1,6) for p in (P/f'round_{i:02d}').rglob('*') if p.is_file()},indent=2)+'\n')
old=(P/'round_05/draft/main.tex').read_text(encoding='utf-8')
s=old.replace('Round 5, version 1.0 (source edition)','Round 6, version 1.1 (source edition)')
s=s.replace('the adaptive worst optimum is $b+1$. Expected adaptive cost is at most $b+1$\nunder any prior, in particular the uniform rational prior used in the checks.',
'''every correct policy uses at least $b+1$ queries on every input. Reading the
address and then its selected data bit uses exactly $b+1$ queries on every input.
Thus both the adaptive worst optimum and the expected optimum under every
fixed prior are exactly $b+1$, including priors with zero-mass feasible states.''')
a=s.index('Read the address, then the selected data sensor, for the adaptive upper bounds.')
b=s.index('\\section{A worked CM/LM interface',a)
s=s[:a]+r'''Fix any terminating feasible transcript ending at a correct leaf with answer
$v$, and consider the coordinate values acquired along that particular path. Every full input agreeing with those values follows the
same transcript: inductively the deterministic policy sees the same earlier
readings and chooses the same next test. Thus the consistent inputs form the
entire subcube specified by the distinct coordinates read on that path.

Suppose $r$ address coordinates remain unread. Exactly $2^r$ addresses are
compatible with the transcript. For each such address $i$, coordinate $d_i$
must have been read and must equal $v$. Otherwise, if it is unread, complete
the address to $i$ and set $d_i=1-v$, retaining every acquired value. If it was
read with a different value, simply complete the address to $i$. In either
case the full feasible cube supplies an input following this leaf but having
target $1-v$, a contradiction. Conversely, if every compatible addressed
coordinate has been read with the same value, the target is constant on that
subcube.

Consequently the path has read at least

\[
 (b-r)+2^r \ge b+1
\]
distinct coordinates, since $2^r\ge r+1$ for every integer $r\ge0$ (by induction).
For $b=0$ this requires the sole data coordinate, so the same proof applies.
Additional irrelevant tests cannot reduce this count. Although our model uses
each test at most once, allowing repeated queries at unit price cannot weaken
the lower bound: total queries are at least distinct queried coordinates.

Reading all address bits and then the selected data bit attains $b+1$ on every
input. Therefore it is simultaneously optimal at every input. For any fixed
prior $p$, summing the pointwise lower bound gives
$\sum_xp(x)C_T(x)\ge(b+1)\sum_xp(x)=b+1$, attained by the same policy.
No full-support assumption on $p$ is needed.
\end{proof}
This is the ordinary decision-tree certificate argument: a leaf's observations
certify its answer, and here every input has certificate complexity $b+1$.
The standard pointwise certificate and strict instance-optimality definitions
are given in \cite[Definitions 2.2 and 2.5]{grossman}. The derivation above
specializes those established notions; no historical-firstness claim is made.
It replaces the weaker polynomial-degree proof in the preceding source edition.

The full feasible cube is essential. A prior changes weights, not which inputs
require exact answers. A promise changes feasibility: for $b=1$, restricting
to $d_0=d_1$ permits reading only $d_0$, at cost $1$, even with both addresses
possible. Concentrating a prior on those same inputs while keeping the entire
cube feasible still requires cost at least $2$ on every path of an exact policy.
Restricting feasibility to a single known input even permits zero tests.

The static-to-worst and static-to-optimal-expected ratios are both exactly
$(k+b)/(b+1)$ for every prior, and diverge with $b$. The static subset here is
globally fixed and all its readings are paid; it must be sufficient on the full
cube. Supplying the address free changes that comparator: conditional static
selection can then choose its single relevant data coordinate. Composite
sensors, bounded-error answers and nonunit prices are outside this proposition.

'''+s[b:]
a=s.index('\\bibitem{cmlm}')
b=s.index('\\bibitem{domingos}',a)
s=s[:a]+r'''\bibitem{cmlm} Brian Theory. \emph{Correspondence and Logical Matrices:
A Typed Boolean Operator Calculus}. September 27, 2026 revision, public
reading copy 1. Sections 3.2, 4 and 5.1; Theorems 3.1, 4.1 and 5.4.
\url{https://www.b-theory.com/manuscripts-html/correspondence-matrices/}.
Accessed 4 November 2026. The linked public source package's
\texttt{manuscript.tex} has the same SHA-256 as the local source cited in the
preceding edition; exact provenance is recorded in the accompanying note.
This public working manuscript is not presented as externally peer reviewed.
'''+s[b:]
a=s.index('\\bibitem{nisan}')
b=s.index('\\bibitem{szyfelbein}',a)
s=s[:a]+r'''\bibitem{grossman} T. Grossman, I. Komargodski and M. Naor.
Instance Complexity and Unlabeled Certificates in the Decision Tree Model.
\emph{LIPIcs, ITCS 2020}, 151:56:1--56:38, 2020.
\url{https://doi.org/10.4230/LIPIcs.ITCS.2020.56}.
'''+s[b:]
# The old reproduction paragraph would otherwise incorrectly imply copied scripts.
a=s.index('Run Python 3.10 or later')
b=s.index('\\begin{thebibliography}',a)
s=s[:a]+r'''The preserved rounds 1--5 contain the static/adaptive implementations,
matrix checks and independent policy verifier. Their historical counts are
unchanged. Round 6 adds an independent partial-assignment certificate check and
skeptical review; these new checks are recorded separately in its audit folder.
Exact commands, source delta, prior hashes and public-source comparison are in
\texttt{REPRODUCIBILITY.txt}, \texttt{SOURCE\_DELTA.diff}, and
\texttt{PROVENANCE.txt}. The complete source is \texttt{draft/main.tex}.
Bibliography entries are inline. The text edition retains mathematical TeX.
No compiler was retried and no rendered PDF or layout verification is claimed.

'''+s[b:]
(H/'draft').mkdir(exist_ok=True)
(H/'draft/main.tex').write_text(s,encoding='utf-8')
(H/'SOURCE_DELTA.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile='round_05/draft/main.tex',tofile='round_06/draft/main.tex')),encoding='utf-8')
t=s[s.index('\\begin{abstract}'):s.index('\\end{document}')]
t=re.sub(r'\\(?:subsection|section)\{([^}]+)\}',r'\n\1\n',t)
t=re.sub(r'\\label\{[^}]+\}','',t)
t=re.sub(r'\\(?:cite(?:\[[^]]+\])?|ref)\{([^}]+)\}',r'[\1]',t)
t=re.sub(r'\\(?:emph|texttt|url)\{([^}]+)\}',r'\1',t)
t=re.sub(r'\\(?:begin|end)\{[^}]+\}','',t)
(H/'READING_COPY.txt').write_text('Round 6 v1.1 source transcription; equations retain TeX notation.\n'+t,encoding='utf-8')
print('Successor and exact source delta written; no earlier rounds modified.')
