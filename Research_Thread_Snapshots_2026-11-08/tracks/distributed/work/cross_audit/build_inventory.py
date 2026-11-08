import json, hashlib, re, collections, datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/cross_thread_audit'
WORK=ROOT/'work/cross_audit'
BASE=ROOT.parent
HOLD=Path('C:/Users/brian/Documents/Math Latex etc/Papers for Publication')
NOW=datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(name,obj):
    (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def bind(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),modified_utc=datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat())
def evidence(p,pattern=None):
    x=bind(p); lines=Path(p).read_text(encoding='utf-8-sig',errors='replace').splitlines()
    x['line_count']=len(lines)
    if pattern:
        matches=[i for i,s in enumerate(lines) if re.search(pattern,s,re.I)]
        x['passages']=[dict(start_line=max(0,i-1)+1,end_line=min(len(lines),i+4),text='\n'.join(lines[max(0,i-1):i+4])) for i in matches[:5]]
    return x
ledger=json.loads((BASE/'task-4/iteration_ledger.json').read_text(encoding='utf-8-sig'))
areas=[]
for a in ledger['areas']:
    reports=[]
    for n in (1,2,3):
        d=BASE/('b-theory-'+a['key'])/'outputs'/f'iteration_{n:02d}'
        p=d/'report.txt'
        if p.exists():
            reports.append(dict(iteration=n,report=evidence(p,r'MAIN RESULT|THEOREM|not establish|outside scope|left open|future problem'),check_records=[bind(x) for x in sorted(d.glob('*.json')) if any(k in x.name.lower() for k in ('verif','check','result','certificate'))],review_records=[bind(x) for x in sorted(d.glob('*review*')) if x.is_file()]))
    areas.append(dict(area=a['key'],thread_id=a['threadId'],source_scope=a['scope'],reports=reports,review_status='Internal AI review and recorded checks; no new solver run or external peer review in this audit',reading_scope='Selected substantive proofs, model contracts, conclusions and recorded checks, with final consolidation; not line-by-line independent proof certification'))
sources=[
 ('MIND',ROOT/'work/iteration_01/sources/mind.txt',r'phenomenal|predictive closure|self-related'),
 ('coordinator_errata',BASE/'task-4/COORDINATOR_ERRATA.txt',r'irrational|withdraw|illegal'),
 ('prior_audit',ROOT/'outputs/being_becoming_audit_2026-11-06.txt',r'Missing bridge|metaphysics'),
 ('factorization_note',HOLD/'The MIND/01_Papers/03 Structured Boolean Factorization (Research Note)/Current_Manuscript/THEOREM_NOTE_DRAFT.tex',r'Exposure optimum|No universal|abstract'),
 ('factorization_phase5b',HOLD/'The MIND/01_Papers/03 Structured Boolean Factorization (Research Note)/Current_Research_Status/PHASE5B_MASTER_REPORT.md',r'2.212|ALGORITHMIC NO-GO|prime-aligned|novelty'),
 ('observable_queries',HOLD/'Observable Answers_Executable Queries/round_06/READING_COPY.txt',r'no claim of|calibration|three contracts'),
 ('evolution_round8',HOLD/'CM-LM Publication Program - Reviews and Registers/evolutionary_autonomous_2026-11-04/round_08/manuscript.tex',r'abstract|margin|outside'),
 ('evolution_path1',HOLD/'research_roadmaps/evolutionary_path1_proof_2026-11-05/PROOF_AND_ASSESSMENT.txt',r'5/2|counterexample|freez'),
 ('evolution_revision',HOLD/'research_roadmaps/evolutionary_path1_proof_2026-11-05/revision_02/RESOLUTION.txt',r'review|check'),
]
COMP=Path('C:/Users/brian/Documents/B-Theory/research/causal-self-diagnosis/companion-manuscript-v0.1-2026-11-06')
for name in ['README.txt','paper/04_noisy_bridge.tex','paper/06_discussion.tex','verification/final-verification.json','verification/reproduction.json','support/provenance/provenance-inventory.json']:
    p=COMP/name
    if p.exists(): sources.append(('companion_'+Path(name).stem,p,r'calibrat|imperfect|PASS|passed|limit|0.145184|\.145184'))
supp=[]
for key,p,pat in sources:
    if p.exists(): supp.append(dict(id=key,**evidence(p,pat)))
