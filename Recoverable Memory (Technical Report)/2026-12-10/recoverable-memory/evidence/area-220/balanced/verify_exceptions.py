"""Retest every new weak survivor using the uploaded all-point solver and canonical table IDs."""
from pathlib import Path
import json,subprocess,tempfile,sys
d=Path(__file__).resolve().parent
s=d/'source'
rows=[]
for i in (23,47,61,63,65,79):
    r=json.loads(subprocess.check_output([sys.executable,'-B',str(d/'native_run.py'),'five',str(i),str(i+1),'--all-points'],text=True,timeout=180))
    assert len(set(r['weak_indices']))==r['pass_count'] and not r['all_point_survivor_indices']
    rows.append(r)
js=(s/'replay-all-geometries-exceptions.js').read_text()
a=js.index("return ['012,012,034,135,236','012,013,014,025,026'].map")
b=js.index('\n})();',a)
js=js[:a]+'''const selected=JSON.parse(process.argv[2]);
return selected.map(r=>{
 const values=transforms(r.geom);
 if(values.length!==r.classes)throw Error('orbit count');
 return {geom:r.geom,receipts:r.weak_indices.map(i=>{
 const v=values[i],x=solve(r.geom,v);
 return {i,v,leaves:x.leaves,cap:x.capped,witness:x.ans,nodes:x.nodes};
 })};
});'''+js[b:]
with tempfile.TemporaryDirectory() as t:
    p=Path(t)/'retained.js';p.write_text(js)
    checks=json.loads(subprocess.check_output(['node',str(p),json.dumps(rows)],timeout=180,text=True))
cases=[x for g in checks for x in g['receipts']]
assert len(cases)==111 and all(x['leaves']==0 and not x['cap'] and x['witness'] is None for x in cases)
(d/'strong-receipts.json').write_text(json.dumps(checks,indent=2)+'\n')
print('PASS all 111 weak survivors, zero all-point leaves or caps')
