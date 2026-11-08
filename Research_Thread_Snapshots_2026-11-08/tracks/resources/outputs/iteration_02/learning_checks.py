"""Exact bounded learning/transfer checks and matched finite-controller ROMs.
Python 3.10+, standard library; no network, randomness, or external writes.
"""
from fractions import Fraction as F
from itertools import product
from math import comb, ceil, log2
from pathlib import Path
import argparse, hashlib, json, time

D,N=3,3
M=2*D
T=M*N
THRESH=N//2+1
RADIX=THRESH+1
CAP=2**(M-1)*RADIX
BITS=(CAP-1).bit_length()
TEST=[x for x in product((0,1),repeat=D) if x not in ((0,)*D,(1,)*D)]

def error(n,eta=F(1,5)):
    return sum((comb(n,k)*eta**k*(1-eta)**(n-k) for k in range(n//2+1,n+1)),F())

def modular(t,s,y):
    block,pos=divmod(t,N)
    prior,c=divmod(s,RADIX)
    if prior>=2**block or c>min(pos,THRESH):return 0
    learned=[(prior>>r)&1 for r in range(block)]
    c=min(THRESH,c+y)
    if pos==N-1:
        learned.append(int(c==THRESH))
        packed=sum(b<<r for r,b in enumerate(learned))
        return packed if block==M-1 else RADIX*packed
    return RADIX*sum(b<<r for r,b in enumerate(learned))+c

def compiled(t,s,y):
    r,p=divmod(t,N)
    a=s//RADIX; c=s%RADIX
    if a>=1<<r or c>min(p,THRESH):return 0
    z=min(THRESH,c+y)
    if p+1==N:
        z=a+((z==THRESH)<<r)
        return z if r+1==M else RADIX*z
    return RADIX*a+z

def output(s,x):return tuple((s>>(2*j+x[j]))&1 for j in range(D))

def serialize(transition):
    # MSB-first, fixed widths. Header: d,n,m,S,total,noise numerator,denominator.
    stream=''.join(f'{a:016b}' for a in (D,N,M,CAP,T,1,5))
    stream+=f'{0:0{BITS}b}'
    for t in range(T):
        for s in range(CAP):
            for y in (0,1):stream+=f'{transition(t,s,y):0{BITS}b}'
    for s in range(CAP):
        for x in product((0,1),repeat=D):
            stream+=''.join(map(str,output(s,x))) if s<2**M else '0'*D
    for t in range(T):
        r=t//N;j,b=divmod(r,2)
        stream+=f'{j:0{(D-1).bit_length()}b}{b}'
    logical=len(stream)
    stream+='0'*((-len(stream))%8)
    return int(stream,2).to_bytes(len(stream)//8,'big'),logical

def literal_noise_check():
    # Separate word enumeration for theta=0. By complementation, noise-word
    # risks are identical for each of the 64 fixed response tables.
    masses=[0]*(1<<M)
    for noise_word in range(1<<T):
        mask=0
        for r in range(M):
            c=((noise_word>>(r*N))&((1<<N)-1)).bit_count()
            mask|=(c>=THRESH)<<r
        masses[mask]+=4**(T-noise_word.bit_count())
    den=5**T
    assert sum(masses)==den
    hamming=F(sum(w*s.bit_count() for s,w in enumerate(masses)),M*den)
    vector=F(sum(w*sum(any(output(s,x)) for x in TEST) for s,w in enumerate(masses)),len(TEST)*den)
    identification=F(den-masses[0],den)
    return masses,{'noise_words':1<<T,'hamming':hamming,'vector_failure':vector,'model_failure':identification}

def count_check():
    # Independent exact enumeration of count outcomes for every parameter table.
    rows=[];paths=0
    outcomes=[]
    for cs in product(range(N+1),repeat=M):
        coefficient=1
        estimate=0
        for r,c in enumerate(cs):coefficient*=comb(N,c);estimate|=(c>=THRESH)<<r
        outcomes.append((cs,coefficient,estimate))
    den=5**T
    for truth in range(1<<M):
        wrong=vector=any_wrong=total=0
        for cs,coefficient,estimate in outcomes:
            exponent=sum(c if (truth>>r)&1 else N-c for r,c in enumerate(cs))
            weight=coefficient*4**exponent
            errors=truth^estimate
            total+=weight;wrong+=weight*errors.bit_count();any_wrong+=weight*bool(errors)
            vector+=weight*sum(output(truth,x)!=output(estimate,x) for x in TEST)
            paths+=1
        assert total==den
        rows.append((F(wrong,M*den),F(vector,len(TEST)*den),F(any_wrong,den)))
    assert len(set(rows))==1
    return {'true_models':1<<M,'count_outcomes_per_model':len(outcomes),'model_count_pairs':paths,
            'all_models_equal_risk':True,'risks':rows[0]}

def memory_and_compilation():
    reachable={0};widths=[1];edges=0
    for t in range(T):
        nxt=set()
        for s in reachable:
            for y in (0,1):
                a=modular(t,s,y);b=compiled(t,s,y)
                assert a==b and 0<=a<CAP
                nxt.add(a);edges+=1
        reachable=nxt;widths.append(len(reachable))
    assert max(widths)==96 and len(reachable)==64
    # Last block, two samples read. Residual prediction functions for all
    # completed-majority vectors and all active counts must remain distinct.
    signatures=set()
    for prior,c in product(range(32),range(3)):
        signature=[]
        for suffix in (0,1):
            final=prior+((c+suffix>=2)<<5)
            for x in TEST:signature.extend(output(final,x))
        signatures.add(tuple(signature))
    assert len(signatures)==96
    return {'reachable_widths':widths,'reachable_transition_pairs_compared':edges,
            'distinct_required_residual_functions':len(signatures),
            'peak_bits':BITS,'terminal_bits':M,'standalone_clock_bits':T.bit_length()}

def finite_truth_table_checks():
    # Every coverage pattern distinguishes exactly its observed response bits.
    cases=0
    for covered in range(1<<M):
        signatures={h&covered for h in range(1<<M)}
        assert len(signatures)==2**covered.bit_count();cases+=1
    # Coupling bit is invisible in training, flips every held-out response.
    checks=0
    for h in range(1<<M):
        for x in product((0,1),repeat=D):
            base=output(h,x)
            gamma1=tuple(z^int(x in TEST) for z in base)
            assert (gamma1==base)==(x not in TEST);checks+=1
    # Averaging over all 2^18 possible held-out labels makes risk 1/2 for
    # any fixed predicted table: translation symmetry allows prediction=0.
    free_bits=len(TEST)*D
    total_ones=sum(z.bit_count() for z in range(1<<free_bits))
    assert F(total_ones,free_bits*(1<<free_bits))==F(1,2)
    return {'coverage_patterns':cases,'coupled_truth_context_cases':checks,
            'unrestricted_heldout_tables':1<<free_bits,'unrestricted_prior_risk':F(1,2)}

def ser(x):
    if isinstance(x,F):return {'fraction':str(x),'decimal':float(x)}
    if isinstance(x,dict):return {str(k):ser(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [ser(v) for v in x]
    return x

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,required=True);args=ap.parse_args()
    start=time.perf_counter();args.output_dir.mkdir(parents=True,exist_ok=True)
    mem=memory_and_compilation();masses,literal=literal_noise_check();counts=count_check()
    e=error(3)
    assert literal['hamming']==counts['risks'][0]==e
    assert literal['vector_failure']==counts['risks'][1]==1-(1-e)**D
    assert literal['model_failure']==counts['risks'][2]==1-(1-e)**M
    rom1,bits1=serialize(modular);rom2,bits2=serialize(compiled)
    assert rom1==rom2 and bits1==bits2
    (args.output_dir/'modular-controller.rom').write_bytes(rom1)
    (args.output_dir/'compiled-controller.rom').write_bytes(rom2)
    rows=[{'n':n,'scalar_training_samples':M*n,'hamming':error(n),
           'vector_failure':1-(1-error(n))**D,'model_failure':1-(1-error(n))**M} for n in (1,3,5,7,9)]
    minimum=next(n for n in range(1,102,2) if 1-(1-error(n))**M<=F(1,20))
    example_truth=(0,1,1,0,0,1)
    example_blocks=('010','111','101','000','100','011')
    example_state=0
    for t,y in enumerate(''.join(example_blocks)):example_state=compiled(t,example_state,int(y))
    assert example_state==sum(b<<r for r,b in enumerate(example_truth))==38
    example={'true_local_responses':example_truth,'observed_blocks':example_blocks,'learned_state':example_state,
             'conditional_probability_of_training_word':F(4**14,5**18),
             'heldout_predictions':{''.join(map(str,x)):output(example_state,x) for x in TEST}}
    result={'status':'passed','model':{'d':D,'response_bits':M,'n':N,'eta':'1/5','training_contexts':['000','111'],
              'heldout_contexts':[''.join(map(str,x)) for x in TEST]},
            'risk_table':rows,'literal_noise_enumeration':literal,'all_models_count_enumeration':counts,
            'worked_example':example,
            'memory':mem,'truth_table_checks':finite_truth_table_checks(),
            'rom':{'logical_bits':bits1,'padded_bytes':len(rom1),'identical':True,'sha256':hashlib.sha256(rom1).hexdigest(),
                   'format':'7 uint16 headers; initial state B bits; T*S*2 next states B bits; S*2^d readouts d bits; T port addresses (ceil(log2 d)+1) bits; zero padding'},
            'counterexamples':{'coupling_gamma_1_hamming':1-e,'coupling_fair_gamma_hamming':F(1,2),
                               'repeated_noise_hamming':F(1,5),'repeated_noise_vector_failure':1-F(4,5)**D},
            'exact_sample_threshold_for_95pct_full_model':{'minimum_odd_n':minimum,'total_samples':M*minimum,
               'failure_at_n':1-(1-error(minimum))**M,'failure_at_previous_odd_n':1-(1-error(minimum-2))**M},
            'elapsed_seconds':time.perf_counter()-start}
    (args.output_dir/'exact-results.json').write_text(json.dumps(ser(result),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(ser(result),indent=2))

if __name__=='__main__':main()
