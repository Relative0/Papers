"""Independent decoder/evaluator of the serialized finite-state learner."""
from pathlib import Path
import argparse,json,hashlib

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--directory',type=Path,required=True);args=ap.parse_args()
    data=(args.directory/'compiled-controller.rom').read_bytes()
    assert data==(args.directory/'modular-controller.rom').read_bytes()
    bits=''.join(f'{b:08b}' for b in data);position=0
    def take(n):
        nonlocal position
        result=int(bits[position:position+n],2);position+=n;return result
    d,n,m,s,t,num,den=[take(16) for _ in range(7)]
    width=(s-1).bit_length();initial=take(width)
    maps=[[[take(width) for _ in range(2)] for _ in range(s)] for _ in range(t)]
    outputs=[[take(d) for _ in range(1<<d)] for _ in range(s)]
    schedule=[(take((d-1).bit_length()),take(1)) for _ in range(t)]
    assert (d,n,m,s,t,num,den,initial)==(3,3,6,96,18,1,5,0)
    assert all(j==(i//n)//2 and b==(i//n)%2 for i,(j,b) in enumerate(schedule))
    assert set(bits[position:])<= {'0'}
    frontier=[initial]
    for update in maps:frontier=[update[z][y] for z in frontier for y in range(2)]
    for word,state in enumerate(frontier):
        expected=sum(int(((word>>(t-n*(r+1)))&((1<<n)-1)).bit_count()>n//2)<<r for r in range(m))
        assert state==expected
    for state in range(64):
        for x in range(8):
            expected=0
            for j in range(3):expected=(expected<<1)|((state>>(2*j+((x>>(2-j))&1)))&1)
            assert outputs[state][x]==expected
    result={'status':'passed','serialized_observation_words':len(frontier),'terminal_readouts_checked':64*8,
            'clock_schedule_entries_checked':len(schedule),'logical_rom_bits':position,'rom_bytes':len(data),
            'sha256':hashlib.sha256(data).hexdigest(),'method':'Independent bitstream decode and all-word evaluation; no imports from learner generator'}
    (args.directory/'rom-checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
