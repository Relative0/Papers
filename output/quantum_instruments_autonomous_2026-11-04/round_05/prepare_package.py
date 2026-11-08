from pathlib import Path
import json,re,hashlib,shutil
p=Path(__file__).parent;base=p.parent
previous={str(q.relative_to(base)):hashlib.sha256(q.read_bytes()).hexdigest() for r in range(1,5) for q in (base/f'round_{r:02d}').rglob('*') if q.is_file()}
if not (p/'PRIOR_HASHES.json').exists(): (p/'PRIOR_HASHES.json').write_text(json.dumps(previous,indent=2)+'\n')
bib=(base/'round_04/references.bib').read_text()
bib+='''
@misc{jencova, author={Jencova, Anna}, title={Comparison of quantum channels and statistical experiments}, year={2016}, eprint={1601.06370}, archivePrefix={arXiv}, url={https://arxiv.org/html/1601.06370v1}}
@article{beny, author={Beny, Cedric and Oreshkov, Ognyan}, title={General Conditions for Approximate Quantum Error Correction and Near-Optimal Recovery Channels}, journal={Physical Review Letters}, volume={104}, pages={120501}, year={2010}, doi={10.1103/PhysRevLett.104.120501}, url={https://arxiv.org/html/0907.5391v4}}
@misc{ksw, author={Kretschmann, Dennis and Schlingemann, Dirk and Werner, Reinhard F.}, title={The Information-Disturbance Tradeoff and the Continuity of Stinespring's Representation}, year={2006}, eprint={quant-ph/0605009}, archivePrefix={arXiv}, url={https://arxiv.org/html/quant-ph/0605009v1}}
'''
(p/'references.bib').write_text(bib)
data=json.loads((base/'round_03/verification_results.json').read_text())['n5_counterexamples']['depth_tradeoff']
rows=['\\begin{longtable}{rrc}\\toprule\n$x$ & $x_4x_3x_2x_1x_0$ & $f_*(x)$\\\\\\midrule\\endhead']
for x,y in enumerate(data['truth_lsb_first']):rows.append(f'{x} & {x:05b} & {y} \\\\')
rows.append('\\bottomrule\\end{longtable}')
txttable=['x (decimal) | x4 x3 x2 x1 x0 | f(x)']+[f'{x:2d} | {x:05b} | {y}' for x,y in enumerate(data['truth_lsb_first'])]
def leaves(t,path=()):
    if 'out' in t:return [(path,t['out'])]
    return leaves(t['zero'],path+((t['query'],0),))+leaves(t['one'],path+((t['query'],1),))
for d in ['4','5']:
    rows.append('\\subsection*{Budget '+d+' attaining tree}')
    rows.append('\\begin{longtable}{lc}\\toprule Ordered query path & Output\\\\\\midrule\\endhead')
    txttable+=['',f'Budget {d}; ordered query paths -> output:']
    for path,y in leaves(data['budgets'][d]['trees'][0]):
        rows.append('$'+r', '.join('x_{'+str(i)+'}='+str(b) for i,b in path)+f'$ & {y} \\\\')
        txttable.append(', '.join(f'x{i}={b}' for i,b in path)+f' -> {y}')
    rows.append('\\bottomrule\\end{longtable}')
    txttable.append('Paths retain query ORDER and define the entire tree, including all leaves.')
(p/'witness_tables.tex').write_text('\n'.join(rows)+'\n')
# Matching text is derived from the final TeX, never from the obsolete builder.
s=(p/'manuscript.tex').read_text(); s=s.split(r'\begin{abstract}',1)[1]
s='Abstract\n'+s.replace(r'\end{abstract}','\n')
labels={};sec=eq=thm=0;appendix=False
for m in re.finditer(r'\\appendix|\\section\{([^}]+)\}(?:\\label\{([^}]+)\})?|\\begin\{(equation|align|theorem)\}(?:\[([^]]+)\])?(?:\\label\{([^}]+)\})?|\\label\{([^}]+)\}',s):
    if m.group()==r'\appendix':appendix=True;sec=0
    elif m.group(1):sec+=1;labels[m.group(2)]=chr(64+sec) if appendix else str(sec)
    elif m.group(3)=='theorem':thm+=1;labels[m.group(5)]=str(thm)
    elif m.group(3) in ('equation','align'):eq+=1;labels[m.group(5)]=str(eq)
    elif m.group(6):
        if m.group(6)=='eq:objective':eq+=1
        labels[m.group(6)]=str(eq)
