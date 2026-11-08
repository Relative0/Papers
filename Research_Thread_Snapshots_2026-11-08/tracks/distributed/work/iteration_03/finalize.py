from pathlib import Path
import hashlib, json, shutil

root=Path(__file__).resolve().parents[2]
out=root/'outputs'/'iteration_03'
work=root/'work'/'iteration_03'
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
baseline=json.loads((work/'preserved.json').read_text(encoding='utf-8-sig'))
for item in baseline:
    assert digest(item['path'])==item['sha256'], item['path']
inherited=json.loads((root/'work/iteration_01/inherited-inputs.json').read_text(encoding='utf-8-sig'))
for item in inherited:
    assert digest(item['file'])==item['sha256'], item['file']
for src,dst in [('skeptical_review.txt','ai_review.txt'),('check_instance.py','independent_checks.py'),('independent_results.json','independent_results.json')]:
    shutil.copyfile(work/'review'/src,out/dst)
review=(out/'ai_review.txt').read_text(encoding='utf-8')
review+='\nFINAL REPORT RECONCILIATION BY PRIMARY AGENT\nAll seven listed qualifications are explicit in report.txt sections 3-9. The original review is preserved above. The independent script is delivered as independent_checks.py; its original work copy is unchanged.\n'
(out/'ai_review.txt').write_text(review,encoding='utf-8')
sources=[
 ('S1','MIND: Five Finite Constructions','https://www.b-theory.com/manuscripts/mind-five-finite-constructions-r1-2026-10-05.pdf',1,'M4, pages 6-7; primary manuscript'),
 ('S2','Harary, On the number of bi-colored graphs','https://msp.org/pjm/1958/8-4/pjm-v8-n4-p11-p.pdf',1,'Section 6, page 754; signed-graph balance'),
 ('S3','Dechter, Meiri, Pearl, Temporal constraint networks','https://ftp.cs.ucla.edu/pub/stat_ser/r113-L-reprint.pdf',2,'Sections 2-3; primary reprint'),
 ('S4','Petcu, Faltings, DPOP','https://www.eecis.udel.edu/~decker/courses/886f06/pubs/DPOP.pdf',2,'Sections 3-5; message size and elimination'),
 ('S5','Cairo, Rizzi, Dynamic Controllability Made Simple','https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2017.8',2,'Section 2; controllability quantifiers'),
 ('S6','Golovin, Krause, Ray, Near-Optimal Bayesian Active Learning with Noisy Observations','https://www.cs.cmu.edu/~dgolovin/papers/nips10.pdf',3,'Primary full text sections 2-3; ECD, inspected through web reader and independent reviewer'),
 ('S7','Javdani et al., Near Optimal Bayesian Active Learning for Decision Making','https://proceedings.mlr.press/v33/javdani14.html',3,'Publisher record and primary PDF formulation reviewed; DRD includes ECD'),
 ('S8','Robinson, Sheaves are the canonical data structure for sensor integration','https://arxiv.org/html/1603.01446',1,'Section 5.2 before Example 30; acquisition-time inconsistency antecedent')]
data={'iteration':3,'status':'three requested iterations complete; no fourth begun','access_date':'2026-11-04','timezone':'Asia/Bangkok',
 'primary_sources':[dict(id=i,title=t,url=u,read_in_iteration=n,scope=s,status='reused preserved prior reading' if n<3 else 'web text inspected; not locally downloaded') for i,t,u,n,s in sources],
 'additional_primary_urls':{'S6':['https://arxiv.org/abs/1010.3091','https://papers.nips.cc/paper_files/paper/2010/file/1e6e0a04d20f50967c64dac2d639a577-Paper.pdf'],'S7':['https://proceedings.mlr.press/v33/javdani14.pdf']},
 'preservation':{'prior_iteration_files_verified':len(baseline),'original_inherited_inputs_verified':len(inherited),'algorithm':'SHA-256','all_match':True,'prior_iteration_baseline':baseline,'inherited_inputs':inherited},
 'verification':{'main_pair_cover_cases':4096,'main_decision_tree_cases':1020,'history_paths':8,'adaptive_schedules':8,'independent_worlds':8,'independent_port_subsets':16,'independent_cross_label_pairs':16,'review':'AI review, not external peer review'},
 'artifact_sha256':{p.name:digest(p) for p in out.iterdir() if p.is_file() and p.name!='sources.json'}}
(out/'sources.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'prior_files_verified':len(baseline),'inherited_inputs_verified':len(inherited),'outputs':sorted(p.name for p in out.iterdir())},indent=2))
