from pathlib import Path
import json,re,hashlib,shutil
base=Path(__file__).parent.parent
out=base/'round_04'; out.mkdir(exist_ok=True)
p3=(base/'round_03/THEOREM_PACKAGE.txt').read_text()
p1=(base/'round_01/THEOREM_PACKAGE.txt').read_text()
p2=(base/'round_02/THEOREM_NOTE.txt').read_text()
def cut(s,a,b): return s.split(a,1)[1].split(b,1)[0].strip()
sections=[]
def add(title,body): sections.append((title,body.strip()))
add('Abstract', '''We study implementation of a prescribed predicate measurement when access to an unknown quantum input is restricted to recorded coordinate measurements. The classical answer alone does not specify the postmeasurement state. For a fixed deterministic correct tree, we prove that its optimal full diamond-norm error after arbitrary terminal recovery equals 2(1-1/K), where K is the largest number of nonempty leaves carrying one output label. The result is independent of leaf dimensions and includes reference systems. We derive an exact depth-constrained compiler retaining Pareto vectors of output-wise leaf counts. Independent finite certificates exhibit a five-bit function for which permitting depth five instead of four improves the optimal error, and another for which scalar subtree optimization fails. We contrast these recorded implementations with coherent linear-syndrome compilation. The optimization is over deterministic recorded trees and terminal recovery, not unrestricted physical implementations. We make no historical-priority or CM-specific speedup claim.''')
add('Introduction and contribution boundaries', '''A Boolean truth table determines an observable diagonal in a declared basis, but a procedure computing its answer may measure distinctions absent from that observable. These distinctions erase coherence inside an output subspace. Our question is how to choose a recorded coordinate decision tree under a worst-case query budget while minimizing this extra disturbance.

The contribution developed here is an operational interpretation and exact optimization of output-labelled leaf profiles. Measurement refinement, reversible computation, and Pareto dynamic programming are established ingredients [S1-S5]. We provide self-contained proofs and executable finite certificates. Historical priority of the combined formulation remains unverified. The CM/LM interpretation is a specification interface: replacing it with an ordinary truth table leaves all results unchanged.

Results called theorems are analytic statements. The five-bit optima are exact finite computational certificates based on a proved recurrence and an independent unpruned census. Bounded searches do not prove asymptotic claims. This working draft is not a submission-ready novelty assessment. PDF compilation and layout are unverified; the known failing shared compiler was not retried.''')
add('Operational contract and selective outcomes',cut(p3,'1. Fixed physical contract and notation','2. Recovery theorem with unequal sectors')+'''

Selective versus discarded outcomes. A selective leaf operation is the unnormalized CP map rho -> R_h rho R_h. Its trace is the probability; divide by that trace only for a positive-probability conditioned state. Retaining only y produces a CQ channel with branch sum over h. Discarding every classical output gives sum_h R_h rho R_h. Neither operation is the coherent sum of amplitudes over h. All distances in this paper compare the full final classical-and-quantum channel, with the full trace-norm convention (range 0 to 2), rather than half-diamond distance. A channel returning only probabilities is a different target.''')
add('General projective histories and exact compression', '''We first state the broader finite projective-tree criterion that motivates the commuting coordinate specialization. Nodes may select different PVMs from earlier recorded outcomes. On a fixed input/output carrier, let K_h be the chronological product of selected node projectors. There are no interposed data gates, fresh ancillas, subsystem traces or resets in this projective-only assertion. The final reported label is g(h). A prescribed target PVM is {Q_y}; it need not be guessed from output effects.

For general effective Kraus lists, including those induced by recovery or discarded ancillas, branch equality with the specified Lueders operation holds iff K_(y,j)=c_(y,j)Q_y and sum_j |c_(y,j)|^2=1 for nonzero Q_y. Zero target branches require zero Kraus operators. Proof: the Choi matrix is sum_j |K_(y,j)>><<K_(y,j)|. Equality to |Q_y>><<Q_y| forces each vector into that one-dimensional span and fixes the sum of squared coefficients. Conversely these conditions imply channel equality, including references.

Projective-history theorem. In the projective-only contract, equality with the prescribed full Lueders instrument is equivalent to each nonzero output sector following one deterministic history. Equivalently, each y has exactly one nonzero leaf h_y with label y and K_(h_y)=Q_y; all other leaf operators vanish.

Proof. The Kraus criterion gives K_h=c_h Q_(g(h)). For any prefix s, summing its descendant products gives K_s=sum_(h extending s) K_h, because every node PVM sums to identity. This is an algebraic identity, not a physical coherent-erasure rule. On ran Q_y, every prefix is therefore a scalar times identity. At the root the scalar is one. At a reached prefix, each child projector acts on that sector as a scalar projector, necessarily zero or one. Completeness makes precisely one child act as one. Induction gives one deterministic history for that sector. Since leaves have fixed labels and Kraus operators proportional to their assigned target, the leaf operator is exactly Q_y. Conversely a deterministic path for each target sector annihilates that sector at the first diverging branch of every other path, giving the claimed leaf operators and hence the target instrument.

The path formulation requires the selected projector P at every reached node to satisfy P Q_y=Q_y. Global pairwise commutation of off-path node operators is unnecessary. These conclusions do not extend unchanged to interposed recovery or ancillary disposal. For example, append a separate |+> ancilla, measure its Z value and discard it: the system channel is identity although two recorded histories survive. Effective Kraus proportionality still applies; the fixed-carrier projective-history statement does not. Under the coordinate contract all leaf projectors commute and are precisely the subcube projectors of the preceding section.''')
add('Fixed-tree recovery-optimal disturbance',cut(p3,'2. Recovery theorem with unequal sectors','3. Exact optimization under a depth budget'))
add('Exact depth-constrained Pareto compilation',cut(p3,'3. Exact optimization under a depth budget','4. Why a scalar Bellman state fails'))
add('Failures of scalar and total-leaf objectives',cut(p3,'4. Why a scalar Bellman state fails','5. A genuine depth-versus-disturbance tradeoff'))
add('Certified five-bit depth-disturbance tradeoff',cut(p3,'5. A genuine depth-versus-disturbance tradeoff','6. Arbitrary-arity nonlinear and linear test families'))
add('Arbitrary-arity examples',cut(p3,'6. Arbitrary-arity nonlinear and linear test families','7. Relation to subcube partitions, CMs/LMs, and prior art'))
add('Coherent linear compilation: a different implementation class', '''Let A be a known full-row-rank binary m-by-n matrix with N nonzero columns, and let wt(A) count its one entries. The target is the complete Lueders syndrome instrument for f(x)=Ax. The coherent interface provides only classically named couplings O_i:|x>|b> -> |x>|b XOR x_i>, costing one query each. All other gates act on workspace, not on the unknown data. There is no coherent address register or free syndrome oracle. A larger coherent-address model is not covered by the following lower bound.

Theorem. Exact coherent named-coordinate query complexity is N. An implementation uses m initialized syndrome qubits, 2(wt(A)-N) workspace CNOTs, m measurements, and at most m outcome-conditioned cleanup X gates. These are construction upper bounds for gates and workspace; only query optimality is claimed.

Proof of construction. For each active column a_i choose a pivot p with (a_i)_p=1. Let W_i fan out syndrome bit p by CNOTs to the other one entries of a_i. It is involutory and W_i e_p=a_i. The sequence W_i, O_i targeted at p, W_i maps an arbitrary syndrome string y to y XOR a_i x_i. After every column, |x>|0> becomes |x>|Ax>. Measuring only the syndrome register gives Q_s rho Q_s on data, including references. Clear measured qubits by conditional X while retaining s classically. No within-fiber information remains in the ancilla. Each column uses one query and twice its nonpivot weight in work gates.

Proof of lower bound. Fix a positive-probability complete outcome history of a finite exact protocol on basis input x. If an active coordinate i was never queried on that history, replacing x by x XOR e_i leaves every invoked named query and every workspace evolution on that history unchanged. The same history has the same positive probability, but the two syndromes differ. Its one output label cannot be correct on both. Thus every successful history queries all active coordinates. This already lower-bounds exact output computation, so also the full instrument. General finite workspace instruments can be resolved into Kraus histories; no address superposition is provided.

Literal compute-measure-uncompute gives a second construction: copy the N active bits into N ancillas using N queries; compute Ax into m more qubits using wt(A) CNOTs; measure only the syndrome; undo the wt(A) gates, then uncopy the active bits with N more queries. Within the selected syndrome fiber the work returns to zero. This costs 2N queries and N+m work qubits, so is valid but query-suboptimal here. Reversible cleanup is standard [S5].

The recorded version, which actually measures every needed coordinate, has K=2^(N-m) and defect 2(1-2^(m-N)). The coordinate-skip argument forces every active bit to be queried by a correct recorded computation; the orthogonal-phase witness from the recovery theorem still applies even with additional records. This is not a function-query speedup: ordinary classical computation also uses N named reads. The distinction is preservation of the prescribed unknown quantum state. Ordinary XOR circuits achieve the same construction and bounds.''')
add('Randomized protocols and other scope boundaries', '''The compiler minimizes over a fixed deterministic tree followed by arbitrary terminal CPTP recovery. It does not minimize over mixtures of trees, general quantum query algorithms, interleaved encodings or actively changed measurement bases. Accordingly Delta_d is an optimum in the declared class, not an unrestricted physical optimum. In particular the coherent implementation in the preceding section can have zero defect where every allowed recorded tree has positive defect.

A small exact mixture example shows why substituting the largest constituent K into the deterministic formula is invalid. Let f(x0,x1)=x0. Tree T0 measures only x0, with K=1; tree T1 measures x0 and x1, with K=2. With an independent classical coin, choose T1 with probability p and T0 otherwise. Both are correct, and their common worst-case query budget is two. Discard the coin at final output. The resulting error channel relative to L_f is p times the difference between additional x1 dephasing and identity, so its full diamond error is p, not 1 for 0<p<1.

This value remains optimal even if recovery sees the coin and the full history. Fix x0=0 and use the two orthogonal x1 states |+> and |->. After the stage their trace-norm distinguishability is 2(1-p): the T0 block distinguishes them perfectly, while the T1 block is identical. Recovery cannot increase this distinguishability. If both recovered outputs were within full trace error epsilon of their orthogonal ideal outputs, the triangle inequality would give 2 <= 2epsilon+2(1-p), hence epsilon>=p. The foregoing identity-data recovery attains p, proving the minimax value.

This is a counterexample to a naive max-over-constituent-K extension, NOT a separation between optimal randomized and optimal deterministic implementations: the best deterministic tree for this f already has zero error. No strict randomized improvement over the deterministic optimum is established here. Convex mixing supplies an upper bound by the weighted constituent errors, but the fixed-tree lower witnesses may depend on the tree. Establishing the randomized optimum for nonlinear functions requires additional analysis and is left open.

Code promises, known single states, weak/noisy measurements and accessible coherent environments likewise change the problem. A state-specific restoration does not contradict the uniform unknown-input bound. Basis changes that act on the data must be implemented and priced, rather than treated as passive relabeling.''')
add('Related work and matched baselines',cut(p3,'7. Relation to subcube partitions, CMs/LMs, and prior art','8. Verification, review, and recommendation')+'''

The projective-history theorem uses elementary Kraus/Choi rank-one structure; we do not claim those tools as new. The fixed-tree error proof combines the established pinching representation [S2] with an orthogonal-phase indistinguishability argument; exact historical priority of its terminal-recovery formulation remains unresolved. The DP is an output-count specialization of Pareto merging [S4]. The five-bit examples are independently certified witnesses found in this investigation, without a claim that no equivalent example appears elsewhere. Source inspection limits are listed in source_map.txt; mathematical validity does not certify novelty.''')
add('Reproducibility and limitations', '''All finite certificates use ordinary classical Python and integer arithmetic. The main checker compares the profile recurrence with function-independent tree-shape enumeration for all Boolean functions through three variables and ternary-output functions through two: 371 functions and 1,346 depth/frontier comparisons. A separate implementation enumerates 16,818 correct small trees. The targeted census aggregates all nonrepeated-coordinate tree realizations by (depth,k0,k1), retaining dominated profiles and allowing gratuitous splits at constant nodes. For the depth-tradeoff function it counts 1,682,360,694 realizations in 98 distinct triples; for scalar failure it counts 3,192,201,216 in 87 triples. These are exact multiplicity counts, not billions of materialized trees or experimental runs.

The full diamond theorem, its reference stability, and arbitrary-arity bounds are analytic proofs. The finite checks do not constitute an SDP computation of channel norms. No efficiency claim for large succinct predicates is made. Verification source, result files, claim register and source map accompany this draft. No quantum experiment or hardware performance measurement was performed.

The work is provisionally suitable as a measurement-compilation companion's technical core. Standalone publication would need a sharper priority assessment and a motivated application or additional result. The next phase is revisions responding to the fresh hostile report, not publication. PDF compilation and layout have not been verified.''')
data=json.loads((base/'round_03/verification_results.json').read_text())
ex=data['n5_counterexamples']['depth_tradeoff']
table='x (decimal) | x4 x3 x2 x1 x0 | f(x)\n'+'\n'.join(f'{x:2d} | {x:05b} | {y}' for x,y in enumerate(ex['truth_lsb_first']))
add('Appendix A: complete five-bit truth table',table)
def leaves(t,path=()):
    if 'out' in t: return [(path,t['out'])]
    return leaves(t['zero'],path+((t['query'],0),))+leaves(t['one'],path+((t['query'],1),))
