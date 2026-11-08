from pathlib import Path
from datetime import datetime, timezone
import json,hashlib
here=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for folder,receiptname in [('round_01','verification_receipt.json'),('round_02','ROUND_RECORD_AND_RECEIPT.json')]:
    old=here.parent/folder
    receipt=json.loads((old/receiptname).read_text(encoding='utf-8'))
    for name,value in receipt['files_sha256'].items():
        assert sha(old/name)==value,(folder,name)
checks=json.loads((here/'checks.json').read_text(encoding='utf-8'))
assert checks['status']=='PASS'
files=['draft/main.tex','CLAIM_REGISTER.txt','REPRODUCIBILITY.txt','SELF_ASSESSMENT.txt',
       'READING_COPY.txt','check_worked.py','checks.json','record.py']
record={
 'round':3,'status':'draft source complete; wait for round4 hostile review',
 'utc':datetime.now(timezone.utc).isoformat(),
 'draft':'Observable Contracts and Executable Acquisition for CM/LM Programs, v0.1',
 'contribution':'Synthesis/contract clarification; original derivations here without historical-firstness claim.',
 'new_checks':checks,'prior_checks':'Reused recorded results; all round1/round2 file hashes verified unchanged.',
 'latex_creation':'Supported built-in create_latex_project succeeded after parent directory created.',
 'compile':{'tool':'compile_latex_document','attempts':1,'result':'compile-failed before source compilation',
            'diagnostics':'MiKTeX internal error texmfroot.cpp:238 exit3221225477; bundled fallback WinError5 access denied exit127.',
            'pdf_created':False,'denied_action_repeated':False,'terminal_fallback':False},
 'visual_verification':'Unavailable: no PDF produced. Source/reference checks do not establish layout quality.',
 'editor':'open_in_codex project request queued',
 'permissions':'No Git, external writes/publication, paid compute, credentials, production or security changes.',
 'writes':'Only new round_03 directory, original/frozen materials preserved.',
 'source_map':'CLAIM_REGISTER.txt and inline bibliography; prior primary-source reads reused.',
 'next':'Separate hostile manuscript review when round4 assigned; no review or publication silently initiated.',
 'files_sha256':{name:sha(here/name) for name in files}}
(here/'ROUND_RECORD_AND_RECEIPT.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print('PASS: round3 recorded; round1 and round2 artifacts unchanged.')