(p/'label_map.json').write_text(json.dumps({k:v for k,v in labels.items() if k},indent=2)+'\n')
s=re.sub(r'\\(?:eqref|ref)\{([^}]+)\}',lambda m:'('+labels.get(m[1],m[1])+')' if m.group().startswith('\\eqref') else labels.get(m[1],m[1]),s)
s=re.sub(r'\\cite\{([^}]+)\}',r'[\1]',s)
s=re.sub(r'\\section\{([^}]+)\}\\label\{([^}]+)\}',lambda m:'\n\n'+labels[m[2]]+'. '+m[1]+'\n',s)
tc=0
def theorem(m):
    global tc
    tc+=1;return '\nTheorem '+str(tc)+' ('+m[1]+').\n'
s=re.sub(r'\\begin\{theorem\}\[([^]]+)\]',theorem,s)
s=s.replace(r'\input{witness_tables}','\n'+'\n'.join(txttable))
s=re.sub(r'\\label\{([^}]+)\}',lambda m:' ['+labels[m[1]]+'] ' if m[1].startswith('eq:') else '',s)
s=s.replace(r'\left','').replace(r'\right','').replace(r'\inf','inf').replace('&=','=')
for command in [r'\toprule',r'\midrule',r'\bottomrule']:s=s.replace(command,'')
s=s.replace(r'h\succeq s','h extends s')
s=s.replace(r'\begin{proof}','\nProof. ').replace(r'\end{proof}','\nEnd proof.\n')
s=re.sub(r'\\(?:begin|end)\{(?:equation|align|theorem|center|tabular|cases)\}(?:\{cccc\})?','\n',s)
for a,b in [(r'\Lf','L_f'),(r'\ET','E_T'),(r'\varepsilon','ε'),(r'\epsilon','ε'),(r'\Delta','Δ'),(r'\rho','ρ'),(r'\sigma','σ'),(r'\tau','τ'),(r'\psi','ψ'),(r'\omega','ω'),(r'\alpha','α'),(r'\ell','ℓ'),(r'\otimes','⊗'),(r'\circ','∘'),(r'\diamond','⋄'),(r'\ge','≥'),(r'\le','≤'),(r'\ne','≠'),(r'\to','→'),(r'\mapsto','↦'),(r'\oplus','⊕'),(r'\in','∈'),(r'\sum','Σ'),(r'\max','max'),(r'\min','min'),(r'\inf','inf'),(r'\sup','sup'),(r'\forall','∀'),(r'\varnothing','∅'),(r'\qquad','  '),(r'\quad',' '),(r'\mid',' | '),(r'\left',''),(r'\right',''),(r'\displaystyle',''),(r'\operatorname',''),(r'\mathrm',''),(r'\mathcal',''),(r'\mathbb',''),(r'\ND','ND'),(r'\id','id'),(r'\toprule',''),(r'\midrule',''),(r'\bottomrule','')]:s=s.replace(a,b)
s=re.sub(r'\\ket\{([^}]+)\}',r'|\1⟩',s);s=re.sub(r'\\bra\{([^}]+)\}',r'⟨\1|',s)
s=re.sub(r'\\frac\{([^{}]+)\}\{([^{}]+)\}',r'(\1)/(\2)',s)
s=re.sub(r'\\frac1\{([^{}]+)\}',r'1/(\1)',s).replace(r'\frac1K','1/K')
s=s.replace(r'\sqrt','sqrt').replace(r'\succeq','extends').replace(r'\subseteq','⊆').replace(r'\ldots','…').replace(r'\dagger','†').replace(r'\pi','π').replace(r'\|','‖').replace(r'\{','{').replace(r'\}','}').replace(r'\rangle','⟩').replace(r'\langle','⟨')
s=re.sub(r'\\(?:text|textbf)\{([^}]+)\}',r'\1',s)
s=s.replace(r'\\','\n').replace('$','').replace('~',' ').replace('&',' | ').replace(r'\,',' ').replace(r'\!','').replace(r'\;',' ')
s=s.replace(r'\Phi','Φ').replace(r'\Psi','Ψ').replace(r'\dim','dim').replace(r'\equiv','≡').replace(r'\bigcup','⋃').replace(r'\times','×').replace(r'\longmapsto','↦').replace('\\ ',' ')
s=s.split(r'\bibliographystyle',1)[0].replace(r'\appendix','')
s=re.sub(r'\n{3,}','\n\n',s)
head='Disturbance-Aware Compilation of Predicate Measurements\nFinal technical companion, 4 November 2026\nPDF/layout unverified. Not submitted.\nText follows the final LaTeX; mathematical subscripts/braces are retained where useful.\n\n'
(p/'manuscript.txt').write_text(head+s+'\n\nBibliography: references.bib (keys in square brackets).\n',encoding='utf-8')
v=p/'verification';v.mkdir(exist_ok=True)
for name in ['independent_checks.py','independent_checks.json','targeted_checks.py','targeted_checks.json']:
    shutil.copyfile(base/'round_03/review'/name,v/name)
shutil.copyfile(base/'round_04/review/checks/referee_check.py',v/'retained_referee_check.py')
print('Prepared final text, tables, bibliography, labels and retained checkers.')
