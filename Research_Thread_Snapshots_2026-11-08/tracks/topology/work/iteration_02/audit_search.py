import random,json,time
from itertools import product, combinations
from pathlib import Path

def inspect(n,edges,labels):
    deleted=[e for e in edges if labels[e[0]] & ~labels[e[1]]]
    ix={e:i for i,e in enumerate(deleted)}
    triangles=[(a,b,c) for a,b in edges for c in range(b+1,n) if (b,c) in edges]
    graph=[[] for _ in deleted]
    cols=[]
    for a,b,c in triangles:
        cc=[(ix[e],s) for e,s in [((a,b),1),((a,c),-1),((b,c),1)] if e in ix]
        if len(cc)==3:return None
        if cc:
            cols.append(cc)
        if len(cc)==2:
            (i,si),(j,sj)=cc
            factor=-si*sj
            graph[i].append((j,factor,(a,b,c)))
            graph[j].append((i,factor,(a,b,c)))
    color={}
    for s in range(len(deleted)):
        if s in color:continue
        color[s]=1; stack=[s]
        while stack:
            i=stack.pop()
            for j,f,t in graph[i]:
                if j not in color:color[j]=color[i]*f;stack.append(j)
                elif color[j]!=color[i]*f:
                    return dict(n=n,edges=sorted(edges),labels=labels,deleted=deleted,triangles=triangles,columns=cols)
    return None

def main():
    random.seed(71209)
    start=time.monotonic()
    attempts=0
    for n in range(6,19):
        for trial in range(100000):
            split=n//3
            lower=range(split); middle=range(split,2*split); upper=range(2*split,n)
            edges={(a,b) for a,b in product(lower,middle) if random.random()<.5}
            edges|={(b,c) for b,c in product(middle,upper) if random.random()<.5}
            edges|={(a,c) for a,b in tuple(edges) for c in upper if (b,c) in edges}
            labels=[random.randrange(4) for _ in range(n)]
            attempts+=1
            result=inspect(n,edges,labels)
            if result:
                result['attempts']=attempts
                result['seconds']=time.monotonic()-start
                Path(__file__).with_name('audit_witness.json').write_text(json.dumps(result,indent=2))
                print(json.dumps(result));return
        print(n,attempts,time.monotonic()-start,flush=True)
    print('none')
if __name__=='__main__':main()
