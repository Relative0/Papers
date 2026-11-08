from fractions import Fraction as F
from functools import lru_cache
from itertools import product

states=list(product((0,1),('H','R','U')))
eps=F(1,10)
delta=F(1,5)
prior=tuple(F(1,2)*x for t in (0,1) for x in (F(2,5),F(2,5),F(1,5)))

def one(e,t,m):
    if e=='R': return (1-delta) if t else delta
    truth=t if e=='P' else 0
    if m=='U': return F(1,2)
    return 1-eps if truth^(m=='R') else eps

K={e:tuple(one(e,*h) for h in states) for e in ('P','C','R')}

def solve(costs,rho,horizon):
    @lru_cache(None)
    def rec(b,n):
        p=sum(b[3:]); term=[(p,'a0'),(1-p,'a1'),(rho,'abstain')]
        vals=term[:]
        if n:
            for e in costs:
                v=costs[e]
                for y in (0,1):
                    w=tuple(x*(k if y else 1-k) for x,k in zip(b,K[e])); z=sum(w)
                    v+=z*rec(tuple(x/z for x in w),n-1)[0]
                vals.append((v,e))
        return min(vals,key=lambda x:x[0]),vals
    # unwrap nested return is needed by recursion

def run(costs,rho,horizon):
    @lru_cache(None)
    def rec(b,n):
        p=sum(b[3:]); vals=[(p,'a0'),(1-p,'a1'),(rho,'abstain')]
        if n:
            for e in costs:
                v=costs[e]
                for y in (0,1):
                    w=tuple(x*(k if y else 1-k) for x,k in zip(b,K[e])); z=sum(w)
                    v+=z*rec(tuple(x/z for x in w),n-1)[0]
                vals.append((v,e))
        return min(vals,key=lambda x:x[0])
    def tree(b,n,depth=0):
        v,a=rec(b,n)
        print(' '*depth,a,str(v),'p1',str(sum(b[3:])))
        if a in costs:
            for y in (0,1):
                w=tuple(x*(k if y else 1-k) for x,k in zip(b,K[a])); z=sum(w)
                print(' '*depth,'y=',y,'prob',str(z))
                tree(tuple(x/z for x in w),n-1,depth+2)
    print('costs',costs,'rho',rho,'horizon',horizon,'root',rec(prior,horizon),rec.cache_info())
    tree(prior,horizon)

if __name__=='__main__':
    run({'P':F(1,100),'C':F(1,50),'R':F(2,25)},F(1,4),3)
    run({'P':F(1,100),'C':F(1,50),'R':F(2,25)},F(1,4),4)
