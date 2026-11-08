from pathlib import Path
import json,hashlib,zipfile,difflib,subprocess,datetime,shutil
R=Path(__file__).resolve().parents[1];B=R.parent;PROJECT=B.parents[1]
OLD=B/'companion-manuscript-v0.2.4-2026-11-07'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def fresh(p,obj):
 assert p.resolve().is_relative_to(R.resolve())
 with p.open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.write('\n')
# Reuse the explicit frozen-edition checks, directing its only output to this new edition.
prior=B/'source-priority-audit-v024-2026-11-07/code/verify_and_package.py'
s=prior.read_text(encoding='utf-8').split('source_expected =',1)[0]
needle="A = B / 'source-priority-audit-v024-2026-11-07'"
assert s.count(needle)==1
s=s.replace(needle,"A = B / 'companion-manuscript-v0.2.5-2026-11-08' / 'verification'")
exec(compile(s,'frozen_preservation_checks','exec'),{})
for name,manifest in [('source-priority-audit-v024-2026-11-07','AUDIT-SHA256.txt'),('theorem-model-comparison-v024-2026-11-07','COMPARISON-SHA256.txt')]:
 for line in (B/name/manifest).read_text(encoding='utf-8').splitlines():
  h,rel=line.split('  ',1);assert sha(B/name/rel)==h
# Diff must reflect the final, corrected sources.
diff=[]
for p in sorted((R/'paper').glob('*')):
 if p.suffix not in ['.tex','.bib']:continue
 old=OLD/'paper'/p.name
 before=old.read_text(encoding='utf-8') if old.exists() else ''
 diff.extend(difflib.unified_diff(before.splitlines(True),p.read_text(encoding='utf-8').splitlines(True),fromfile='v024/'+p.name,tofile='v025/'+p.name))
(R/'verification/source-diff.patch').write_text(''.join(diff),encoding='utf-8')
pdf=R/'output/pdf/diagnosing-while-repairing-companion-v0.2.5.pdf'
qa=json.loads((R/'verification/pdf-qa.json').read_text())
assert qa['pages']==46 and qa['pdf_sha256']==sha(pdf) and not qa['typesetting_errors']
before=json.loads((R/'verification/pre-notation-render-hashes.json').read_text())
changed=[p.name for p in (R/'tmp/rendered').glob('page-*.png') if sha(p)!=before[p.name]]
assert changed==['page-44.png'],changed
qa.update(status='pass',visual_review='All 46 pages reviewed in eight contact sheets; new pages 40 and 44 inspected at full size. After notation correction, only page 44 pixels changed and that page was re-inspected.',changed_pages_after_final_notation=changed,benign_messages=['Inherited Fontconfig default-config notice','One underfull paragraph in the comparison appendix; visually inspected and legible'])
(R/'verification/pdf-qa.json').write_text(json.dumps(qa,indent=2)+'\n')
review='''BOUNDED RIGOR READBACK - v0.2.5, 8 November 2026
Scope: authoring-agent readback of integrated source history and theorem comparisons, theorem/proof preservation, retained model assumptions and PDF presentation. This is not a new independent simulated-expert panel or human review.
PASS: all 22 numbered mathematical statements and all 22 proof environments match frozen v0.2.4 verbatim. All 22 result labels occur in the new comparison appendix. The finite reset/port model check was rerun and passed, including six observational classes, quotient congruence, non-descending health predicate, adaptive supported-origin identification and six preset floors.
Source qualifications: recovered texts retain selected-reading and edition limitations. Four original proofs remain missing. A framework encoding, source access and generic solver do not certify result-level priority. Pure scalar/asymptotic policy claims are separated from exact minimax and constrained objectives. Decision-risk columns and origin-error rows are distinguished. Expected-cost weights remain separate from error penalties.
Findings addressed: historical source statements explicitly dated; new access scopes separated; observational quotient/restoration barrier integrated; bibliography publisher omission corrected; terminal penalty formula typeset mathematically.
No result-level mathematical defect established by this bounded readback. Full inherited numerical certificate suites and complete external proof dependencies were not rerun. Previous simulated reviews remain historical, input-specific AI artifacts.
Remaining: lawful missing originals, specific subsumption/priority checks and human area review before submission; exact D4, full constrained frontier, all-horizon optimum and applications remain separate open projects. No human authorship/venue/disclosure decision or hardware validation follows.
'''
with (R/'reviews/BOUNDED-RIGOR-READBACK.txt').open('x',encoding='utf-8') as f:f.write(review)
fresh(R/'reviews/readback-binding.json',{'pdf_sha256':sha(pdf),'paper_source_sha256':{p.name:sha(p) for p in (R/'paper').glob('*') if p.suffix in ['.tex','.bib']},'review_sha256':sha(R/'reviews/BOUNDED-RIGOR-READBACK.txt'),'scope':'Bounded authoring-agent readback; no independent/human review'})
q=subprocess.run(['git','status','--short'],cwd=PROJECT,capture_output=True,text=True)
assert q.returncode==128 and 'not a git repository' in q.stderr
fresh(R/'verification/workspace-status.json',{'git_status':q.stderr.strip(),'git_diff_stat':'unavailable: workspace is not a Git repository','comparison':'Final source-diff.patch and frozen SHA256 manifests used instead.'})
shutil.copyfile(R/'verification/build/diagnosing_while_repairing.log',R/'verification/final-tex.log')
shutil.copyfile(R/'verification/build/diagnosing_while_repairing.blg',R/'verification/final-bibtex.log')
members=[]
for p in sorted(R.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(R)
 if rel.parts[0]=='tmp' or rel.parts[:2]==('verification','build') or '__pycache__' in rel.parts:continue
 members.append((p,rel.as_posix()))
manifest=''.join(sha(p)+'  '+n+'\n' for p,n in members)
with (R/'MANUSCRIPT-SHA256.txt').open('x',encoding='utf-8') as f:f.write(manifest)
members.append((R/'MANUSCRIPT-SHA256.txt','MANUSCRIPT-SHA256.txt'))
outpdf=PROJECT/'output/pdf/diagnosing-while-repairing-companion-v0.2.5.pdf'
archive=PROJECT/'output/diagnosing-while-repairing-companion-v0.2.5-source.zip'
with outpdf.open('xb') as f:f.write(pdf.read_bytes())
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for p,n in members:z.write(p,n)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for p,n in members:assert hashlib.sha256(z.read(n)).hexdigest()==sha(p)
receipt={'status':'pass','date':'2026-11-08','version':'0.2.5','pdf':str(outpdf),'pdf_sha256':sha(outpdf),'pages':46,'archive':str(archive),'archive_sha256':sha(archive),'archive_members':len(members),'manifest_sha256':sha(R/'MANUSCRIPT-SHA256.txt'),'archive_crc_member_hashes':'pass','frozen_baseline_files_checked':5558,'v024_manifest_entries_checked':671,'preservation_mismatches':0,'all_numbered_statements_and_proofs_unchanged':22,'full_inherited_mathematical_suite_rerun':False,'new_review':'Bounded authoring-agent readback only','live_controls':'unchanged'}
with (B/'companion-v0.2.5-delivery-receipt.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2)
print(json.dumps(receipt,indent=2))
