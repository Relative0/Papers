"""Independent check of each edited model using chain ranks on the raw order."""
import json,time
from collections import Counter
from itertools import permutations,combinations
from audit import D,relation,worlds,mod2,mismatch,CORE,lt

def odd_profile(vs,r,bits):
    ws=worlds(vs,r,bits);cells=[()];sizes=[1];ranks=[0]
    succ={u:[v for v in ws if lt(u,v,r)] for u in ws}
    while cells:
        ids={c:i for i,c in enumerate(cells)}
        cells=[(w,) for w in ws] if cells==[()] else [c+(w,) for c in cells for w in succ[c[-1]]]
        basis={}
        for c in cells:
            d={ids[c[:i]+c[i+1:]]:(1 if i%2==0 else 2) for i in range(len(c))}
            while d:
                j=max(d);v=d[j]
                if j not in basis:
                    basis[j]={x:y*v%3 for x,y in d.items()};break
                for x,y in basis[j].items():
                    z=(d.get(x,0)-v*y)%3
                    if z:d[x]=z
                    else:d.pop(x,None)
        sizes.append(len(cells));ranks.append(len(basis))
    return {str(i-1):v-ranks[i]-ranks[i+1] for i,v in enumerate(sizes[:-1]) if v!=ranks[i]+ranks[i+1]}

def main():
    g=json.loads((D/'graph.json').read_text());model=min((n['model'] for n in g['nodes']),key=lambda n:len(n['allowed_bits']))
    vs,order=relation(model);bits=model['allowed_bits'];records=[];counts=Counter()
    assert mod2(vs,order,bits)=={'2':1,'3':1} and odd_profile(vs,order,bits)=={}
    deadline=time.monotonic()+300
    for deleted in vs:
        if len(bits[deleted])!=2:continue
        ws=[v for v in vs if v!=deleted];r={e for e in order if deleted not in e}
        edits=[(['none'],r)]
        for a,b in permutations(ws,2):
            if (a,b) in r:
                if not any((a,v) in r and (v,b) in r for v in ws):edits.append((['remove',a,b],r-{(a,b)}))
            elif (b,a) not in r:
                extra=relation(dict(allowed_bits={v:bits[v] for v in ws},covers=sorted(r|{(a,b)})))[1]
                edits.append((['add',a,b],extra))
        for edit,s in edits:
            assert time.monotonic()<deadline
            rec=dict(deleted=deleted,edit=edit)
            if not set(combinations(CORE,2))<=s:status='core order'
            elif mismatch(ws,s,bits):status='Euler mismatch'
            else:
                b2=mod2(ws,s,bits);rec['mod2']=b2
                if b2!={'2':1,'3':1}:status='mod2 mismatch'
                else:
                    b3=odd_profile(ws,s,bits);rec['mod3']=b3
                    status='mod3 mismatch' if b3 else 'needs further test'
            counts[status]+=1;rec['status']=status;records.append(rec)
    (D/'edit-audit.json').write_text(json.dumps(dict(counts=counts,records=records),separators=(',',':'))+'\n')
    print(counts)
if __name__=='__main__':main()
