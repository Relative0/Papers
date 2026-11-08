"""Independent error-mask and ROM decoder check; does not import audit_checks.
Usage: python independent_checks.py --directory <generated artifact directory>
"""
import argparse, hashlib, json, time
from fractions import Fraction
from itertools import product
from pathlib import Path

TEST=(2,3,4,5)

def response(state,context):
    x=((context>>2)&1,(context>>1)&1,context&1)
    values=[(state>>j)&1 for j in range(8)]
    first=values[6] if context in (1,2,3) else values[7] if context in (4,5,6) else values[x[0]]
    return (first,values[2+x[1]],values[4+x[2]],values[0]^values[6],values[1]^values[7])

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--directory',type=Path,required=True);a=ap.parse_args()
    started=time.perf_counter()
    # Eight literal three-observation words give majority error mass 13/125.
    error_weight=sum(4**(3-sum(w)) for w in product((0,1),repeat=3) if sum(w)>=2)
    assert error_weight==13
    weights=[13**s.bit_count()*112**(8-s.bit_count()) for s in range(256)]
    denominator=125**8
    assert sum(weights)==denominator
    risk_rows=set()
    for truth in range(256):
        h=vector=gamma=anygamma=full=delta=0
        for mask,weight in enumerate(weights):
            prediction=truth^mask
            for x in TEST:
                actual=response(truth,x); guessed=response(prediction,x)
                errors=[u^v for u,v in zip(actual,guessed)]
                h+=weight*sum(errors[:3])
                vector+=weight*any(errors[:3])
                delta+=weight*(sum(errors[:3])+(1-2*errors[0] if x==2 else 0))
            gamma+=weight*(actual[3]^guessed[3])
            anygamma+=weight*(actual[3:]!=guessed[3:])
            full+=weight*(prediction!=truth)
        risk_rows.add((Fraction(h,12*denominator),Fraction(vector,4*denominator),
            Fraction(gamma,denominator),Fraction(anygamma,denominator),
            Fraction(full,denominator),Fraction(delta,12*denominator)))
    assert len(risk_rows)==1
    risks=next(iter(risk_rows))
    assert risks[0]==Fraction(13,125) and risks[2]==Fraction(2912,15625) and risks[5]==Fraction(17,100)
    data=(a.directory/'compiled-controller.rom').read_bytes()
    assert data==(a.directory/'modular-controller.rom').read_bytes()
    stream=''.join(format(b,'08b') for b in data); cursor=0
    def take(width):
        nonlocal cursor
        value=int(stream[cursor:cursor+width],2);cursor+=width;return value
    header=[take(16) for _ in range(8)]
    assert header==[3,3,3,8,384,24,1,5]
    assert take(9)==0
    transitions=[[[take(9) for _ in range(2)] for _ in range(384)] for _ in range(24)]
    reached={0};widths=[1];edge_count=0
    for t in range(24):
        block,position=divmod(t,3);nxt=set()
        for state in reached:
            decisions,count=divmod(state,3)
            for y in range(2):
                total=min(2,count+y)
                if position==2:
                    decisions2=decisions+((total==2)<<block)
                    expected=decisions2 if block==7 else 3*decisions2
                else:expected=3*decisions+total
                assert transitions[t][state][y]==expected
                nxt.add(expected);edge_count+=1
        reached=nxt;widths.append(len(reached))
    assert max(widths)==384 and reached==set(range(256))
    outputs_checked=0
    for state in range(384):
        for x in range(8):
            observed=tuple(take(1) for _ in range(5))
            assert observed==(response(state,x) if state<256 else (0,)*5)
            outputs_checked+=1
    for t in range(24):
        context,port=take(3),take(2);block=t//3
        expected=(7*(block%2),block//2) if block<6 else ((1,0) if block==6 else (6,0))
        assert (context,port)==expected
    assert cursor==181505 and set(stream[cursor:])=={'0'} and len(data)==22689
    # Independently enumerate residual interfaces at the last block cut.
    sigs={tuple(response(p+((c+y>=2)<<7),x) for y in (0,1) for x in TEST)
          for p in range(128) for c in range(3)}
    assert len(sigs)==384
    main_result=json.loads((a.directory/'exact-results.json').read_text(encoding='utf-8'))
    names=('hamming','vector_failure','per_gamma_error','any_gamma_failure','full_mechanism_failure','delta_1_hamming')
    for name,value in zip(names,risks):
        assert Fraction(main_result['exact_enumeration']['risks'][name]['fraction'])==value
    result={'status':'passed','independent_of_main_imports':True,'literal_words_per_block':8,
        'true_mechanisms':256,'weighted_error_masks_per_mechanism':256,'truth_mask_pairs':65536,
        'risk_invariant_across_all_truths':True,'risks':{k:str(v) for k,v in zip(names,risks)},
        'rom_reachable_edges_checked':edge_count,'rom_readouts_checked':outputs_checked,
        'residual_interface_signatures':len(sigs),'rom_logical_bits':cursor,
        'rom_sha256':hashlib.sha256(data).hexdigest(),'elapsed_seconds':time.perf_counter()-started}
    (a.directory/'independent-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
