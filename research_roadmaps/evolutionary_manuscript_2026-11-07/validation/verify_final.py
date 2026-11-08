"""Validate the manuscript package without compiling or modifying reviewed files.
Writes one new receipt named by --output; refuses overwrites.
"""
from pathlib import Path
import argparse, hashlib, json, re, sys
import sympy as sp
ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--manuscript', required=True)
parser.add_argument('--output', required=True)
parser.add_argument('--skip-preservation', action='store_true', help='Run standalone mathematical/source checks without original-workspace paths')
args = parser.parse_args()
source = (ROOT / args.manuscript).resolve()
outfile = (ROOT / args.output).resolve()
assert ROOT in source.parents and ROOT in outfile.parents
assert not outfile.exists(), 'Refuse to overwrite a validation receipt'
tex = source.read_text(encoding='utf-8-sig')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# Check the prior complete theorem package and the previously preserved originals.
records = {}
if not args.skip_preservation:
    before = json.loads((ROOT/'validation/preserved_before.json').read_text(encoding='utf-8-sig'))
    old = ROOT.parent/'evolutionary_path1_proof_2026-11-05'
    historical = json.loads((old/'revision_02/preservation_verified.json').read_text())['records']
    for row in before + historical:
        p = Path(row['path'])
        observed = sha(p)
        assert observed == row['sha256'].lower(), f'Preservation failure: {p}'
        records[str(p)] = observed
# Independent expansion in r. Read preserved coefficient values, but verify identities.
data = json.loads((ROOT/'validation/coefficients.json').read_text())['coefficients']
d = sp.Symbol('d')
a,b,c,e,u,v,j,k = sp.symbols('a b c e u v j k')
loc = {str(x):x for x in (a,b,c,e,u,v,j,k)}
co = {name:sp.sympify(value,locals=loc) for name,value in data.items()}
# Parse the actual printed formulas with implicit multiplication and powers.
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
block = tex.split(r'k_2&=',1)[1].split(r'\end{align*}',1)[0]
block = 'k_2&='+block
printed = {}
for name, expr in re.findall(r'(k_[23]|v_[3-6])&=(.*?)(?=(?:k_[23]|v_[3-6])&=|\Z)',block,re.S):
    expr = re.sub(r'\\hspace\{[^}]*\}', '', expr)
    expr = expr.replace('\\\\','').replace('&','').replace(',','')
    expr = re.sub(r'\s+','',expr)
    expr = expr.rstrip('.')
    expr = re.sub(r'([a-zA-Z])', r' \1 ', expr)  # e is a variable, not exponent notation
    parsed = parse_expr(expr, local_dict=loc, transformations=standard_transformations+(implicit_multiplication_application,convert_xor))
    key = name.replace('_','')
    assert sp.simplify(parsed-co[key]) == 0, f'Printed coefficient mismatch: {key}'
    printed[key] = str(parsed)
assert set(printed) == set(co)

H = 1+co['k2']*d**2+co['k3']*d**3
P = sum(co['v'+str(i)]*d**i for i in range(3,7))
f = a*d**2+c*d**3+u*d**4+v*d**5
g = b+e*d+j*d**2+k*d**3
lin = sp.Poly(sp.expand(-f*H-g*sp.diff(P,d)),d)
quad = sp.Poly(sp.expand(-(1-f)*g*sp.diff(H,d)+g*g*sp.diff(P,d,2)/2),d)
checks = [sp.simplify(lin.nth(i)) == 0 for i in range(6)]
checks += [sp.simplify(quad.nth(i)) == 0 for i in range(3)]
assert all(checks)
# Explicit symbolic check of the scaled ODE coefficients and margin constant.
x = sp.Symbol('x',positive=True)
D = sp.sqrt(sp.Rational(3,2)/a)
U = a*D**3/(3*b)*x**(-sp.Rational(3,2))
Z = D*x**(-sp.Rational(1,2))
assert sp.simplify(sp.diff(U,x)+a*U*Z**2) == 0
assert sp.simplify(sp.diff(Z,x)+b*U) == 0
assert sp.simplify((a*a*D**5/(3*b))/2-a*a*D**5/(6*b)) == 0
# Exhaustive combinatorial audit of the finite interchange algorithm.
from itertools import product
def legal(word,K): return 'B'*K not in ''.join(word)
words_checked = swaps = replacements = 0
for K in range(2,6):
    for n in range(1,13):
        target = list(('B'*(K-1)+'A')*((n+K-1)//K))[:n]
        for symbols in product('AB',repeat=n):
            if not legal(symbols,K): continue
            word = list(symbols)
            for pos in range(n):
                if word[pos] == target[pos]: continue
                assert target[pos] == 'B' and word[pos] == 'A'
                later = next((t for t in range(pos+1,n) if word[t]=='B'),None)
                if later is None:
                    word[pos]='B'; replacements += 1
                    assert legal(word,K)
                else:
                    for t in range(later-1,pos-1,-1):
                        assert word[t:t+2] == ['A','B']
                        word[t:t+2] = ['B','A']; swaps += 1
                        assert legal(word,K)
                assert word[:pos+1] == target[:pos+1]
            assert word == target
            words_checked += 1
# Syntax checks are deliberately not a claim that TeX was compiled.
labels = re.findall(r'\\label\{([^}]+)\}',tex)
refs = re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex)
bib = re.findall(r'\\bibitem\{([^}]+)\}',tex)
cites = [s.strip() for group in re.findall(r'\\cite\{([^}]+)\}',tex) for s in group.split(',')]
assert len(labels) == len(set(labels))
assert set(refs) <= set(labels), set(refs)-set(labels)
assert set(cites) <= set(bib), set(cites)-set(bib)
stack=[]
for token,env in re.findall(r'\\(begin|end)\{([^}]+)\}',tex):
    if token=='begin': stack.append(env)
    else:
        assert stack and stack.pop()==env, f'Unbalanced environment {env}'
assert not stack
# Consume TeX escapes in pairs, so a line break before a closing brace
# does not accidentally hide the closing delimiter.
balance=0
index=0
while index < len(tex):
    ch=tex[index]
    if ch == chr(92):
        index += 2
        continue
    if ch=='{': balance+=1
    elif ch=='}': balance-=1
    assert balance>=0
    index += 1
assert balance==0
assert '\\begin{document}' in tex and '\\end{document}' in tex
receipt = {
    'status':'PASS', 'manuscript':str(source), 'manuscript_sha256':sha(source),
    'preservation_skipped':args.skip_preservation, 'preserved_paths_checked':len(records),
    'printed_coefficients_matched':len(printed), 'python_version':sys.version.split()[0], 'sympy_version':sp.__version__, 'preserved_hashes':records,
    'exact_drift_cancellations':len(checks), 'exact_ode_checks':2,
    'margin_normalization_check':True,
    'legal_words_checked':words_checked,'legal_swaps_checked':swaps,
    'legal_replacements_checked':replacements,
    'finite_word_scope':'All legal words of lengths 1 through 12 for K=2 through 5; supplements analytic proof, not substitutes for it.',
    'labels':len(labels),'references':len(refs),'citations':len(cites),
    'tex_structural_checks':'PASS: references, citations, environments, brace balance',
    'compiled':False,'rendered_pdf':False,
    'limitations':'No formal verification or numerical proof of exact critical initialization. No historical scripts executed. No TeX compiler invoked.'
}
outfile.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({key:value for key,value in receipt.items() if key!='preserved_hashes'},indent=2))
