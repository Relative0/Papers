from pathlib import Path
import hashlib,json,zipfile,subprocess,datetime
ROOT=Path(r'C:\Users\brian\Documents\B-Theory')
B=ROOT/'research/causal-self-diagnosis'
A=B/'original-source-review-v025-2026-11-08'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def save(name,data):
 p=A/name
 assert p.resolve().is_relative_to(A.resolve())
 with p.open('x',encoding='utf-8') as f:json.dump(data,f,indent=2);f.write('\n')
prior=B/'source-priority-audit-v024-2026-11-07/code/verify_and_package.py'
s=prior.read_text(encoding='utf-8').split('source_expected =',1)[0]
needle="A = B / 'source-priority-audit-v024-2026-11-07'"
assert s.count(needle)==1
s=s.replace(needle,"A = B / 'original-source-review-v025-2026-11-08'")
exec(compile(s,'inherited_frozen_preservation_check','exec'),{})
edition=B/'companion-manuscript-v0.2.5-2026-11-08'
m=edition/'MANUSCRIPT-SHA256.txt'
assert sha(m)=='078b84755b96c1117686366ce6ac845b0a1bc0b344aee2dcf9751bf95a39f92e'
members=[]
for line in m.read_text(encoding='utf-8').splitlines():
 h,rel=line.split('  ',1);p=edition/rel
 assert p.resolve().is_relative_to(edition.resolve())
 assert sha(p)==h,rel
 members.append(rel)
assert len(members)==666
outputs=[
 (ROOT/'output/pdf/diagnosing-while-repairing-companion-v0.2.5.pdf','a341324cf2d5b607216875f85d350de91b3f9a1bf701f018deb112827bd6e161'),
 (ROOT/'output/diagnosing-while-repairing-companion-v0.2.5-source.zip','731d4f75b905def8330b3baf562c695f145e6978a1374be7dd9645b441603281')]
for p,h in outputs:assert sha(p)==h,p
old_audits=[]
for directory,manifest in [('source-priority-audit-v024-2026-11-07','AUDIT-SHA256.txt'),('theorem-model-comparison-v024-2026-11-07','COMPARISON-SHA256.txt')]:
 count=0
 for line in (B/directory/manifest).read_text(encoding='utf-8').splitlines():
  h,rel=line.split('  ',1);p=B/directory/rel
  assert p.resolve().is_relative_to((B/directory).resolve()) and sha(p)==h,rel
  count+=1
 old_audits.append({'directory':directory,'listed_files_checked':count})
# Identify exact local comparator inputs without distributing their contents.
comparators=[
 ('hierons-turker2014-submitted.pdf','d5eb877e065e9c9d15257132cd6fce8360904e0d7da93852b18b79fea2416d1b'),
 ('yenigun2018-ispras.pdf','83e17a0e692bb9b5814a9ab1ff1d0007b2ff4c1a4ac0e5c488b10cbfea741d92')]
for n,h in comparators:assert sha(B/'source-priority-audit-v024-2026-11-07/read-copies'/n)==h
report=(A/'ORIGINAL-SOURCE-REVIEW.txt').read_text(encoding='utf-8')
assert '\ufffd' not in report
ledger=json.loads((A/'source-access-ledger.json').read_text(encoding='utf-8'))
assert len(ledger['targets'])==8
assert {r['id'] for r in ledger['targets']}=={'B53','G96','PL05','T17','LY94','LY96','K05','TUY16'}
q=subprocess.run(['git','status','--short'],cwd=ROOT,capture_output=True,text=True)
assert q.returncode==128 and 'not a git repository' in q.stderr
save('verification.json',{'status':'pass','date':'2026-11-08','recorded_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'frozen_baseline_paths_checked':5558,'v024_manifest_entries_checked':671,'v025_manifest_entries_checked':len(members),
 'v025_global_PDF_and_archive_hashes':'pass','prior_audit_manifests':old_audits,'comparator_PDF_sha256':dict(comparators),
 'preservation_mismatches':0,'live_controls':'unchanged','source_gap_targets':8,
 'access_gain':'LY96 selected author-uploaded manuscript web text; publisher-final proof/edition equivalence not certified',
 'new_original_PDF_downloads':0,'central_four_original_proof_gaps_closed':0,
 'mathematical_certificate_suite_rerun':False,'new_manuscript_or_PDF_build':False,
 'git_status':q.stderr.strip(),'git_diff_stat':'unavailable: not a Git repository',
 'distribution':'Own report, short source/access records, scope and verification only; no copyrighted full texts'})
include=['ORIGINAL-SOURCE-REVIEW.txt','source-access-ledger.json','source-reading-scope.json','priority-decisions.json','preservation-check.json','verification.json','verify_and_package.py']
hashes={n:sha(A/n) for n in include}
with (A/'REVIEW-SHA256.txt').open('x',encoding='utf-8') as f:
 for n in sorted(hashes):f.write(hashes[n]+'  '+n+'\n')
include.append('REVIEW-SHA256.txt')
out=ROOT/'output/companion-v0.2.5-original-source-review-2026-11-08.txt'
archive=ROOT/'output/companion-v0.2.5-original-source-review-2026-11-08.zip'
with out.open('xb') as f:f.write((A/'ORIGINAL-SOURCE-REVIEW.txt').read_bytes())
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for n in include:z.write(A/n,n)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and sorted(z.namelist())==sorted(include)
 for n in include:assert hashlib.sha256(z.read(n)).hexdigest()==sha(A/n)
receipt={'status':'pass','report':str(out),'report_sha256':sha(out),'archive':str(archive),'archive_sha256':sha(archive),'archive_members':len(include),'crc_member_hashes':'pass','frozen_baseline_paths':5558,'v024_manifest_entries':671,'v025_manifest_entries':666,'preservation_mismatches':0,'access_gain':'Selected LY96 author-manuscript web text only','central_four_original_proof_gaps':'remain open'}
save('DELIVERY-RECEIPT.json',receipt)
print(json.dumps(receipt,indent=2))
