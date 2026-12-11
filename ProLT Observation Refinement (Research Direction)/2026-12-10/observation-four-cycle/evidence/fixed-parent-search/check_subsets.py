"""Compile the second checker and compare every survivor count through the decisive link."""
from tempfile import TemporaryDirectory
from pathlib import Path
import json,subprocess
D=Path(__file__).resolve().parent
p=json.loads((D/'inputs/endpoint-raw.json').read_text());vs=sorted(p['allowed_bits'])
rows=[(len(vs),len(p['covers'])),[sum(1<<b for b in p['allowed_bits'][v]) for v in vs]]
rows.extend([vs.index(a),vs.index(b)] for a,b in p['covers'])
rows.append([vs.index(v) for v in ('a','f0','f0_1_2','y')])
with TemporaryDirectory() as tmp:
    exe=Path(tmp)/'subsets'
    subprocess.run(['g++','-std=c++17','-O2',str(D/'check_subsets.cpp'),'-o',str(exe)],check=True,timeout=60)
    text='\n'.join(' '.join(map(str,row)) for row in rows)
    out=subprocess.run([str(exe)],input=text,text=True,capture_output=True,check=True,timeout=120)
nums=list(map(int,out.stdout.split()))
result=json.loads((D/'deletions.json').read_text())
assert nums[:-1]==[n for _,n in result['screens'][:4]]
assert nums[-2:]==[1,(1<<19)-1]
print('Independent all-subset replay:',nums)
