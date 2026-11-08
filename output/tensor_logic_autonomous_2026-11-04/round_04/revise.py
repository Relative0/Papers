"""Build successor from preserved round3 source, with explicit scoped edits."""
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent
source=(HERE.parent/'round_03/draft/main.tex').read_text(encoding='utf-8')
def change(old,new):
    global source
    assert source.count(old)==1,old[:90]
    source=source.replace(old,new)
change('Round 3, version 0.1','Round 4, version 0.2')
change('A leaf is\ncorrect precisely when $F$ is constant on its consistent states.',
       'A leaf is correct when its declared answer equals $F(x)$ for every\nconsistent feasible state. A correct answer can be assigned to a nonempty leaf\nprecisely when $F$ is constant on that leaf.')
change('A fixed sensor\nselection is chosen before paid readings. Whether it may depend on free $\\alpha$\nmust be specified; the separation in Section~\\ref{sec:address} uses constant\n$\\alpha$, avoiding this ambiguity.',
       'Throughout the static theorems a single sensor subset is selected globally,\nbefore the value of $\\alpha$ is revealed. Its decoder may use $\\alpha$. Adaptive\npolicies start after $\\alpha$ is available; their installed union is taken across\nall feasible initial observations. Conditional static selection after observing\n$\\alpha$ is a different optimization problem, not the static comparator here.\nThe separation in Section~\\ref{sec:address} uses constant $\\alpha$.')
change('with\npolynomial table work per record and exact rational arithmetic whose bit cost\nmust also be charged.',
       'with polynomial explicit-table work per record, plus the cost of evaluating\nthe legal-action predicate at that record. A supplied availability oracle is\nnot free; its cost and representation are part of the input contract. Exact\nrational arithmetic bit costs must also be charged.')
change('a separate reviewer checked\n4,096 recurrence cases and 100 further implementation cases.',
       'a separate reviewer reported 4,096 recurrence cases and 100 further\nimplementation cases. Those additional reviewer-only harnesses were not retained;\ntheir counts are audit testimony rather than independently rerunnable artifacts.\nThe retained 300-case enumerator is the reproducible evidence for this draft.')
change('A\nseparate hostile manuscript review remains outstanding.',
       'A separate hostile review of version0.1 found no fatal or major mathematical\ndefect and requested minor clarifications, incorporated here. This is AI-assisted\nreview, not human peer review or proof-assistant certification.')
change('Exact workspace source path and hash are supplied\nin the accompanying claim register.',
       'Exact workspace source path and hash are supplied in the accompanying claim\nregister. This unpublished reference is locally available, not a public\nbibliographic dependency. The specific frame and pairing identities used here\nare displayed and derived in Section~\\ref{sec:worked}.')
