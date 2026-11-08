"""Exact finite diagnostics for CM frame/chain-ring compatibility.

Standard library only. No imports of earlier research code. Counts are
assertions, not independent proofs. Writes only beside this script.
"""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
COUNTS = Counter()
def check(condition, label):
    COUNTS[label] += 1
    if not condition:
        raise AssertionError(label)

def indices(a):
    while a:
        bit = a & -a
        yield bit.bit_length()-1
        a ^= bit

def permute(a, p):
    result=0
    for i in indices(a): result ^= 1 << p[i]
    return result

def convolution(a,b,N,cyclic=True):
    c=0
    for i in indices(a):
        for j in indices(b):
            c ^= 1 << ((i+j)%N if cyclic else i^j)
    return c

def truncated(a,b,N):
    c=0
    for i in indices(a):
        for j in indices(b):
            if i+j<N: c ^= 1 << (i+j)
    return c

def cyclic_to_u(a,N):
    # t^i=(1+u)^i; Lucas' parity criterion j subset i.
    c=0
    for i in indices(a):
        for j in range(N):
            if (j & i)==j: c ^= 1 << j
    return c

def valuation(a,N):
    c=cyclic_to_u(a,N)
    return (c & -c).bit_length()-1 if c else N

def squarefree_to_u(a,n):
    # g_x=product_i (1+u_i)^x_i; masks index squarefree monomials.
    c=0
    for x in indices(a):
        s=x
        while True:
            c ^= 1 << s
            if s==0: break
            s=(s-1)&x
    return c

def squarefree_mul(a,b):
    c=0
    for i in indices(a):
        for j in indices(b):
            if not (i&j): c ^= 1 << (i|j)
    return c

def anf_degree(a,n):
    coeff=[(a>>x)&1 for x in range(1<<n)]
    for bit in range(n):
        for x in range(1<<n):
            if x&(1<<bit): coeff[x] ^= coeff[x^(1<<bit)]
    return max((x.bit_count() for x,c in enumerate(coeff) if c),default=-1)

def frame(n, order, flips):
    return tuple(sum(((x>>order[i])&1)<<i for i in range(n)) ^ flips for x in range(1<<n))

def binary_rank(columns):
    pivots={}
    for v in columns:
        while v:
            k=v.bit_length()-1
            if k in pivots: v ^= pivots[k]
            else:
                pivots[k]=v
                break
    return len(pivots)

