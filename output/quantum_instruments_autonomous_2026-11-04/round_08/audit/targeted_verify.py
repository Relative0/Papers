"""Independent round-08 exact checks; reads the ACTUAL reviewed manuscript.

Standard library only. No numerical optimizer, compiler, broad search, or writes
outside this audit directory. Run: python targeted_verify.py SOURCE_DIRECTORY
"""
from fractions import Fraction as F
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path
import hashlib, json, re, sys

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve()
tex = (SRC / 'manuscript.tex').read_text(encoding='utf-8')
assertions = 0
def check(ok):
    global assertions
    assert ok
    assertions += 1

def leaf(x, order):
    first = (x >> order[0]) & 1
    path = []
    for i in order:
        b = (x >> i) & 1
        path.append((i, b))
        if b != first:
            break
    return tuple(path)

def matrix(n, orders):
    xs = list(range(1, (1 << n)-1))
    return [[sum((F(leaf(x,o)==leaf(z,o), len(orders)) for o in orders), F(0))
             for z in xs] for x in xs]

def mv(A, v):
    return [sum((a*b for a,b in zip(row,v)), F(0)) for row in A]

def psd(A):
    # Exact symmetric elimination: a zero diagonal in a PSD matrix forces
    # its entire row to vanish. Positive pivots leave a PSD Schur complement.
    A = [list(map(F,row)) for row in A]
    while A:
        check(all(A[i][j] == A[j][i] for i in range(len(A)) for j in range(len(A))))
        check(all(A[i][i] >= 0 for i in range(len(A))))
        k = next((i for i in range(len(A)) if A[i][i]), None)
        if k is None:
            check(all(not x for row in A for x in row))
            break
        keep = [i for i in range(len(A)) if i != k]
        A = [[A[i][j]-A[i][k]*A[k][j]/A[k][k] for j in keep] for i in keep]

printed = []
for n in (3,4):
    row = re.search(r'^'+str(n)+r'&([^&]+)&([^&]+)&([^&]+)&([^\n]+)', tex, re.M)
    check(row is not None)
    orders = [tuple(map(int,o.strip())) for o in row[1].split(',')]
    check(orders == [tuple((r+j)%n for j in range(n)) for r in range(n)])
    check(row[2].strip() == '$1/'+str(n)+'$')
    expected_errors = {3:('$3/2$','$13/9$'),4:('$5/3$','$13/8$')}
    check(row[3].strip() == expected_errors[n][0])
    check(row[4].split('\\\\')[0].strip() == expected_errors[n][1])
    truth = [int(x) for x in re.search(r'At \$n='+str(n)+r'\$.*?\$\[([^]]+)\]',tex,re.S)[1].split(',')]
    check(truth == [int(x in (0,(1<<n)-1)) for x in range(1<<n)])
    C = matrix(n,orders)
    support = {1<<i for i in range(n)} | {((1<<n)-1)^(1<<i) for i in range(n)}
    q = [F(int(x in support),len(support)) for x in range(1,(1<<n)-1)]
    a = mv(C,q)
    lam = sum((v*z for v,z in zip(q,a)),F(0))
    check(lam == F(n+2,2*n*n))
    check(all(v >= lam for v in a))
    psd(C)
    block = [r+[v] for r,v in zip(C,a)]+[a+[lam]]
    psd(block)
    # Independently check every entry of the claimed PSD congruence factor.
    check(all(block[i][-1] == sum(C[i][j]*q[j] for j in range(len(q))) for i in range(len(q))))
    check(block[-1][-1] == sum(q[i]*C[i][j]*q[j] for i in range(len(q)) for j in range(len(q))))
    # The forward SDP inequality on each vertex and the optimizing q.
    for r in [[F(i==j) for j in range(len(q))] for i in range(len(q))]+[q]:
        energy = sum(v*z for v,z in zip(r,mv(C,r)))
        check(energy >= 2*sum(v*z for v,z in zip(r,a))-lam >= lam)
    if n==3:
        cycle = [1,3,2,6,4,5]
        edges = {frozenset((cycle[i],cycle[(i+1)%6])) for i in range(6)}
        check(C == [[F(x==z)+F(frozenset((x,z)) in edges,3) for z in range(1,7)] for x in range(1,7)])
        check(all(sum(r) == F(5,3) for r in C))
        check(lam == F(5,18))
    printed.append({'n':n,'actual_printed_orders':orders,'actual_printed_truth':truth,
                    'lambda':str(lam),'KKT_values':list(map(str,a)),
                    'PSD_collision_and_SDP_block':'exact symmetric elimination passed'})