threads=[]
for p in sorted((WORK/'threads').glob('*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    threads.append(dict(snapshot=bind(p),thread=d.get('thread'),page=d.get('page')))
dump('evidence_inventory.json',dict(snapshot_utc=NOW,scope='Claim/evidence audit; supported means within stated model, not empirical or historical-priority certification',areas=areas,supplementary_sources=supp,thread_snapshots=threads,read_receipts=[json.loads(s) for s in (WORK/'reads.jsonl').read_text().splitlines()],limitations=['Holdings inventory enumerates metadata, not full reading of 40,603 files','Latest compact thread pages are not complete conversation transcripts; original and novelty threads have older pages outstanding','Read-only results inspection; original mathematical experiments not rerun']))
# Complete holdings catalogue, honest about content depth.
inv=json.loads((OUT/'holdings_inventory.json').read_text(encoding='utf-8'))
groups=collections.defaultdict(list)
for f in inv['files']: groups[f['relative'].split('\\')[0]].append(f)
cat=[]
for group,files in sorted(groups.items()):
    texts=[f for f in files if Path(f['path']).suffix.lower() in ('.tex','.md','.txt','.html','.pdf')]
    examples=sorted(texts,key=lambda x:(len(Path(x['relative']).parts),x['relative']))[:6]
    cat.append(dict(root_group=group,file_count=len(files),text_document_count=len(texts),representative_paths=[x['path'] for x in examples],content_scope='Selected substantive documents indexed separately where relevant; otherwise metadata only. Folder/archive duplicates are not counted as independent results.'))
dump('holdings_catalogue.json',dict(snapshot_utc=inv['snapshot_utc'],file_count=len(inv['files']),enumeration_errors=inv['errors'],groups=cat))
# Reconcile programme, local gates and the frozen private collection snapshot.
PROD=BASE/'task/video-production-20261105'
rp=BASE/'task/roadmap-v2-package/roadmap.json'; roadmap=json.loads(rp.read_text(encoding='utf-8-sig'))
pp=PROD/'PROGRESS-v3.32-successor.json'; progress=json.loads(pp.read_text(encoding='utf-8-sig'))
videos=[]
for series in roadmap['series']:
    for ep in series['episodes']:
        v=dict(ep,series=series['id']); f=progress.get('films',{}).get(ep['id'])
        v['local_status']=f or 'Planned; no completed review edition recorded in frozen progress ledger'
        if f and f.get('quality_gate') and f.get('final_video'):
            folder=PROD/ep['id']; gp=PROD/f['quality_gate']; g=json.loads(gp.read_text(encoding='utf-8-sig'))
            v['gate']=bind(gp); v['gate_matches_ledger']=v['gate']['sha256']==f.get('quality_gate_sha256')
            v['gate_review_type']=g.get('review_type'); v['gate_status']=g.get('status')
            vp=PROD/f['final_video']; v['video_exists']=vp.is_file(); v['video_bytes']=vp.stat().st_size if vp.exists() else None
            v['video_hash_note']='Media existence/size checked; full AV playback and media byte hash not rechecked by this audit'
            lp=folder/'SCRIPT_LOCK.json'
            if lp.exists():
                lock=json.loads(lp.read_text(encoding='utf-8-sig')); v['script_lock']=bind(lp)
                v['locked_file_checks']=[]
                for item in lock.get('files',[]):
                    if isinstance(item,dict) and item.get('path') and item.get('sha256'):
                        q=folder/item['path']
                        v['locked_file_checks'].append(dict(path=str(q),exists=q.exists(),matches=q.exists() and bind(q)['sha256']==item['sha256']))
                for key in ['current_script','current_transcript','current_claim_register','technical_companion']:
                    if isinstance(lock.get(key),str) and (folder/lock[key]).is_file(): v[key]=bind(folder/lock[key])
            briefs=sorted(folder.glob('SOURCE_BRIEF*.json'),key=lambda x:x.stat().st_mtime)
            if briefs:
                brief=json.loads(briefs[-1].read_text(encoding='utf-8-sig')); v['source_brief']=dict(binding=bind(briefs[-1]),content=brief)
        videos.append(v)
dump('video_inventory.json',dict(snapshot_utc=NOW,roadmap=bind(rp),progress=bind(pp),progress_recorded_utc=progress['recorded_utc'],programme_count=len(videos),local_completed_count=progress['completed_review_editions'],private_collection=dict(snapshot=bind(WORK/'video_collection_snapshot.json'),completed_count=16,scope='Read-back snapshot of private collection; distinct from later local completion ledger; not public publication'),episodes=videos,limits='Coverage/record audit, not new audiovisual or pedagogical validation. Active production can change after snapshot.'))
print(json.dumps(dict(areas=len(areas),reports=sum(len(a['reports']) for a in areas),supplementary=len(supp),holdings=len(inv['files']),groups=len(cat),videos=len(videos),local_complete=progress['completed_review_editions'],gate_mismatches=[v['id'] for v in videos if v.get('gate_matches_ledger') is False],locked_file_mismatches=[x['path'] for v in videos for x in v.get('locked_file_checks',[]) if not x['matches']]),indent=2))
