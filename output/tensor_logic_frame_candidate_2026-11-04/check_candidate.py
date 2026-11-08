"""Exact rational checks for frame, product and observation-closure boundaries."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

def mv(a,x): return tuple(sum(u*v for u,v in zip(row,x)) for row in a)
def mm(a,b): return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(len(b))) for j in range(len(b[0]))) for i in range(len(a)))
def had(a,b): return tuple(x*y for x,y in zip(a,b))

def main():
    t=tuple(tuple(F(x,3) for x in row) for row in ((2,-1,2),(-1,2,2),(2,2,-1)))
    ident=((1,0,0),(0,1,0),(0,0,1))
    assert mm(t,t)==ident and mv(t,(1,1,1))==(1,1,1)
    e0,e1=(1,0,0),(0,1,0)
    wrong=had(mv(t,e0),mv(t,e1))
    assert wrong==(F(-2,9),F(-2,9),F(4,9))
    assert mv(t,had(e0,e1))==(0,0,0)
    count=0
    for x,y in product(list(product((0,1),repeat=3)),repeat=2):
        u,v=mv(t,x),mv(t,y)
        transported=mv(t,had(mv(t,u),mv(t,v)))
        assert transported==mv(t,had(x,y));count+=1

    # All unital multiplicative integer matrices from R^2 to R^2 are permutations
    # if invertible; test a finite surrounding set without assuming positivity.
    accepted=[]
    for vals in product((-1,0,1,2),repeat=4):
        a=(vals[:2],vals[2:])
        if mv(a,(1,1))!=(1,1):continue
        if not all(mv(a,had(x,y))==had(mv(a,x),mv(a,y)) for x,y in product(((1,0),(0,1)),repeat=2)):continue
        accepted.append(vals)
    assert len(accepted)==4
    invertible=[a for a in accepted if a[0]*a[3]-a[1]*a[2]!=0]
    assert len(invertible)==2

    # Restricted observable algebra: vectors constant on {0,1} and on {2}.
    basis=((1,0),(1,0),(0,1))
    enc=((F(1,2),F(1,2),0),(0,0,1))
    assert mm(enc,basis)==((1,0),(0,1))
    for z in product((0,1),repeat=2):
        x=mv(basis,z); assert mv(basis,mv(enc,x))==x
    relation=((0,0,1),(0,0,0),(0,0,0))
    p=(0,0,1)
    new=tuple(int(v>0) for v in mv(relation,p))
    assert new==(1,0,0)
    reconstructed=mv(basis,mv(enc,new))
    assert reconstructed==(F(1,2),F(1,2),0) and reconstructed!=new

    # Positive selector stability, checked by direct subset-pair covariance.
    distributions=0
    for a in range(13):
      for b in range(13-a):
        w=tuple(F(x,12) for x in (a,b,12-a-b))
        bits=list(product((0,1),repeat=3))
        mean=lambda x:sum(u*v for u,v in zip(w,x))
        defect=max(abs(mean(had(x,y))-mean(x)*mean(y)) for x,y in product(bits,repeat=2))
        subset=max(mean(x)*(1-mean(x)) for x in bits)
        assert defect==subset
        m=max(w)
        if defect<F(2,9): assert m>F(2,3) and defect==m*(1-m)
        distributions+=1
    out={'status':'PASS','orthogonal_unit_preserving_frame':t,'wrong_native_AND':wrong,
         'transported_product_cases':count,'unital_homomorphisms_in_256_matrix_grid':len(accepted),
         'invertible_homomorphisms':len(invertible),'initial_partition_cells':2,
         'cells_after_relation_preimage':3,'failed_decoded_new_predicate':reconstructed,
         'selector_distributions_checked':distributions,
         'scope':'Finite checks supplement the proofs in the candidate memo; no novelty certification.'}
    Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2,default=str)+'\n',encoding='utf-8')
    print(json.dumps(out,indent=2,default=str))

if __name__=='__main__':main()
