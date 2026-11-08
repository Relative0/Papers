from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work' / 'iteration_01'
OUT = ROOT / 'outputs' / 'iteration_01'
BASE = Path(r'C:\Users\brian\Documents\Codex\2026-11-04')
inventory = json.loads((WORK / 'source_inventory.json').read_text(encoding='utf-8'))
inherited_inventory_path = BASE / 'task-4' / 'source' / 'bundle' / 'source-inventory.json'
inherited_inventory = json.loads(inherited_inventory_path.read_text(encoding='utf-8-sig'))
inherited_by_url = {row['url']:row for row in inherited_inventory}
for row in inventory:
    if row['url'] in inherited_by_url and 'sha256' in row:
        row['inherited_sha256'] = inherited_by_url[row['url']]['sha256']
        row['matches_inherited_snapshot'] = row['sha256'] == row['inherited_sha256']
        assert row['matches_inherited_snapshot']
    if 'file' in row:
        row['snapshot_absolute_path'] = str(WORK / row['file'])
    row['status'] = ('retrieval_failed_not_used' if 'error' in row else
                     'challenge_page_not_full_text' if row['id']=='blackwell_primary' else
                     'archived_primary_full_text')

web_only = [
    {'id':'de_oliveira','url':'https://henriquedeoliveira.com/wp-content/uploads/2020/12/blackwells-informativeness-theorem-using-diagrams.pdf',
     'status':'primary_author_copy_inspected_via_web_text','sections':'Theorem 1, Sections 1-4; dynamic comparison context in Section 5'},
    {'id':'hyafil_rivest','url':'https://people.csail.mit.edu/rivest/pubs/HR76.pdf',
     'status':'primary_author_copy_inspected_via_web_search_text','sections':'Introduction and binary-test/cost definitions'},
]
for row in web_only:
    row['access_date'] = '2026-11-04'

paths = [
    BASE/'task-4'/'source'/'b-theory-self-awareness-review.html',
    BASE/'task-4'/'source'/'report.txt',
    inherited_inventory_path,
    BASE/'task-4'/'source'/'bundle'/'mathematical-checks.json',
    BASE/'task-2'/'paper'/'01_foundations.tex',
    BASE/'task-2'/'paper'/'02_cumulative.tex',
]
local = [{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'access':'read_only'} for p in paths]
manifest = {'research_date':'2026-11-04','generated_utc':datetime.now(timezone.utc).isoformat(),
            'public_sources':inventory+web_only,'inherited_local_sources':local,
            'source_bundle_contents':'Public full-text HTML snapshots and their text extractions; fetch script and original retrieval inventory. Challenge pages and failed sources excluded.',
            'limitations':'No exhaustive novelty search. Blackwell 1953 publisher full text unavailable; use the inspected primary de Oliveira proof. No source PDFs downloaded or compiled.'}
(OUT/'sources.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
with zipfile.ZipFile(OUT/'source_snapshots.zip','w',compression=zipfile.ZIP_DEFLATED) as bundle:
    for row in inventory:
        if row['status'] != 'archived_primary_full_text':
            continue
        p = WORK / row['file']
        bundle.write(p,arcname='sources/'+p.name)
        txt = p.with_suffix('.txt')
        if txt.exists():
            bundle.write(txt,arcname='sources/'+txt.name)
    for name in ('fetch_sources.py','source_inventory.json'):
        bundle.write(WORK/name,arcname=name)

files = [{'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
         for p in sorted(OUT.iterdir()) if p.is_file() and p.name != 'deliverables.json']
(OUT/'deliverables.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
print(json.dumps({'matched_inherited_manuscripts':sum(bool(row.get('matches_inherited_snapshot')) for row in inventory),
                  'output_files':files,'report_words':len((OUT/'report.txt').read_text(encoding='utf-8').split())},indent=2))
