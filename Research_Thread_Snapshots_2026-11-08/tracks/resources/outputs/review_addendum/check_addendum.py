"""Read-only exact checks for the review addendum. Python 3.10+, standard library.
Prints JSON; no file writes, network, random sampling, or main-checker imports.
"""
from pathlib import Path
from fractions import Fraction as F
from math import comb
import hashlib, json

ROOT=Path(__file__).resolve().parents[2]
ORIGINAL=ROOT/'outputs/iteration_03'

def error(n):
    return sum((F(comb(n,k)*4**(n-k),5**n) for k in range(n//2+1,n+1)),F())

def record(value):
    return {'fraction':str(value),'decimal':float(value)}

def allocation_check():
    rows=[]
    for n,r in ((3,13),(5,7)):
        en,er=error(n),error(r);total=6*n+2*r
        capacity=max(32*((n+3)//2),128*((r+3)//2))
        widths=[]
        for t in range(total+1):
            remaining=t;width=1
            for size in [n]*6+[r]*2:
                consumed=min(size,max(0,remaining));remaining-=size
                suffix=size-consumed;threshold=size//2+1
                functions={tuple(int(c+u>=threshold) for u in range(suffix+1))
                           for c in range(consumed+1)}
                width*=len(functions)
            widths.append(width)
        assert max(widths)==capacity and widths[-1]==256
        bits=(capacity-1).bit_length()
        logical=128+bits+2*total*capacity*bits+40*capacity+5*total
        rows.append({'n':n,'r':r,'samples':total,
                     'hamming':record((er+2*en)/3),
                     'gamma_error':record(en+er-2*en*er),
                     'full_failure':record(1-(1-en)**6*(1-er)**2),
                     'peak_states':capacity,'data_bits':bits,
                     'clock_bits':total.bit_length(),'dense_rom_bytes':(logical+7)//8,
                     'all_cut_widths':widths})
    for key in ('hamming','gamma_error','full_failure'):
        assert F(rows[1][key]['fraction'])<F(rows[0][key]['fraction'])
    assert rows[0]['dense_rom_bytes']==117805 and rows[1]['dense_rom_bytes']==73645
    return rows

def response(beta,x):
    theta=[(beta>>i)&1 for i in range(6)]
    ga=(beta>>6)&1;gb=(beta>>7)&1
    first=theta[(x>>2)&1]
    if x in (1,2,3):first^=ga
    if x in (4,5,6):first^=gb
    return first,theta[2+((x>>1)&1)],theta[4+(x&1)]

def rom_and_robustness_check():
    data=(ORIGINAL/'compiled-controller.rom').read_bytes()
    assert data==(ORIGINAL/'modular-controller.rom').read_bytes()
    stream=''.join(format(v,'08b') for v in data);position=0
    def take(n):
        nonlocal position
        value=int(stream[position:position+n],2);position+=n;return value
    assert [take(16) for _ in range(8)]==[3,3,3,8,384,24,1,5]
    initial=take(9)
    updates=[[[take(9) for y in range(2)] for s in range(384)] for t in range(24)]
    reads=[[tuple(take(1) for _ in range(5)) for x in range(8)] for s in range(384)]
    ports=[(take(3),take(2)) for _ in range(24)]
    assert position==181505 and set(stream[position:])=={'0'}
    edge_count=0;risks={0:set(),1:set()};den=5**24
    for beta in range(256):
        masses={initial:1}
        for t,(x,j) in enumerate(ports):
            truth=response(beta,x)[j];nxt={}
            for state,weight in masses.items():
                for y in (0,1):
                    target=updates[t][state][y]
                    nxt[target]=nxt.get(target,0)+weight*(4 if y==truth else 1)
                    edge_count+=1
            masses=nxt
        assert sum(masses.values())==den
        for delta in (0,1):
            nominal=robust_twice=0
            for state,weight in masses.items():
                for x in (2,3,4,5):
                    truth=list(response(beta,x))
                    truth[0]^=int(x==2)*delta
                    errors=[a^b for a,b in zip(reads[state][x][:3],truth)]
                    nominal+=weight*sum(errors)
                    # Exact average over the two equiprobable fair-coin outputs.
                    robust_twice+=weight*(2*sum(errors)+(1-2*errors[0] if x==2 else 0))
            risks[delta].add((F(nominal,12*den),F(robust_twice,24*den)))
    assert risks[0]=={(F(13,125),F(137,1000))}
    assert risks[1]=={(F(17,100),F(137,1000))}
    assert (8*error(3)+3*error(3)+F(1,2))/12==F(137,1000)
    return {'original_mechanisms':256,'enlarged_mechanisms':512,
            'weighted_transition_checks':edge_count,
            'nominal_delta_0':record(F(13,125)),'nominal_delta_1':record(F(17,100)),
            'randomized_minimax':record(F(137,1000)),
            'method':'Exact weighted ROM propagation in original theta,gamma coordinates; fair-coin outputs averaged exactly.'}

def main():
    manifest=json.loads((ORIGINAL/'deliverable-manifest.json').read_text(encoding='utf-8'))
    for entry in manifest['files']:
        assert hashlib.sha256((ORIGINAL/entry['file']).read_bytes()).hexdigest()==entry['sha256']
    result={'status':'passed','original_manifest_files_verified':len(manifest['files']),
            'allocation_comparison':allocation_check(),'robustness':rom_and_robustness_check()}
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
