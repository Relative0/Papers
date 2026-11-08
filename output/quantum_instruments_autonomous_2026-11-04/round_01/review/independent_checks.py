"""Exact bounded hostile checks; not a proof of the quantified theorems."""
from itertools import product
from pathlib import Path
import json
import sympy as s

I=s.eye(2)
Z=s.diag(1,0)
X=s.Matrix([[1,1],[1,1]])/2
W=s.Matrix([[9,12],[12,16]])/25
contexts=[Z,X,W]
targets=[s.zeros(2),I,Z,X,W]
def choi(k):
    v=s.Matrix(list(k))
    return v*v.H
def sum_matrices(items,n):
    return sum(items,s.zeros(n))

tested=equal=0
for A,B,C in product(contexts,repeat=3):
    leaves=[B*A,(I-B)*A,C*(I-A),(I-C)*(I-A)]
    assert sum_matrices(leaves,2)==I
    assert sum_matrices([k.H*k for k in leaves],2)==I
    for labels in product(range(2),repeat=4):
        actual=[sum_matrices([choi(k) for k,y in zip(leaves,labels) if y==a],4) for a in range(2)]
        for Q in targets:
            wanted=[Q,I-Q]
            cp_equal=all(actual[a]==choi(wanted[a]) for a in range(2))
            deterministic=True
            for a in range(2):
                nonzero=[k for k,y in zip(leaves,labels) if y==a and k!=s.zeros(2)]
                deterministic &= (nonzero==[wanted[a]]) if wanted[a]!=s.zeros(2) else not nonzero
            assert cp_equal==deterministic
            tested+=1
            equal+=int(cp_equal)

# The parent's branch-local construction: unused actions do not commute.
E=[s.diag(*[int(i==j) for i in range(4)]) for j in range(4)]
A=E[0]+E[1]
B=E[0]+E[2]
v=s.Matrix([1,1,0,0])
C=E[2]+v*v.T/2
assert B*C!=C*B
assert [B*A,(s.eye(4)-B)*A,C*(s.eye(4)-A),(s.eye(4)-C)*(s.eye(4)-A)]==E

# Recorded state equality cannot be tested with a single maximally mixed input.
dephase=lambda rho:Z*rho*Z+(I-Z)*rho*(I-Z)
assert dephase(I/2)==I/2
assert dephase(X)!=X

# Discarded-channel commutation does not imply projective commutation.
dx=lambda rho:X*rho*X+(I-X)*rho*(I-X)
for i,j in product(range(2),repeat=2):
    e=s.zeros(2);e[i,j]=1
    assert dx(dephase(e))==dephase(dx(e))
assert X*Z!=Z*X

# Exact witnesses attaining half-diamond distance 1-1/k.
for k in range(1,9):
    rho=s.ones(k)/k
    difference=rho-s.eye(k)/k
    norm=sum(abs(value)*mult for value,mult in difference.eigenvals().items())
    assert norm==2*(1-s.Rational(1,k))

out={'projective_tree_target_comparisons':tested,'exact_equalities':equal,
     'branch_local_noncommutation_counterexample':'passed',
     'single_state_insufficient_counterexample':'passed',
     'discarded_channels_commute_but_projectors_do_not':'passed',
     'exact_disturbance_witnesses_k_1_through_8':'passed',
     'arithmetic':'SymPy exact rational','sympy_version':s.__version__}
Path(__file__).with_name('independent_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
