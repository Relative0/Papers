"""Exact finite audit experiment. Standard library, CPU only, no network.
Outputs are written only to the explicit --output-dir. Python 3.10+.
"""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import argparse, hashlib, json, time

N=R=3
M=8
T=24
CAP=384
BITS=9
CONTEXTS=list(product((0,1),repeat=3))
FINAL=[(0,1,0),(0,1,1),(1,0,0),(1,0,1)]
A={(0,0,1),(0,1,0),(0,1,1)}
B={(1,0,0),(1,0,1),(1,1,0)}

def error(n):
    return sum((F(comb(n,k)*4**(n-k),5**n) for k in range(n//2+1,n+1)),F())

def bit(s,j): return (s>>j)&1

def readout(s,x):
    first=bit(s,6) if x in A else bit(s,7) if x in B else bit(s,x[0])
    return (first,bit(s,2+x[1]),bit(s,4+x[2]),bit(s,0)^bit(s,6),bit(s,1)^bit(s,7))

def modular(t,s,y):
    block,pos=divmod(t,3)
    prior,c=divmod(s,3)
    if prior>=2**block or c>min(pos,2): return 0
    learned=[bit(prior,j) for j in range(block)]
    c=min(2,c+y)
    if pos==2:
        learned.append(int(c==2))
        packed=sum(b<<j for j,b in enumerate(learned))
        return packed if block==7 else 3*packed
    return 3*sum(b<<j for j,b in enumerate(learned))+c

def compiled(t,s,y):
    block,pos=divmod(t,3)
    q,c=divmod(s,3)
    if q>=1<<block or c>min(pos,2): return 0
    z=min(2,c+y)
    if pos==2:
        q|=int(z==2)<<block
        return q if block==7 else 3*q
    return 3*q+z

def schedule(t):
    block=t//3
    if block<6:
        j,b=divmod(block,2)
        return (b,b,b),j
    return ((0,0,1) if block==6 else (1,1,0)),0

def serialize(fn):
    pieces=[format(v,'016b') for v in (3,N,R,M,CAP,T,1,5)]
    pieces.append('0'*BITS)
    for t in range(T):
        for s in range(CAP):
            for y in (0,1): pieces.append(format(fn(t,s,y),f'0{BITS}b'))
    for s in range(CAP):
        for x in CONTEXTS: pieces.append(''.join(map(str,readout(s,x))) if s<256 else '00000')
    for t in range(T):
        x,j=schedule(t)
        pieces.append(''.join(map(str,x))+format(j,'02b'))
    stream=''.join(pieces)
    logical=len(stream)
    stream+='0'*((-logical)%8)
    return int(stream,2).to_bytes(len(stream)//8,'big'),logical

def count_enumeration():
    # Enumerate every 8-block count tuple at transformed truth zero. Noise
    # complement symmetry proves the same error-mask law for all 256 truths.
    mass=[0]*256
    for counts in product(range(4),repeat=8):
        weight=1; mask=0
        for j,c in enumerate(counts):
            weight*=comb(3,c)*4**(3-c)
            mask|=int(c>=2)<<j
        mass[mask]+=weight
    den=5**24
    assert sum(mass)==den
    h=vec=g1=gany=full=negative=0
    for mask,w in enumerate(mass):
        vals=[readout(mask,x) for x in FINAL]
        h+=w*sum(sum(v[:3]) for v in vals)
        vec+=w*sum(any(v[:3]) for v in vals)
        g1+=w*vals[0][3]
        gany+=w*any(vals[0][3:])
        full+=w*bool(mask)
        negative+=w*(sum(sum(v[:3]) for v in vals)+1-2*vals[0][0])
    e=error(3); p=2*e*(1-e)
    risks={'hamming':F(h,12*den),'vector_failure':F(vec,4*den),
           'per_gamma_error':F(g1,den),'any_gamma_failure':F(gany,den),
           'full_mechanism_failure':F(full,den),'delta_1_hamming':F(negative,12*den)}
    assert risks=={'hamming':e,'vector_failure':1-(1-e)**3,
        'per_gamma_error':p,'any_gamma_failure':1-(1-p)**2,
        'full_mechanism_failure':1-(1-e)**8,'delta_1_hamming':F(17,100)}
    return {'count_tuples':4**8,'transformed_truths_explicitly_enumerated':1,
            'other_truths':'complement symmetry; separately checked in independent_checks.py',
            'risks':risks}

def memory_check():
    reached={0}; widths=[1]; edges=0
    for t in range(T):
        nxt=set()
        for s in reached:
            for y in (0,1):
                z=modular(t,s,y)
                assert z==compiled(t,s,y) and 0<=z<CAP
                nxt.add(z); edges+=1
        reached=nxt; widths.append(len(reached))
    assert max(widths)==384 and len(reached)==256
    signatures=set()
    for q,c in product(range(128),range(3)):
        signature=[]
        for suffix in (0,1):
            s=q+(int(c+suffix>=2)<<7)
            for x in FINAL: signature.extend(readout(s,x))
        signatures.add(tuple(signature))
    assert len(signatures)==384
    # Task-only: first two baseline blocks are ignored. Six remaining blocks
    # use the iteration-2 packed counter; inject the six bits into [2..7].
    task_signatures=set()
    for q,c in product(range(32),range(3)):
        sig=[]
        for suffix in (0,1):
            s=(q+(int(c+suffix>=2)<<5))<<2
            for x in FINAL: sig.extend(readout(s,x)[:3])
        task_signatures.add(tuple(sig))
    assert len(task_signatures)==96
    return {'reachable_widths':widths,'reachable_edges_compared':edges,
        'joint_residual_signatures':len(signatures),'task_only_residual_signatures':len(task_signatures),
        'joint_peak_states':CAP,'joint_terminal_states':256,'joint_data_bits':BITS,
        'clock_bits':T.bit_length(),'task_only_peak_states':96,'task_only_terminal_states':64}

def span(rows):
    out={0}
    for r in rows: out|={s^r for s in list(out)}
    return out

def rank_checks():
    train=[1<<j for j in range(6)]
    audit=[(1<<0)|(1<<6),(1<<1)|(1<<7)]
    sizes=[]
    for mask in range(4):
        rows=train+[a for j,a in enumerate(audit) if bit(mask,j)]
        sizes.append(len(span(rows)))
        classes={tuple((beta&r).bit_count()%2 for r in rows) for beta in range(256)}
        assert len(classes)==len(span(rows))
    assert sizes==[64,128,128,256]
    # Ninth delta coordinate appears only in component 1 at final 010.
    checks=0
    for truth in range(256):
        for x in CONTEXTS:
            nominal=readout(truth,x)[:3]
            perturbed=(nominal[0]^int(x==(0,1,0)),*nominal[1:])
            assert (nominal!=perturbed)==(x==(0,1,0)); checks+=1
    return {'span_sizes_for_audit_subsets':sizes,'delta_context_checks':checks,
            'hidden_delta_unavoidable_hamming_contribution':F(1,24)}

def frontier():
    rows=[]
    for r in (1,3,5,7,9,11,13):
        e,a=error(3),error(r); p=e+a-2*e*a
        cap=128*((r+3)//2); clock=(18+2*r).bit_length()
        logical=128+(cap-1).bit_length()+(18+2*r)*cap*2*(cap-1).bit_length()+cap*8*5+(18+2*r)*5
        rows.append({'n':3,'r':r,'training_samples':18,'audit_samples':2*r,'total_samples':18+2*r,
            'hamming':(a+2*e)/3,'vector_failure':1-(1-a)*(1-e)**2,
            'known_baseline_gamma_error':a,'learned_baseline_gamma_error':p,
            'any_gamma_failure':1-(1-p)**2,'full_mechanism_failure':1-(1-e)**6*(1-a)**2,
            'joint_peak_states':cap,'joint_data_bits':(cap-1).bit_length(),'clock_bits':clock,
            'dense_rom_logical_bits':logical,'dense_rom_padded_bytes':(logical+7)//8})
    return rows

def ser(obj):
    if isinstance(obj,F): return {'fraction':str(obj),'decimal':float(obj)}
    if isinstance(obj,dict): return {str(k):ser(v) for k,v in obj.items()}
    if isinstance(obj,(tuple,list)): return [ser(v) for v in obj]
    return obj

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,required=True);args=ap.parse_args()
    start=time.perf_counter();args.output_dir.mkdir(parents=True,exist_ok=True)
    counts=count_enumeration();mem=memory_check();rank=rank_checks()
    rom,b=serialize(modular);other,b2=serialize(compiled)
    assert rom==other and b==b2==181505 and len(rom)==22689
    for name in ('modular-controller.rom','compiled-controller.rom'):(args.output_dir/name).write_bytes(rom)
    result={'status':'passed','eta':'1/5','n':3,'r':3,'training':['000','111'],
        'audits':[{'context':'001','component':1},{'context':'110','component':1}],
        'final':[''.join(map(str,x)) for x in FINAL],
        'exact_enumeration':counts,'memory':mem,'identifiability':rank,'fixed_n_3_frontier':frontier(),
        'rom':{'logical_bits':b,'padded_bytes':len(rom),'identical':True,'sha256':hashlib.sha256(rom).hexdigest(),
        'format':'8 uint16 header values (d,n,r,m,S,T,noise numerator,denominator); B-bit initial state; T*S*2 B-bit updates; S*8 5-bit readouts; T 5-bit addresses (context then 0-based component); zero padding'},
        'elapsed_seconds':time.perf_counter()-start}
    (args.output_dir/'exact-results.json').write_text(json.dumps(ser(result),indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'passed','seconds':result['elapsed_seconds'],'rom_bytes':len(rom),'count_tuples':4**8}))

if __name__=='__main__':main()