trees=[]
for d in ['4','5']:
    t=ex['budgets'][d]['trees'][0]
    ls=leaves(t)
    rows=['Budget '+d+'; ordered query paths -> output:']
    for path,y in ls: rows.append('  '+', '.join(f'x{i}={b}' for i,b in path)+f' -> {y}')
    rows.append('Paths retain query ORDER and define the entire tree, including all leaves.')
    trees.append('\n'.join(rows))
add('Appendix B: concrete attaining trees','\n\n'.join(trees))
bib='''@misc{lueders, author={Lueders, Gerhart and Kirkpatrick, K. A.}, title={Translation of G. Lueders' Ueber die Zustandsaenderung durch den Messprozess}, year={2006}, eprint={quant-ph/0403007}, archivePrefix={arXiv}, url={https://arxiv.org/html/quant-ph/0403007v2}}
@misc{yao, author={Yao, Yao and Dong, G. H. and Xiao, Xing and Li, Mo and Sun, C. P.}, title={Interpreting quantum coherence through quantum measurement process}, year={2017}, eprint={1707.05131}, archivePrefix={arXiv}, url={https://arxiv.org/html/1707.05131v2}}
@inproceedings{kothari, author={Kothari, Robin and Racicot-Desloges, David and Santha, Miklos}, title={Separating Decision Tree Complexity from Subcube Partition Complexity}, booktitle={APPROX/RANDOM}, series={LIPIcs}, volume={40}, pages={915--930}, year={2015}, doi={10.4230/LIPIcs.APPROX-RANDOM.2015.915}}
@misc{linden, author={van der Linden, Jacobus G. M. and de Weerdt, Mathijs M. and Demirovic, Emir}, title={Necessary and Sufficient Conditions for Optimal Decision Trees using Dynamic Programming}, year={2024}, eprint={2305.19706}, archivePrefix={arXiv}, url={https://arxiv.org/html/2305.19706v3}}
@article{bennett, author={Bennett, Charles H.}, title={Logical Reversibility of Computation}, journal={IBM Journal of Research and Development}, volume={17}, pages={525--532}, year={1973}, url={https://www.cs.princeton.edu/courses/archive/fall06/cos576/papers/bennett73.html}}
'''
(out/'references.bib').write_text(bib)
title='Disturbance-Aware Compilation of Predicate Measurements'
txt=title+'\nScholarly working draft v1 -- 4 November 2026\nPDF/layout unverified. Not submitted.\n\n'
txt+='\n\n'.join(f'{i}. {t}\n\n{b}' for i,(t,b) in enumerate(sections,1))
txt+='\n\nBibliography keys: [S1] Lueders/Kirkpatrick; [S2] Yao et al.; [S3] Kothari et al.; [S4] van der Linden et al.; [S5] Bennett. Full entries: references.bib.\n'
(out/'draft.txt').write_text(txt)
def esc(s):
    return ''.join({'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','<':r'\textless{}','>':r'\textgreater{}'}.get(c,c) for c in s)
