"""Prepare only this package's bibliography and readable text from its source.
Never writes manuscript.tex or any previous-round file. No compiler involved.
"""
from pathlib import Path
import json
import re
P=Path(__file__).resolve().parent
refs=[
 dict(key='watrous',author='John Watrous',title='The Theory of Quantum Information',year='2018',url='https://cs.uwaterloo.ca/~watrous/TQI/TQI.double.pdf',note='Author-hosted text; Theorem 3.51 and Section 4.1.3.'),
 dict(key='jencova',author='Anna Jencova',title='Comparison of quantum channels and statistical experiments',year='2016',url='https://arxiv.org/html/1601.06370v1',note='arXiv:1601.06370v1, Section IV.'),
 dict(key='reitzner',author='Daniel Reitzner and Jan Bouda',title='General measurements with limited resources and their application to quantum unambiguous state discrimination',year='2024',url='https://arxiv.org/pdf/2009.05276v2',note='arXiv:2009.05276v2; instruments and Sections 2.1--2.3.'),
 dict(key='hillmich',author='Stefan Hillmich and Charles Hadfield and Rudy Raymond and Antonio Mezzacapo and Robert Wille',title='Decision Diagrams for Quantum Measurements with Shallow Circuits',year='2021',url='https://iic.jku.at/files/eda/2021_qce_decision_diagrams_quantum_measurements_shallow_circuits.pdf',note='Author-hosted paper, Sections I--II.'),
 dict(key='gatermann',author='Karin Gatermann and Pablo A. Parrilo',title='Symmetry groups, semidefinite programs, and sums of squares',year='2002',url='https://arxiv.org/pdf/math/0211450',note='arXiv:math/0211450, Theorem 3.3. Journal DOI: 10.1016/j.jpaa.2003.12.011.'),
 dict(key='lunei',author='{PureOne repository}',title='LUNEI: Complete Complex Schur Recovery and Quantum Storage Rigidity',year='2026',url='https://huggingface.co/datasets/PureOne/LUNEI-Complex-Schur-Recovery/blob/1f8519268459703c6bfd349162cf3b252c51dd6d/paper/LUNEI_Antipodal_Rigidity.tex',note='Unreviewed repository source. Authorship and date self-reported; cited under repository name. Checked snapshot: commit 1f8519268459703c6bfd349162cf3b252c51dd6d. Direct overlap: nonnegative-Schur and flagged-error recovery theorems.')]
(P/'reference_metadata.json').write_text(json.dumps(refs,indent=2)+'\n')
bib=[]
for r in refs:
    fields=',\n'.join('  '+k+'={'+v+'}' for k,v in r.items() if k!='key')
    bib.append('@misc{'+r['key']+',\n'+fields+'\n}')
(P/'references.bib').write_text('\n\n'.join(bib)+'\n')
src=(P/'manuscript.tex').read_text()
labels=re.findall(r'\\label\{([^}]+)\}',src)
assert len(labels)==len(set(labels))
# Equations retain standard TeX mathematical notation; prose formatting is removed.
body=src.split('\\maketitle',1)[1].split('\\bibliographystyle',1)[0]
body=re.sub(r'\\(?:sub)?section\{([^}]+)\}',lambda m:'\n\n'+m[1]+'\n',body)
body=re.sub(r'\\label\{([^}]+)\}',lambda m:' ['+m[1]+'] ',body)
body=re.sub(r'\\eqref\{([^}]+)\}',lambda m:'('+m[1]+')',body)
body=re.sub(r'\\ref\{([^}]+)\}',lambda m:m[1],body)
body=re.sub(r'\\cite(?:\[([^\]]*)\])?\{([^}]+)\}',lambda m:'['+m[2]+(' '+m[1] if m[1] else '')+']',body)
body=re.sub(r'\\path\{([^}]+)\}',lambda m:m[1],body)
body=re.sub(r'\\begin\{(theorem|lemma|corollary)\}(?:\[([^\]]*)\])?',lambda m:'\n'+m[1].upper()+(': '+m[2] if m[2] else '')+'\n',body)
body=body.replace('\\begin{proof}','\nProof.\n').replace('\\end{proof}','\nEnd proof.\n')
body=re.sub(r'\\begin\{tabular\}\{[^}]+\}','',body)
body=re.sub(r'\\(?:begin|end)\{([^}]+)\}',lambda m:m[0] if m[1]=='pmatrix' else '',body)
body=body.replace('\\appendix','').replace('\\hline','').replace('\\\\','\n')
body=body.replace('$','').replace('~',' ').replace('--','—')
body=re.sub(r'\n{3,}','\n\n',body).strip()
header='Randomized Recorded Predicate Measurements: Recovery Limits and Exact Tree Mixtures\nResearch draft, 4 November 2026\nSource/text only; PDF/layout unverified. Equations retain standard TeX notation.\n\nAbstract\n'
bibliography='\n\nReferences\n\n'+'\n\n'.join('['+r['key']+'] '+r['author'].replace('{','').replace('}','')+'. '+r['title']+'. '+r['year']+'. '+r['url']+'\n'+r['note'] for r in refs)
(P/'manuscript.txt').write_text(header+body+bibliography+'\n',encoding='utf-8')
print('Prepared matching text, bibliography and metadata; source unchanged.')
