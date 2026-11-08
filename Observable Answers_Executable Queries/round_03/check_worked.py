"""Only the new round3 matrix example and document consistency checks."""
from itertools import product
from pathlib import Path
import json,re
HERE=Path(__file__).resolve().parent
def mm(a,b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2))%2 for j in range(2)) for i in range(2))
def frame(g):return ((g,1-g),(1-g,g))
def pair(u,M,v):
    a,b=(u,1-u),(v,1-v)
    return sum(a[i]*M[i][j]*b[j] for i,j in product(range(2),repeat=2))%2
def main():
    count=0
    for p,q,g,u,v in product((0,1),repeat=5):
        M=mm(mm(frame(p),((1,0),(0,0))),frame(q))
        assert M==((p*q,p*(1-q)),((1-p)*q,(1-p)*(1-q)))
        assert pair(u,M,v)==int(u==p and v==q)
        assert pair(p,M,q)==1 and pair(1,M,1)==p*q
        cancelled=mm(mm(frame(g),((1,0),(0,1))),frame(g))
        assert cancelled==((1,0),(0,1))
        assert (p,pair(1,cancelled,1))==(p,1)
        count+=1
    tex=(HERE/'draft/main.tex').read_text(encoding='utf-8')
    labels=re.findall(r'\\label\{([^}]+)\}',tex)
    refs=re.findall(r'\\ref\{([^}]+)\}',tex)
    bib=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
    cites={k for group in re.findall(r'\\cite\{([^}]+)\}',tex) for k in group.split(',')}
    assert len(labels)==len(set(labels)) and set(refs)<=set(labels) and cites<=bib
    # Readable text transcription; mathematical expressions retain TeX notation.
    text=tex[tex.index('\\begin{abstract}'):]
    text=re.sub(r'\\(subsection|section|title)\{([^}]+)\}',r'\n\2\n',text)
    text=re.sub(r'\\(label)\{[^}]+\}','',text)
    text=re.sub(r'\\ref\{([^}]+)\}',r'[\1]',text)
    text=re.sub(r'\\cite\{([^}]+)\}',r'[\1]',text)
    text=re.sub(r'\\bibitem\{([^}]+)\}',r'\n[\1] ',text)
    text=re.sub(r'\\(emph|texttt|url)\{([^}]+)\}',r'\2',text)
    text=re.sub(r'\\(begin|end)\{[^}]+\}(?:\{10\})?','',text)
    text=text.replace('\\appendix','\nAPPENDIX\n')
    (HERE/'READING_COPY.txt').write_text('Observable Contracts and Executable Acquisition for CM/LM Programs\nText transcription; equations retain TeX notation, references use claim labels.\n\n'+text,encoding='utf-8')
    out={'status':'PASS','new_matrix_valuation_cases':count,'unique_labels':len(labels),'bibliography_entries':len(bib),
         'undefined_references':[],'undefined_citations':[],
         'compile_status':'Built-in preview failed before source compilation; no PDF or visual verification.',
         'scope':'New worked example only; old research checks reused by receipt, not rerun.'}
    (HERE/'checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
