import json,sys
sys.dont_write_bytecode=True
from independent_verify import LEGAL,evaluate
from fractions import Fraction as F
cert=json.load(open('outputs/iteration_03/certificates.json'))
seen=set()
def go(p,path=''):
    if p[0]=='stop':return
    seen.add((path,p[1],p[2]))
    go(p[3],path+'0');go(p[4],path+'1')
for m in next(c for c in cert if c['mode']=='gate_max')['mixture']:go(m['policy'])
print('Maximal-optimum test nodes:',sorted(seen))
bad=[]
for e,c in LEGAL:
    for ee,cc in LEGAL:
        if e==ee and c&cc and (e,c&cc) not in LEGAL:bad.append((e,c,cc,c&cc))
print('Nonempty intersection violations:',bad)
assert not bad
assert ('q',11) in LEGAL and ('q',14) not in LEGAL and ('q',10) not in LEGAL

# Directly evaluate the two-increment policy and the carrier-expansion witness.
stop=['stop',0]
two=['test','q',7,stop,['test','r',6,stop,stop]]
small=['test','q',6,['test','r',6,stop,stop],stop]
large=['test','q',15,['test','r',6,stop,stop],stop]
for _ in range(3):
    two=['test','q',15,stop,two]
    small=['test','q',15,stop,small]
    large=['test','q',15,stop,large]
for name,p in [('two increments',two),('small carrier',small),('expanded carrier',large)]:
    ms,rows=evaluate(p,5,'free',F(1,50))
    print(name,'state risks',[str(r[0]) for r in ms],'commit rows',rows)
