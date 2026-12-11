"""Independent interval iteration in physical coordinates. Floating-point work only selects dyadic inputs."""
from fractions import Fraction as F
from math import sqrt
import json
Q=1<<224
DEN=1<<40
def orbit(d,prefix):
    r=d**3*Q
    s=(F(1,2)-d)*Q
    assert r.denominator==s.denominator==1
    rl=rh=int(r); sl=sh=int(s)
    # Store old r for the simultaneous update of s for both modes.
    def advance(r,s,mode,upper):
        sn=min(Q,s+r)
        if mode=="B":
            D=max(Q//2-s,0)
            n=r*(Q*Q-D*D)**3
            r=-(-n//Q**6) if upper else n//Q**6
        return r,sn
    if prefix:
        rl,sl=advance(rl,sl,"B",False); rh,sh=advance(rh,sh,"B",True)
    hit=None
    for i in range(1,18001):
        md="B" if i%2 else "A"
        if hit is None: assert sh<Q//2
        rl,sl=advance(rl,sl,md,False); rh,sh=advance(rh,sh,md,True)
        if hit is None and sl>=Q//2: hit=(i,md)
        if hit and i%2==0:
            y=d-d**3 if prefix else d
            return dict(hit=hit[0]+int(prefix),phase=hit[1],pairs=i//2,
                r=[F(rl,Q),F(rh,Q)], w=[F(sl-Q//2,Q)/y**3,F(sh-Q//2,Q)/y**3])
    raise AssertionError("budget")
def enc(x): return [str(z) for z in x]
def dec(x): return [x[0]*10**8//1,-(-x[1]*10**8//1)]
def case(d):
    a=orbit(d,False); b=orbit(d,True)
    g=[(a["r"][i]-b["r"][1-i])/2 for i in (0,1)]
    z=[(v-F(3,4)*d**5+F(15,4)*d**7)/d**9 for v in g]
    assert -43<=z[0]<=z[1]<=43
    rows=[dict(hit=y["hit"],phase=y["phase"],pairs=y["pairs"],r=enc(y["r"]),w=enc(y["w"])) for y in (a,b)]
    return dict(d=str(d),orbits=rows,ninth=enc(z),outward_1e8=dec(z))
# Find two nearby exact starts whose alternating orbits straddle the first-hit switch.
high=DEN//16; low=high-DEN//16384
assert orbit(F(high,DEN),False)["hit"]==431 and orbit(F(low,DEN),False)["hit"]==432
while high-low>1:
    mid=(high+low)//2
    if orbit(F(mid,DEN),False)["hit"]==431: high=mid
    else: low=mid
data={"endpoint":case(F(1,16)), "transition_low":case(F(low,DEN)), "transition_high":case(F(high,DEN))}
assert data["transition_high"]["orbits"][0]["hit"]==431 and data["transition_low"]["orbits"][0]["hit"]==432
# Midpoint quadrature here selects inputs only. All reported values after selection use exact integer bounds.
nodes=[(i+0.5)/2048 for i in range(2048)]
T=sum(1/(1+x**3) for x in nodes)/len(nodes)
c=sum((-9*x**5-15*x*x+24)/(10*(1+x**3)**2) for x in nodes)/len(nodes)
for n in (2000,6000):
    for a in (0.25,0.75):
        d=F(round(DEN*sqrt(T/(n+1-a-c))),DEN)
        data[f"n{n}_w{a}"]=case(d)
assert F(data["n6000_w0.25"]["ninth"][1]) < F(data["n6000_w0.75"]["ninth"][0])
print(json.dumps(data, indent=2))