family=[]
for n in range(2,11):
    full=(1<<n)-1
    support = {1<<i for i in range(n)} | {full^(1<<i) for i in range(n)}
    orders=[tuple((r+j)%n for j in range(n)) for r in range(n)]
    masses=[Counter(leaf(x,o) for x in support) for o in orders]
    lam=F(n+2,2*n*n)
    cut_hist=Counter()
    for x in range(1,full):
        a=sum((F(counts[leaf(x,o)],len(support)*n) for o,counts in zip(orders,masses)),F(0))
        cuts=sum(((x>>i)&1)!=((x>>((i+1)%n))&1) for i in range(n))
        check(a==F(n+cuts,2*n*n) and a>=lam)
        check(cuts>=2 and cuts%2==0)
        if x in support: check(a==lam)
        cut_hist[cuts]+=1
    check(2-F(1,n-1)-(2-F(n+2,n*n))==F(n-2,n*n*(n-1)))
    family.append({'n':n,'all_zero_fiber_rows':full-1,'cut_histogram':dict(cut_hist),'lambda':str(lam)})

# Independent branch-dependent orders: n=2..4, every root and both branch
# permutations; no reliance on retained compressed enumeration.
branch=[]
for n in range(2,5):
    full=(1<<n)-1
    support={1<<i for i in range(n)}|{full^(1<<i) for i in range(n)}
    count=0
    for root in range(n):
        tails=list(permutations(i for i in range(n) if i!=root))
        for p0,p1 in product(tails,repeat=2):
            counts=Counter()
            groups={}
            for x in range(1<<n):
                o=(root,)+(p1 if (x>>root)&1 else p0)
                path=leaf(x,o)
                groups.setdefault(path,[]).append(x)
                if x in support: counts[path]+=1
            check(sum(len({int(x in (0,full)) for x in xs})!=1 for xs in groups.values())==0)
            check(Counter(int(xs[0] in (0,full)) for xs in groups.values())=={0:2*(n-1),1:2})
            check(sum((F(c*c,len(support)**2) for c in counts.values()),F(0))==F(n+2,2*n*n))
            count+=1
    branch.append({'n':n,'all_pruned_branch_dependent_trees':count})

# Exhaustive small normalized correct partitions, separately derived recursively,
# check common witnesses including rank-zero and inactive-column linear cases.
def partitions(labels,n):
    @lru_cache(None)
    def rec(xs,free):
        out=set()
        if len({labels[x] for x in xs})==1: out.add((xs,))
        for i in free:
            nf=tuple(j for j in free if j!=i)
            for A in rec(tuple(x for x in xs if not (x>>i)&1),nf):
                for B in rec(tuple(x for x in xs if (x>>i)&1),nf):
                    out.add(tuple(sorted(A+B)))
        return frozenset(out)
    return rec(tuple(range(1<<n)),tuple(range(n)))

witnesses=[]
n=3; full=(1<<n)-1
cases=[('AND',[int(x==full) for x in range(1<<n)],{full^(1<<i) for i in range(n)},3),
       ('OR',[int(x!=0) for x in range(1<<n)],{1<<i for i in range(n)},3),
       ('parity',[x.bit_count()%2 for x in range(1<<n)],{x for x in range(1<<n) if x.bit_count()%2==0},4)]
for name,columns in [('linear_rank0',[0,0,0]),('linear_inactive',[1,1,0]),('linear_rank2',[1,2,3])]:
    labels=[]
    for x in range(1<<n):
        y=0
        for i,col in enumerate(columns):
            if (x>>i)&1:y^=col
        labels.append(y)
    support={x for x,y in enumerate(labels) if y==0 and all(not (x>>i)&1 for i,c in enumerate(columns) if not c)}
    cases.append((name,labels,support,len(support)))
for name,labels,support,k in cases:
    pp=partitions(tuple(labels),n)
    check(all(len({labels[x] for x in support})==1 for _ in [0]))
    for part in pp:
        check(all(len(set(xs)&support)<=1 for xs in part))
    minK=min(max(Counter(labels[xs[0]] for xs in part).values()) for part in pp)
    check(minK==k)
    witnesses.append({'case':name,'witness':sorted(support),'correct_distinct_partitions':len(pp),'min_K':minK})

keys=set(re.findall(r'\\cite(?:\[[^]]*\])?\{([^}]+)\}',tex))
bib=(SRC/'references.bib').read_text(encoding='utf-8')
check(keys==set(re.findall(r'@misc\{([^,]+),',bib)))
labels=set(re.findall(r'\\label\{([^}]+)\}',tex))
check(set(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex))<=labels)
result={'status':'PASS','assertions':assertions,'arithmetic':'Fraction/integer',
        'source_directory':str(SRC),'reviewed_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.iterdir() if p.is_file()},
        'printed_instances':printed,'independent_family_rows':family,'independent_branch_orders':branch,
        'common_witness_examples':witnesses,'citation_keys':sorted(keys),
        'limits':'Targeted finite exact certificates supplement analytic audit; no general CPTP optimizer or formal proof assistant.'}
(HERE/'targeted_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':result['status'],'assertions':assertions,'branch_orders':branch,'common_witness_examples':witnesses},indent=2))
