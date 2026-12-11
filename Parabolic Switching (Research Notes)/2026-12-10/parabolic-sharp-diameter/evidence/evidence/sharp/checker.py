"""Version 9: outward integer cell images and exact finite-word transition tests."""
from fractions import Fraction as R
import sys,json

S=10**6   # integer band coordinates are in millionths of Y
N=1024    # length-five base-four cells
def verify_parameters():
    m=80
    log=sum(R(1,j*2**j) for j in range(1,m+1))
    angle=2*sum(R((-1)**j,(2*j+1)*3**j) for j in range(m))
    l,u=log,log+R(1,2**m)
    t,T=(l+angle)/3,(u+angle+R(2,(2*m+1)*3**m))/3
    for lo,hi,num in ((2*t-1,2*T-1,671297697),
                      (R(3,10)-3*u/10+8*t/5,R(3,10)-3*l/10+8*T/5,1429094003)):
        assert R(num-1,10**9)<lo<=hi<R(num+1,10**9)

def enclose(n=N):
    verify_parameters()
    L=2*n*10**9
    c=1429094003*2*n
    D=671297697*2*n
    def f(w):
        w%=L
        return w*(2*w-L)*(w-L)
    den=8*L**3
    critical=[(v+j*L) for j in range(-4,1) for v in (0,D,D//2,(L+D)//2)]
    out=[]
    for i in range(n):
        a=-c-(i+1)*(L//n); b=a+(L//n)
        vals=[f(w-D)-f(w) for w in [a,b]+[v for v in critical if a<v<b]]
        # |Y(c,D)-Y(c0,D0)| <= |c-c0|/4 + |D-D0|/8 < 10^-9.
        low=(min(vals)*10**9-den)*S//(den*10**9)
        high=-(((-max(vals)*10**9-den)*S)//(den*10**9))
        out.append((low,high))
    return out

def recurrent(active,n=N):
    # Two-pass strongly connected component classification.
    e={i:[(4*i+t)%n for t in range(4) if (4*i+t)%n in active] for i in active}
    rev={i:[] for i in e}
    for i,ee in e.items():
        for j in ee: rev[j].append(i)
    sys.setrecursionlimit(3*n)
    order=[];seen=set()
    def visit(i):
        if i not in seen:
            seen.add(i)
            for j in e[i]:visit(j)
            order.append(i)
    for i in e:visit(i)
    seen.clear()
    def collect(i,group):
        if i not in seen:
            seen.add(i);group.add(i)
            for j in rev[i]:collect(j,group)
    simple=[];bad=[]
    for i in reversed(order):
        if i in seen:continue
        group=set();collect(i,group)
        if len(group)==1 and i not in e[i]:continue
        branch=[t for t in sorted(group) if sum(j in group for j in e[t])>1]
        if branch:bad.append((branch[0],sorted(group)))
        else:simple.append(len(group))
    return sorted(simple),bad

def test(width,step,n=N,inner=False,stop=True):
    boxes=enclose(n)
    rows=[]
    for low in range(min(a for a,b in boxes)//step*step,max(b for a,b in boxes)+1,step):
        hi=low+width+(0 if inner else step)
        if inner: active={i for i,(a,b) in enumerate(boxes) if low<=a and b<=hi}
        else: active={i for i,(a,b) in enumerate(boxes) if b>=low and a<=hi}
        cycles,bad=recurrent(active,n)
        rows.append(dict(lo=low,hi=hi,active=len(active),cycles=cycles,branch=bad))
        if bad and stop:break
    return rows
if __name__=="__main__":
    width,step,n,inner=map(int,sys.argv[1:])
    rows=test(width,step,n,inner)
    print(json.dumps(dict(version=9,scale=S,width=width,step=step,cells=n,inner=bool(inner),rows=rows)))

