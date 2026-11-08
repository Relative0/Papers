from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
from pathlib import Path
import argparse,json,hashlib,time
D,W=F(1,10),F(1,20)
def bands(us):
    c=0; out=[]
    for k,u in enumerate(us):
        c-=2**k*u; r=D*(2**(k+1)-1);out.append((c-r,c+r))
    return out
def robust_word(x,bs):
    if any(l<=x<r for l,r in bs):return None
    return tuple(int(x>=r) for l,r in bs)
def post(B,u):return tuple(((l+u)/2-W,(r+u)/2+W) for l,r in B)
def out(B):
    if all(l>=0 for l,r in B):return 1
    if all(r<=0 for l,r in B):return 0
    return None
def split(B,t,b):
    ans=[]
    for l,r in B:
        a,z=(max(l,t),r) if b else (l,min(r,t))
        if a<z:ans.append((a,z))
    return tuple(ans)
def main():
    start=time.perf_counter();words=0;pairs=0;first={1:0,2:0,3:0}
    for H in range(1,7):
        for us in product((-1,0,1),repeat=H):
            words+=1;bs=bands(us)
            cuts=sorted({F(-2),F(2)}|{t for b in bs for t in b if -2<=t<=2})
            candidates=sorted(set(cuts)|{(l+r)/2 for l,r in zip(cuts,cuts[1:])})
            valid=[(x,robust_word(x,bs)) for x in candidates if robust_word(x,bs) is not None]
            for (x,v),(y,z) in combinations(valid,2):
                if v==z:continue
                n=next(i+1 for i,(a,b) in enumerate(zip(v,z)) if a!=b)
                assert n<=3
                if n>1:
                    s=us[0];assert s in (-1,1)
                    assert us[:n]==(s,)*(n-1)+(-s,)
                    assert x<s<y
                xx,yy=x,y
                for k in range(n):
                    assert x<=xx<=y and x<=yy<=y
                    if k<n-1:xx=(xx+us[k])/2;yy=(yy+us[k])/2
                first[n]+=1;pairs+=1
    B=((F(21,20),F(23,20)),(F(37,20),F(39,20)))
    us=(F(1,2),F(-1));E=(F(1),)
    @lru_cache(None)
    def online(B,k,b):
        if k==len(us):return True
        nxt=post(B,us[k])
        if out(nxt) is not None and online(nxt,k+1,b):return True
        if b:
            for t in E:
                branches=[split(B,t,a) for a in (0,1)]
                if all(branches) and all(online(S,k,b-1) for S in branches):return True
        return False
    assert not online(B,0,0) and online(B,0,1)
    assert not split(B,F(1),0) # all batch tests constant
    P=post(B,us[0]);assert out(P)==1
    assert P==((F(29,40),F(7,8)),(F(9,8),F(51,40)))
    second=[out(post(split(P,F(1),b),-1)) for b in (0,1)]
    assert second==[0,1]
    # Endpoint cases of bad bands, including the upper (safe-positive) equality.
    assert robust_word(F(9,5),bands(us))==(1,1)
    assert robust_word(F(6,5),bands(us)) is None
    assert robust_word(F(6,5)-F(1,1000),bands(us))==(1,0)
    return {'status':'PASS','arithmetic':'exact fractions.Fraction',
       'original_geometry':{'action_words_through_H6':words,'robust_different_word_pairs':pairs,
                            'first_difference_counts':first,'violations':0,
                            'scope':'finite corroboration; all-horizon proof in report'},
       'extended_instance':{'inputs':['1/2','-1'],'thresholds':['1'],
          'initial_intervals':[[str(l),str(r)] for l,r in B],
          'checkpoint1_intervals':[[str(l),str(r)] for l,r in P],
          'first_forecast':1,'second_forecasts_by_query_answer':second,
          'online_minimum_total_probes':1,'batch_budget':'infinity',
          'exact_DP_states':online.cache_info().currsize},
       'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'runtime_seconds':round(time.perf_counter()-start,6)}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():raise SystemExit('Refusing overwrite')
    result=main()
    with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
