from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json
from pathlib import Path

BITS=((0,1,1,0),(1,1,0,0))
NAMES=('a','x','y','z')
ALPHA=F(1,50)
def rf(e,c):
    b=BITS[e]; vals=[b[h] for h in range(4) if c>>h&1]
    if c&1 and c&8:return b[0]<=b[3]
    if c&1:return b[0]==0 or all(v==1 for v in vals)
    if c&8:return b[3]==1 or all(v==0 for v in vals)
    return True
A=tuple((e,c) for e in range(2) for c in range(1,16) if rf(e,c))
MAXA=tuple(a for a in A if not any(e==a[0] and c!=a[1] and c|a[1]==c for e,c in A))
def mass(l,d):return sum(l[h] for h in range(4) if d>>h&1)
def child(l,e,y):return tuple(l[h]*(4 if BITS[e][h]==y else 1) for h in range(4))
def actions(l,d):return tuple((e,c) for e,c in A if 50*mass(l,d&~c)<=mass(l,d))
CHOICE={}
@lru_cache(None)
def maxrisk(l,d,n):
    if n==0:return F(0)
    out=F(0);choice=None
    for e,c in actions(l,d):
        z=F(mass(l,d&~c))+sum((maxrisk(child(l,e,y),d&c,n-1)/5 for y in range(2)),F(0))
        if z>out:out=z;choice=(e,c)
    CHOICE[l,d,n]=choice
    return out
def witness(l,d,n):
    a=CHOICE.get((l,d,n))
    if a is None:return 'stop'
    e,c=a
    return {'e':'qr'[e],'C':''.join(NAMES[h] for h in range(4) if c>>h&1),'D':''.join(NAMES[h] for h in range(4) if d>>h&1),'l':l,'risk':str(maxrisk(l,d,n)/mass(l,d)),'next':{str(y):witness(child(l,e,y),d&c,n-1) for y in range(2)}}
def search(N):
    current={((1,1,1,1),15):[]};bad=[];counts=[];maxima=[]
    for depth in range(N):
        counts.append(len(current)); nxt={}; maximum=(F(-1),None)
        for (l,d),path in current.items():
            rho=maxrisk(l,d,N-depth)/mass(l,d)
            if rho>maximum[0]:maximum=(rho,{'l':l,'D':d,'path':path})
            if rho>ALPHA:bad.append({'path':path,'depth':depth,'risk':str(rho),'witness':witness(l,d,N-depth)})
            for e,c in actions(l,d):
                for y in range(2):nxt.setdefault((child(l,e,y),d&c),path+[(e,c,y)])
        maxima.append({'depth':depth,'maximum_risk':str(maximum[0]),'state':maximum[1]})
        current=nxt
    return {'N':N,'states_by_depth':counts,'maxima_by_depth':maxima,'root_max_risk':str(maxrisk((1,1,1,1),15,N)/4),'violations':bad}
def expansion(N):
    out=[]
    for depth in range(N-1):
        for ys in product(range(2),repeat=depth):
            l=(1,1,1,1)
            for y in ys:l=child(l,0,y)
            for e,c in actions(l,15):
                for em,cm in MAXA:
                    if em!=e or cm==c or cm|c!=cm:continue
                    for y in range(2):
                        lc=child(l,e,y)
                        for e2,c2 in A:
                            smallnext=F(mass(lc,c&~c2),mass(lc,c))
                            largenext=F(mass(lc,cm&~c2),mass(lc,cm))
                            first=F(mass(l,15&~c),mass(l,15))+F(mass(lc,c&~c2),5*mass(l,15))
                            if smallnext<=ALPHA and first<=ALPHA and largenext>ALPHA:
                                out.append({'prefix':ys,'first':(e,c),'expand':(em,cm),'branch':y,'second':(e2,c2),'small_first_risk':str(first),'small_next_risk':str(smallnext),'large_next_risk':str(largenext)})
    return out
if __name__=='__main__':
    result={'legal_actions':A,'maximal_actions':MAXA,'immediate_only':[search(5),search(6)],'expansion_N5':expansion(5)}
    with Path(__file__).with_name('independent_search_results.json').open('w') as f:json.dump(result,f,indent=2)
    print('legal',len(A),'maximal',MAXA)
    for r in result['immediate_only']:
        print('N',r['N'],'states',r['states_by_depth'],'rootrisk',r['root_max_risk'],'violations',len(r['violations']))
        if r['violations']:print(json.dumps(r['violations'][0],indent=2))
    print('expansion witnesses',len(result['expansion_N5']))
    print(json.dumps(result['expansion_N5'][:4],indent=2))
