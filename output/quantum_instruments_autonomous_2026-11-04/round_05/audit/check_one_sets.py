from pathlib import Path
import json,re,hashlib
p=Path(__file__).resolve().parent.parent
tex=(p/'manuscript.tex').read_text(encoding='utf-8')
expected={'g':{0,1,2,3,7,8},'h':{0,4,5,6,7,8,10,12,14,15,20,22,23,24,26,27,28,31},'f_*':{4,6,8,10,14,17,18,19,20,22,24,25,30,31}}
found={}
for name,ones in expected.items():
    m=re.search(re.escape(name+r'^{-1}(1)=\{')+r'([0-9,]+)'+re.escape(r'\}'),tex)
    assert m,name
    values={int(v) for v in m[1].split(',')}
    assert values==ones,(name,values)
    found[name]=sorted(values)
out={'status':'PASS','actual_tex_one_sets':found,'source_sha256':hashlib.sha256((p/'manuscript.tex').read_bytes()).hexdigest()}
(p/'audit/one_set_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
