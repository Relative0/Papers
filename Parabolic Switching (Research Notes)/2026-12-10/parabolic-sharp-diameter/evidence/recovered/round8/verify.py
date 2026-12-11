"""Independent rational clock by integration, quadratic box images and return-path test."""
from fractions import Fraction as R
import json
from math import floor, ceil
from pathlib import Path

def plus(a,b): return (a[0]+b[0],a[1]+b[1])
def times(x,a): return tuple(sorted((x*a[0],x*a[1])))
# Integrate the geometric expansion of 1/(1+u^3) directly on [0,1].
# I_j = integral of (1-u^3)^j; integration by parts gives the recurrence below.
Q=1<<1200; lo=hi=Q; L=U=ll=lh=0
for j in range(1200):
    L+=lo//(1<<(j+1)); U+=-(-hi//(1<<(j+1)))
    lo=lo*3*(j+1)//(3*j+4);hi=-(-hi*3*(j+1)//(3*j+4))
    den=(j+1)*(1<<(j+1))
    ll+=Q//den; lh+=-(-Q//den)
T=(R(L,Q),R(U+1,Q))
log=(R(ll,Q),R(lh+1,Q))
c=plus((R(3,10),R(3,10)),plus(times(R(8,5),T),times(R(-3,10),log)))
D=plus(times(2,T),(-1,-1))
D0=D[0]*2**40//1*R(1,2**40)
C0=c[0]*2**40//1*R(1,2**40)
assert D[1]-D0 < R(1,2**39) and c[1]-C0<R(1,2**39)
def f(w):
    t=w%1
    return t*(t-R(1,2))*(t-1)/2
def level(w): return (f(w-D0)-f(w))/2
N=256
images=[]
for i in range(N):
    left=-C0-R(i+1,N); right=-C0-R(i,N)
    pts=[left,right]
    for n in range(floor(left)-1,ceil(right)+1):
        for p in (n,n+D0,n+D0/2,n+(1+D0)/2):
            if left<=p<=right:pts.append(p)
    vals=[level(p) for p in pts]
    images.append((min(vals)-R(1,2**39),max(vals)+R(1,2**39)))
def can_return(s,t,allowed):
    seen=set();todo=[s]
    while todo:
        j=todo.pop()
        if j==t:return True
        if j in seen:continue
        seen.add(j)
        todo.extend((4*j+e)%N for e in range(4) if (4*j+e)%N in allowed)
    return False
b=R(1,1000);count=0
for j in range(min(p for p,q in images)//b,max(q for p,q in images)//b+1):
    allowed={i for i,(l,r) in enumerate(images) if l<=(j+2)*b and r>=j*b}
    for i in allowed:
        nxt=[(4*i+e)%N for e in range(4) if (4*i+e)%N in allowed]
        assert sum(can_return(t,i,allowed) for t in nxt)<=1
    count+=1
words=json.loads(Path("words.json").read_text(encoding="utf-8-sig"))
for key,row in words.items():
    word=row["word"]; n=len(word); m=4**n
    vertex=times(R(1,2),plus(D,(1,1) if key.startswith("max") else (0,0)))
    pre=times(-1,plus(vertex,c))
    code=int(word,4)
    assert all(int(p*m//1)%m==code for p in pre) and pre[1]-pre[0]<1/m
    hits=[]
    for k in range(4,513):
        factor=4**(k+n);l=T[0]*factor//1;u=T[1]*factor//1
        assert l==u
        if l%m==code:hits.append(k)
    assert hits==row["hits"]
print(json.dumps(dict(verified_bands=count,all_return_tests="at most one returning successor",
                      digit_checks=len(words)*509,diameter_strictly_greater_than="1/1000"),indent=2))

