from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'work/iteration_02'
OUT=ROOT/'outputs/iteration_02'
OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
preserved=json.loads((WORK/'preserved-inputs-before.json').read_text(encoding='utf-8'))
for row in preserved:
    row['sha256_after']=sha(Path(row['path']))
    row['unchanged']=row['sha256_after']==row['sha256']
    assert row['unchanged']
for name in ('learning_checks.py','check_rom.py'):shutil.copyfile(WORK/name,OUT/name)
for name in ('exact-results.json','rom-checks.json','modular-controller.rom','compiled-controller.rom'):
    shutil.copyfile(WORK/'results'/name,OUT/name)
rows=json.loads((WORK/'sources/acquisition-ledger.json').read_text(encoding='utf-8'))
depth={
'wiedemer2023':'Primary full HTML; closely read Sections 3.2-3.3, Theorem 1 A1-A4 and discussion of initial point/known composition. Not a full independent proof audit.',
'schug2024':'Primary 53-page PDF retrieved/extracted. Closely read Sections 2-3 pp3-6, informal Theorems1-2, discussion. Distinguish finite task count from finite observations per task. Not full appendix audit.',
'rojas2018':'Primary 34-page PDF retrieved/extracted. Closely read Section2 A1/A1prime/A2 pp5-7 and adversarial Theorem1. Not full proof audit.',
'parascandolo2018':'Primary proceedings abstract and metadata only.',
'berg2020':'Primary full HTML model and related work inspected for state/clock/randomization distinctions; continuity with iteration1.',
'btheory-hierarchy':'Actual manuscript; observation quotient and information/symmetry sections inspected with iteration1 context.',
'btheory-factorization':'Project summary only; full theorem note not obtained or audited.',
}
previous={r['name']:r for r in json.loads((ROOT/'outputs/iteration_01/acquisition-ledger.json').read_text(encoding='utf-8'))}
continuity=[]
for row in rows:
    assert row['status']==200
    row['reading_depth']=depth[row['name']]
    row['evidence_directory']=str(WORK/'sources')
    if row['name'] in previous:
        match=row['sha256']==previous[row['name']]['sha256'];assert match
        continuity.append({'name':row['name'],'sha256':row['sha256'],'matches_iteration01':match})
(OUT/'acquisition-ledger.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
provenance={'iteration':2,'date':'2026-11-04','timezone':'Asia/Bangkok','preserved_inputs':preserved,
            'btheory_continuity':continuity,'git_commands':'none, explicitly prohibited',
            'checks':'exact learning calculations, all-model count enumeration, independent ROM evaluator, fresh AI review passed',
            'review_status':'AI review; no external peer review','next_iteration_started':False}
(OUT/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
manifest=[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='deliverable-manifest.json']
(OUT/'deliverable-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'passed','files':len(manifest)+1,'preserved_inputs_verified':len(preserved),'source_downloads':len(rows),'output':str(OUT)},indent=2))
