from pathlib import Path
import hashlib,json,sys
root=Path(r"C:\Users\brian\Documents\Codex\2026-11-04\task-4")
old=root.parent/'task-2'
files=[]
for sub in ('paper','reviews','results','output'):
 for p in (old/sub).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:
   files.append(p)
manifest={str(p.relative_to(old)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
(root/'inherited_self_diagnosis_hashes.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Inherited files recorded:',len(manifest))

