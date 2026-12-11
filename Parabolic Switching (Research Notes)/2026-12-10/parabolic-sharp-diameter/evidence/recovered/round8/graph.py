"""Directed word graph: certify that every possible narrow band forces a periodic tail."""
from fractions import Fraction as R
import json
from clock import clock

def F(x):
    x%=1
    return x*(x-R(1,2))*(x-1)/2
def bounds(N):
    T,c=clock(90)
    # Choose rational decimal approximants, then propagate parameter + cell errors.
    C=R((c[0]*10**8)//1,10**8); D=R(((2*T[0]-1)*10**8)//1,10**8)
    assert max(abs(x-C) for x in c)<R(2,10**8)
    assert max(abs(2*t-1-D) for t in T)<R(2,10**8)
    err=R(1,8*N)+R(1,10**8)
    bands=[]
    for j in range(N):
        w=-C-R(2*j+1,2*N)
        value=(F(w-D)-F(w))/2  # subtract the common 215/32
        bands.append((value-err,value+err))
    return bands

def components(vertices,N):
    # Kosaraju on the graph of overlapping length-n words.
    edges={i:[(4*i+t)%N for t in range(4) if (4*i+t)%N in vertices] for i in vertices}
    back={i:[] for i in vertices}
    for i,row in edges.items():
        for j in row: back[j].append(i)
    order=[]; seen=set()
    def forwards(i):
        if i in seen:return
        seen.add(i)
        for j in edges[i]: forwards(j)
        order.append(i)
    for i in vertices: forwards(i)
    seen.clear()
    def reverse(i,g):
        if i in seen:return
        seen.add(i);g.add(i)
        for j in back[i]:reverse(j,g)
    cycles=[]
    for i in reversed(order):
        if i in seen:continue
        block=set();reverse(i,block)
        if len(block)==1 and i not in edges[i]:continue
        if any(sum(j in block for j in edges[t])!=1 for t in block):return None
        cycles.append(len(block))
    return sorted(cycles)

def certify(modulus,width):
    bands=bounds(modulus)
    first=min(lo for lo,hi in bands)//width
    last=max(hi for lo,hi in bands)//width
    out=[]
    for j in range(first,last+1):
        active={i for i,(lo,hi) in enumerate(bands) if lo<=(j+2)*width and hi>=j*width}
        cycles=components(active,modulus)
        if cycles is None:raise AssertionError(("branching component",j))
        out.append([j,len(active),cycles])
    return dict(N=modulus,width=str(width),band_rows=out)
if __name__=="__main__":
    print(json.dumps(certify(256,R(1,1000)),indent=2))