summary={}
for n in (2,3):
    N=1<<n
    gray=[(N-1)^(i^(i>>1)) for i in range(N)]
    inv={x:i for i,x in enumerate(gray)}
    frames=[]
    for order in permutations(range(n)):
        for flips in range(N):
            p=frame(n,order,flips)
            pcyc=tuple(inv[p[gray[i]]] for i in range(N))
            frames.append((order,flips,p,pcyc))
    preserving=[]
    for order,flips,p,pcyc in frames:
        good=True
        for a in range(1<<N):
            same=valuation(a,N)==valuation(permute(a,pcyc),N)
            COUNTS['cyclic_frame_scalar_comparisons'] += 1
            good &= same
        if good: preserving.append({'order':order,'flips':flips})
    check(len(frames)==(8 if n==2 else 48),'signed_frame_group_sizes')
    if n==2: check(len(preserving)==8,'binary_full_frame_invariance')
    else: check(len(preserving)<48,'ternary_full_frame_failure')
    summary[f'n{n}_cyclic']={'slot_order':gray,'frame_count':len(frames),
        'valuation_preserving_frames':len(preserving),'preserving_frames':preserving}

    if n==2:
        all_preservers=[]
        for pcyc in permutations(range(N)):
            good=all(valuation(a,N)==valuation(permute(a,pcyc),N) for a in range(16))
            if good: all_preservers.append(pcyc)
        check(len(all_preservers)==8,'all_24_slot_permutation_stabilizer')
        summary['binary_all_slot_permutations']={'total':24,'preserve_filtration':len(all_preservers)}
        for order,flips,p,pcyc in frames:
            k=pcyc[0]
            eps=next(e for e in (1,-1) if all(pcyc[i]==(k+e*i)%4 for i in range(4)))
            twist=1 << ((-k)%4)
            for a,b in product(range(16),repeat=2):
                left=permute(convolution(a,b,4),pcyc)
                right=convolution(twist,convolution(permute(a,pcyc),permute(b,pcyc),4),4)
                check(left==right,'binary_twisted_product_covariance')
        summary['binary_valuation_counts']=dict(Counter(valuation(a,4) for a in range(16)))

    if n==3:
        order=(1,2,0)
        p=frame(3,order,0)
        pcyc=tuple(inv[p[gray[i]]] for i in range(N))
        check(all(p[p[p[x]]]==x for x in range(N)) and any(p[x]!=x for x in range(N)),
              'nontrivial_order_three_action')
        witness=next(a for a in range(1,256) if valuation(a,8)!=valuation(permute(a,pcyc),8))
        truth=sum(((witness>>i)&1)<<gray[i] for i in range(N))
        moved=permute(witness,pcyc)
        summary['order_three_witness']={'variable_permutation':order,'slot_permutation':pcyc,
            'cyclic_mask_before':witness,'cyclic_mask_after':moved,
            'true_assignments_before':[gray[i] for i in indices(witness)],
            'true_assignments_after':[gray[i] for i in indices(moved)],
            'u_coefficients_before':cyclic_to_u(witness,8),
            'u_coefficients_after':cyclic_to_u(moved,8),
            'valuation_before':valuation(witness,8),'valuation_after':valuation(moved,8),
            'ANF_degree':anf_degree(truth,3)}

    # All squarefree radical degrees, independently compared with ANF.
    for a in range(1,1<<N):
        coeff=squarefree_to_u(a,n)
        radical_order=min(i.bit_count() for i in indices(coeff))
        check(radical_order==n-anf_degree(a,n),'radical_ANF_identity')
        if n==3:
            for order,flips,p,pcyc in frames:
                image=squarefree_to_u(permute(a,p),n)
                check(min(i.bit_count() for i in indices(image))==radical_order,
                      'squarefree_all_frame_filtration')
    # Full multiplication tables, compared to separate nilpotent-coordinate code.
    for a,b in product(range(1<<N),repeat=2):
        check(cyclic_to_u(convolution(a,b,N),N)==truncated(cyclic_to_u(a,N),cyclic_to_u(b,N),N),
              'cyclic_vs_truncated_multiplication')
        check(squarefree_to_u(convolution(a,b,N,False),n)==squarefree_mul(squarefree_to_u(a,n),squarefree_to_u(b,n)),
              'cube_vs_squarefree_multiplication')
    # Bilinearity makes testing all basis pairs sufficient for each frame map.
    for order,flips,p,pcyc in frames:
        for i,j in product(range(N),repeat=2):
            left=permute(convolution(1<<i,1<<j,N,False),p)
            right=convolution(1<<flips,convolution(1<<p[i],1<<p[j],N,False),N,False)
            check(left==right,'cube_twisted_product_covariance')

# Entire four-input truth-function population: no frame enumeration at n=4.
for a in range(1,1<<16):
    coeff=squarefree_to_u(a,4)
    check(min(i.bit_count() for i in indices(coeff))==4-anf_degree(a,4),'radical_ANF_identity')

# Reproduce binary ranks of the already-published local primitive separators.
for exponents,expected,h in [([0,0,3],9,2),([0,1,2],9,1)]:
    cols=[]
    for block,e in enumerate(exponents):
        # u^e, expanded in cyclic t coordinates (same involutory substitution).
        scalar=cyclic_to_u(1<<e,4)
        cols.extend(convolution(scalar,1<<j,4)<<(4*block) for j in range(4))
    check(binary_rank(cols)==expected,'retained_primitive_example_rank')
    check(exponents.count(min(exponents))==h,'retained_leading_multiplicity')

summary['status']='PASS'
summary['counts']=dict(COUNTS)
summary['total_checks']=sum(COUNTS.values())
summary['diagnostic_comparisons']=COUNTS['cyclic_frame_scalar_comparisons']
summary['passed_assertions']=summary['total_checks']-summary['diagnostic_comparisons']
summary['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
summary['scope']='Exact self-checks, not independent peer review; general obstruction proved analytically.'
(HERE/'verification_results.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))
