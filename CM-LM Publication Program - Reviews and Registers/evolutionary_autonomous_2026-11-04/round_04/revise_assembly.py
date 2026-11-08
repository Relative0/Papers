"""Narrow editorial successor; preserve the exact reviewed snapshot."""
from pathlib import Path
import json
import re

HERE=Path(__file__).resolve().parent
tex=(HERE/'review_snapshot_v1.tex').read_text(encoding='utf-8')
tex=tex.replace('=B(s_0).',r'=\mathcal B(s_0).')
tex=tex.replace('arXiv:1705.02853; relevant inspection retained from round 2.',
                'arXiv:1705.02853, 2017.')
tex=tex.replace('version 1, source review draft','version 2, assembly corrections')
tex=tex.replace('There is a unique continuous strictly decreasing function\n'+
                r'$\phi:(0,\beta)\to(0,\beta)$ such that',
                'There is a unique function '+r'$\phi:(0,\beta)\to(0,\beta)$'+'\n'+
                'whose graph separates the zero and positive basins as specified below.\n'+
                'It is continuous and strictly decreasing, and satisfies')
(HERE/'manuscript_v2.tex').write_text(tex,encoding='utf-8')
bib=tex.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0]
(HERE/'bibliography.tex').write_text(r'\begin{thebibliography}'+bib+r'\end{thebibliography}'+'\n',encoding='utf-8')
sources=json.loads((HERE/'source_register.json').read_text(encoding='utf-8'))
entries=[]
for key,src in sources.items():
    authors=src['authors'].replace(', ', ' and ')
    entries.append('@misc{'+key+',\n  author = {'+authors+'},\n  title = {'+src['title']+'},\n  note = {'+str(src.get('version',src.get('year',''))).replace('; relevant inspection retained from round 2','')+'},\n  url = {'+src['url']+'}\n}\n')
(HERE/'references.bib').write_text('\n'.join(entries),encoding='utf-8')

def readable(tex):
    t=tex.split(r'\begin{document}',1)[1].replace(r'\maketitle','')
    t='DELAY-SENSITIVE READOUT ROBUSTNESS IN A SWITCHED GRADED NETWORK\nVersion 2, 4 November 2026\nReadable text companion; mathematical formulas retain conventional TeX notation.\nAll proof paragraphs and equations are preserved. Bracketed identifiers match LaTeX labels.\n\n'+t
    t=re.sub(r'\\(?:section|subsection)\{([^}]+)\}',lambda m:'\n\n'+m[1].upper()+'\n',t)
    t=re.sub(r'\\begin\{(theorem|lemma|proposition|corollary)\}(?:\[([^]]+)\])?',lambda m:'\n'+m[1].upper()+(': '+m[2] if m[2] else '')+'\n',t)
    t=t.replace(r'\begin{proof}','\nPROOF\n').replace(r'\end{proof}','\nEND PROOF\n')
    t=t.replace(r'\begin{abstract}','ABSTRACT\n').replace(r'\end{abstract}','')
    t=t.replace(r'\begin{center}','').replace(r'\end{center}','')
    t=re.sub(r'\\end\{(?:theorem|lemma|proposition|corollary|document)\}','',t)
    t=re.sub(r'\\(?:texttt|emph|textbf)\{([^{}]+)\}',r'\1',t)
    t=re.sub(r'\\(?:label|ref|eqref|cite)\{([^{}]+)\}',r'[\1]',t)
    t=re.sub(r'\\bibitem\{([^{}]+)\}',r'\n[\1]',t)
    t=re.sub(r'\\url\{([^{}]+)\}',r'\1',t)
    t=t.replace(r'\_', '_').replace('~',' ')
    return t

(HERE/'manuscript_v2.txt').write_text(readable(tex),encoding='utf-8')
print('Successor written; frozen v1 untouched. Editorial corrections and uniqueness clarification only.')
