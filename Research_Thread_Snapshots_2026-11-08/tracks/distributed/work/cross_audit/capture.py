from pathlib import Path
import sys,json,hashlib,datetime
p=Path(sys.argv[1]);a=int(sys.argv[2]) if len(sys.argv)>2 else 1;b=int(sys.argv[3]) if len(sys.argv)>3 else 1000000
raw=p.read_bytes();s=raw.decode('utf-8-sig',errors='replace');lines=s.splitlines();digest=hashlib.sha256(raw).hexdigest()
out=Path('work/cross_audit/captures');out.mkdir(parents=True,exist_ok=True)
(out/(digest+'.txt')).write_text(s,encoding='utf-8')
rec={'path':str(p.resolve()),'sha256':digest,'bytes':len(raw),'line_count':len(lines),'read_start':a,'read_end':min(b,len(lines)),'captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'snapshot':str((out/(digest+'.txt')).resolve())}
with Path('work/cross_audit/reads.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec)+'\n')
print(json.dumps(rec));print('\n'.join(f'{i}: {x}' for i,x in enumerate(lines,1) if a<=i<=b))
