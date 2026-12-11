"""Exact series for the clock constants, and base-four cylinder certificates."""
from fractions import Fraction as R
import json
from pathlib import Path

def clock(bits):
    # Work on a dyadic lattice. For both sums round EVERY term outwards.
    q=1<<bits
    log=[0,0]; angle=[0,0]
    for i in range(bits):
        for sums,den,sign in ((log,(2*i+1)*3**(2*i+1),1),
                              (angle,(2*i+1)*3**i,(-1)**i)):
            num=2*q*sign
            sums[0]+=num//den
            sums[1]+=-(-num//den)
    # log2=2 atanh(1/3); pi/sqrt(3)=2 sum (-1)^i/(3^i(2i+1)).
    # Both absolute tails <1/q for bits>=8.
    assert 3**bits>3*q
    log=[R(log[0],q),R(log[1]+1,q)]
    angle=[R(angle[0]-1,q),R(angle[1]+1,q)]
    T=[(l+a)/3 for l,a in zip(log,angle)]
    c=[7*l/30+R(3,10)+8*a/15 for l,a in zip(log,angle)]
    return T,c
def base4(j,n):
    return "".join(str((j//4**i)%4) for i in reversed(range(n)))
if __name__=="__main__":
    T,c=clock(1200)
    delta=[2*t-1 for t in T]
    result={}
    for name,offset in (("min",0),("max",1)):
        v=[(a+offset)/2 for a in delta]
        target=[-c[1]-v[1],-c[0]-v[0]]
        lift=target[0]//1
        target=[x-lift for x in target]
        assert 0<=target[0]<=target[1]<1
        for n in (2,3,4):
            M=4**n
            j=target[0]*M//1
            assert target[1]*M//1==j
            cell=(R(j,M),R(j+1,M))
            err=max(target[1]-cell[0],cell[1]-target[0])
            assert err<min(delta[0],1-delta[1])/2
            curv=3*(1-delta[0] if name=="min" else delta[1])/4
            hits=[]
            for k in range(4,513):
                l,h=[x*4**(k+n)//1 for x in T]
                assert l==h
                if l%M==j: hits.append(k)
            result[name+str(n)]=dict(word=base4(j,n),hits=hits,
                phase_error_ceiling_1e9=-(-curv*err**2*10**9//1),
                cell=[str(x) for x in cell])
    print(json.dumps(result,indent=2))

