from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[2]/'outputs'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
preserved=[]
for n in (1,2):
    folder=root/f'iteration_{n:02d}'
    manifest=read(folder/'evidence_manifest.json')
    for item in manifest['files']:
        p=folder/item.get('path',item.get('name'))
        assert sha(p)==item['sha256']
        preserved.append(str(p))
inherited=read(root/'iteration_01'/'sources'/'source_registry.json')['local_inherited_reads']
for item in inherited:assert sha(Path(item['path']))==item['sha256']
folder=root/'iteration_03'
result=read(folder/'checks.json')
assert result['status']=='PASS' and result['script_sha256']==sha(folder/'checks.py')
assert result['extended_instance']['online_minimum_total_probes']==1
report=(folder/'report.txt').read_text(encoding='utf-8')
assert 'K2,2' in report and 'infinity' in report and 'https://' in report
files=[p for p in folder.iterdir() if p.is_file() and p.name!='evidence_manifest.json']
data={'status':'PASS','iteration':3,'date':'2026-11-04','timezone':'Asia/Bangkok',
      'earlier_manifest_files_preserved':len(preserved),'original_source_hashes_preserved':len(inherited),
      'report_word_count':len(report.split()),'final_script_hash_matches':True,
      'files':[{'name':p.name,'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)],
      'git_commands':'none','review':'Fresh independent AI adversarial review; not peer review.'}
with (folder/'evidence_manifest.json').open('x',encoding='utf-8') as f:
    json.dump(data,f,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in data.items() if k!='files'},indent=2))
