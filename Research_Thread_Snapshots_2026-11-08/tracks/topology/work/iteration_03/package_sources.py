from pathlib import Path
import json,hashlib,zipfile

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs'/'iteration_03'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old1=json.loads((ROOT/'outputs/iteration_01/sources.json').read_text())
old2=json.loads((ROOT/'outputs/iteration_02/sources.json').read_text())
records={e['url']:dict(e) for e in old1['public_sources']}
for e in old2:
    if 'url' in e:records[e['url']]=dict(e)
archived=[]
with zipfile.ZipFile(OUT/'source_snapshots.zip','w',zipfile.ZIP_DEFLATED) as z:
    for e in records.values():
        path=e.get('snapshot_absolute_path',e.get('path'))
        e['current_iteration_use']='preserved earlier inspection; no new retrieval claimed'
        if e['id'] in ('thinning','signed_incidence','gradients'):
            e['current_iteration_use']='web full-text reinspection on 2026-11-04; archived bytes reused from earlier same-day snapshot'
        if path and 'sha256' in e:
            p=Path(path);assert sha(p)==e['sha256'],p
            if e['status']!='challenge_page_not_full_text':
                member=e['id']+p.suffix;e['snapshot_member']=member
                z.write(p,member);archived.append(member)
                txt=p.with_suffix('.txt')
                if txt.exists():
                    member=e['id']+'.txt';e['text_extraction_member']=member
                    e['text_extraction_sha256']=sha(txt);z.write(txt,member);archived.append(member)
    manifest={'date':'2026-11-04','public_sources':list(records.values()),
              'inherited_local_sources':old1['inherited_local_sources'],
              'snapshot_policy':'Exact reused bytes; prior files are read-only. No challenge page or failed retrieval is treated as full text.',
              'priority_limit':'Primary-source comparison is not an exhaustive novelty search or external peer review.',
              'closest_geometric_antecedent':'Contreras and Andrew R. Tawfeek, arXiv:2105.05388v2, Example4.9: Mobius strip relative to boundary has H1=Z/2.',
              'archive_members':archived}
    body=json.dumps(manifest,indent=2,ensure_ascii=False)
    z.writestr('source_manifest.json',body)
(OUT/'sources.json').write_text(body,encoding='utf-8')
# Freeze current hashes of all existing prior-output files, including manifests.
prior=[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
       for folder in ('iteration_01','iteration_02')
       for p in sorted((ROOT/'outputs'/folder).rglob('*')) if p.is_file()]
(ROOT/'work/iteration_03/prior_output_inventory.json').write_text(json.dumps(prior,indent=2),encoding='utf-8')
(OUT/'figure_source.py').write_bytes((ROOT/'work/iteration_03/build_figure.py').read_bytes())
print(json.dumps({'public_full_text_members_and_extractions':len(archived),'prior_output_files_sealed':len(prior)}))
