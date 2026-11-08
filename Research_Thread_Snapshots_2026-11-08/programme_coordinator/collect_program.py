from pathlib import Path
import json
root=Path(__file__).resolve().parent
rows=[]
for area in json.loads((root/'scope_map.json').read_text(encoding='utf-8'))['areas']:
 base=root.parent/('b-theory-'+area['key'])
 fs=[p for p in base.rglob('*') if p.is_file() and not any(x in p.parts for x in ('__pycache__','sources','node_modules','.git'))]
 rows.append({'area':area['key'],'files':[{'path':str(p),'bytes':p.stat().st_size} for p in fs]})
(root/'artifact_inventory.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
for r in rows:
 print(r['area']+': '+', '.join(Path(p['path']).name+' ('+str(p['bytes'])+')' for p in r['files'] if Path(p['path']).suffix in ('.txt','.html','.md') and Path(p['path']).name not in ('AGENTS.md',)))