keys=['lueders','yao','kothari','linden','bennett']
def latextext(s):
    s=esc(s)
    for i,k in enumerate(keys,1): s=s.replace(f'[S{i}]',r'\cite{'+k+'}')
    s=s.replace('[S1-S5]',r'\cite{lueders,yao,kothari,linden,bennett}')
    return s
tex=r'''\documentclass[11pt]{article}
\usepackage[T1]{fontenc}
\usepackage[margin=1in]{geometry}
\usepackage{amsmath,amssymb,longtable,hyperref}
\title{Disturbance-Aware Compilation of Predicate Measurements}
\author{Working draft: authorship to be finalized}
\date{4 November 2026}
\begin{document}
\maketitle
\noindent\textbf{Working draft v1. PDF compilation and layout unverified. Not submitted.}
'''
for title,body in sections:
    if title=='Abstract': tex+='\n\\begin{abstract}\n'+latextext(body)+'\n\\end{abstract}\n'; continue
    tex+='\n\\section{'+esc(title)+'}\n'
    # Short line-preserving blocks for equations, paths and the truth table;
    # prose paragraphs retain ordinary article typography.
    for para in body.split('\n\n'):
        if title.startswith('Appendix') or any(line.startswith('  ') for line in para.splitlines()):
            tex+='\\begin{quote}\\small\\ttfamily\n'+'\\\\\n'.join(latextext(line) for line in para.splitlines())+'\n\\end{quote}\n'
        else: tex+=latextext(' '.join(para.splitlines()))+'\n\n'
tex+=r'\nocite{lueders,yao,kothari,linden,bennett}\bibliographystyle{plain}\bibliography{references}\end{document}'+'\n'
(out/'draft.tex').write_text(tex)
# Standalone copied verifiers/results, without touching prior artifacts.
ver=out/'verification'; ver.mkdir(exist_ok=True)
for name in ['verify_profiles.py','verification_results.json']:
    shutil.copyfile(base/'round_03'/name,ver/name)
(ver/'review').mkdir(exist_ok=True)
for name in ['independent_checks.py','independent_checks.json','targeted_checks.py','targeted_checks.json']:
    shutil.copyfile(base/'round_03/review'/name,ver/'review'/name)
shutil.copyfile(base/'round_03/SOURCES.txt',out/'source_map.txt')
print('Draft written:',len(txt.split()),'words;',len(sections),'sections')

