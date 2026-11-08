from pathlib import Path
from collections import Counter
import os,json,datetime
root=Path('C:/Users/brian/Documents/Math Latex etc/Papers for Publication')
out=Path('outputs/cross_thread_audit');out.mkdir(parents=True,exist_ok=True)
rows=[];errors=[]
def error(e): errors.append(str(e))
for base,dirs,files in os.walk(root,onerror=error):
    dirs[:]=[d for d in dirs if d not in {'.git','.aws','.codex','.agents','node_modules','venv','.venv','__pycache__'}]
    for name in files:
        if name.startswith('.env'): continue
        p=Path(base)/name
        try:
            s=p.stat();rows.append(dict(path=str(p),relative=str(p.relative_to(root)),bytes=s.st_size,modified_utc=datetime.datetime.fromtimestamp(s.st_mtime,datetime.timezone.utc).isoformat()))
        except OSError as e:error(e)
data={'snapshot_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root':str(root),'exclusions':['.git','.aws','.codex','.agents','node_modules','venv','.venv','__pycache__','.env*'],'errors':errors,'files':rows}
(out/'holdings_inventory.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'snapshot_utc':data['snapshot_utc'],'file_count':len(rows),'errors':errors,'top_folders':dict(Counter(Path(r['relative']).parts[0] for r in rows))},indent=2))
for folder in sorted(set(Path(r['relative']).parts[0] for r in rows)):
    docs=[r['relative'] for r in rows if Path(r['relative']).parts[0]==folder and Path(r['relative']).suffix.lower() in {'.tex','.md','.txt','.pdf'} and not any(x in r['relative'].lower() for x in ['vendor','cache','runtime','font','node_module'])]
    print(folder+': '+str(len(docs))+' text/PDF candidates')
    print('\n'.join(docs[:7]))