new=r'''
\section{Independent checking of a proposed policy}\label{sec:certificate}
The optimizer and verifier have different obligations. The verifier takes trusted
explicit sensor/target tables, prices, a rational prior and prerequisite semantics,
then checks an untrusted proposed finite policy. It neither searches for a policy
nor imports the optimizing code. A model digest binds the certificate to the
chosen input bytes; it does not authenticate physical truth or the source of
those tables.

Our bounded format supports binary sensors, integer target labels, string-valued
initial observation labels, and prerequisite conjunctions of previously observed
test outcomes. Each required pair $(j,v)$ means test $j$ must actually have been
performed and returned $v$. This restriction is narrower than an arbitrary
history-dependent legal-action predicate. The certificate contains a root per
attained initial observation, a finite node map, declared leaf answers, and exact
rational claims for worst, expected and installed costs. Shared nodes allow a
decision DAG; a shared node is checked under every feasible history reaching it.

For each feasible state the verifier follows the corresponding root, evaluates
each proposed test against the trusted table, checks prerequisites against the
actual acquired history, and requires its resulting branch to exist. Repeated
tests or cycles are rejected. At termination it checks the declared answer,
including in every zero-prior state. It accumulates execution cost on each path
and installation prices over the union of tested sensors. It then recomputes
the maximum, prior-weighted sum and installed-union sum and checks the claims.

We use a canonical format: stored nodes and edges must occur on at least one
feasible-state path. Unreachable branches may be omitted and must be pruned if
stored. This is a serialization restriction, not a mathematical requirement to
answer an impossible history. A zero-prior feasible path is still reachable
for these checks. Rejection of a certificate does not prove that no other policy
exists.

\begin{proposition}[Validity of the explicit policy check]\label{prop:checker}
For the stated trusted model and canonical format, acceptance certifies legal
finite execution, exact leaf outputs on all feasible states, and equality of
the three claimed costs with that policy's actual costs. It does not certify
optimality. Every legal canonical finite policy in this supported format with
truthful exact claims is accepted.
\end{proposition}
\begin{proof}
Deterministic readings and a fixed root for each initial observation determine
one path for each state. The verifier enumerates all such states. Each visited
test satisfies its declared trusted prerequisites and has a corresponding edge;
no test repeats and no cycle occurs. Each leaf answer equals the trusted target,
so every enumerated execution is legal and correct. All feasible states are
enumerated regardless of prior mass. Their summed path prices determine the
worst and expected costs, and their union of test labels determines installed
cost. Canonical coverage ensures that no stored operational branch or node is
left outside these checks. Exact arithmetic makes the claim comparisons exact.
Conversely, a legal canonical policy with truthful outputs and prices satisfies
each of these checks by definition. None of the checks compares its price to
another feasible policy, so optimality does not follow.
\end{proof}

The implementation deliberately accepts a policy reading all three bits of the
two-address multiplexer at execution cost3, although the adaptive optimum is2.
This is a regression test against conflating validity with optimality. It also
accepts zero-cost prerequisite execution, sunk initial information, unequal
worst/expected prices and a shared-node policy. Nineteen deliberate corruptions
are rejected: wrong zero-prior answers, omitted feasible branches, incorrect
branch targets, forged prices, prerequisite bypass or injection, repeated tests,
cycles, missing initial roots, unknown sensors, model mismatch, unsupported
optimality claims, and unreachable stored data. Fixtures are retained as JSON,
not generated by the optimizer.

With $N$ explicit states and $m$ sensors, each accepted path uses at most $m$
tests. Beyond schema inspection, the checker takes $O(Nm)$ traversed steps,
plus prerequisite-list evaluations and exact arithmetic. The model size, stored
node/edge size and rational bit lengths remain charged. This is an explicit-table
verifier, not a parser hardened for arbitrary hostile byte streams, a proof of
model adequacy, or a new proof-carrying acquisition theorem.

'''
change('\\section{Representation cost, evidence and limitations}',new+'\\section{Representation cost, evidence and limitations}')
change('Round3 adds\nonly checks for the newly worked matrix interface and its distinct pairings.',
       'Round3 added checks for the worked matrix interface and distinct pairings.\nRound4 adds the separately implemented certificate checks described above;\nprior-round results are preserved without gratuitous reruns by the author.')
change('Generated JSON records the finite results.',
       'Generated JSON records the finite results. For this successor run\n\\texttt{python -B test\\_certificates.py} inside \\texttt{round\\_04}; it imports\nonly the separate \\texttt{policy\\_checker.py}, not either optimizer. The JSON\nfixtures and results preserve the hand-designed policies and corruptions.')
(HERE/'draft').mkdir(exist_ok=True)
(HERE/'draft/main.tex').write_text(source,encoding='utf-8')
labels=re.findall(r'\\label\{([^}]+)\}',source)
assert len(labels)==len(set(labels))
assert set(re.findall(r'\\ref\{([^}]+)\}',source))<=set(labels)
bib=set(re.findall(r'\\bibitem\{([^}]+)\}',source))
assert {k for g in re.findall(r'\\cite\{([^}]+)\}',source) for k in g.split(',')}<=bib
text=source[source.index('\\begin{abstract}'):]
text=re.sub(r'\\(?:subsection|section)\{([^}]+)\}',r'\n\1\n',text)
text=re.sub(r'\\label\{[^}]+\}','',text)
text=re.sub(r'\\(?:cite|ref)\{([^}]+)\}',r'[\1]',text)
text=re.sub(r'\\(?:emph|texttt|url)\{([^}]+)\}',r'\1',text)
text=re.sub(r'\\(?:begin|end)\{[^}]+\}','',text)
(HERE/'READING_COPY.txt').write_text('Version0.2 reading transcription; equations retain TeX notation.\n'+text,encoding='utf-8')
print('PASS: successor source and reading copy written; references/citations resolved statically.')
