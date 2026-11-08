from pathlib import Path
import hashlib,json,difflib
p=Path(__file__).resolve().parent.parent
v=p/'verification'; a=p/'audit'
original=(v/'retained_referee_check.py').read_text(encoding='utf-8')
s=original.replace("FROZEN = HERE.parent.parent / 'frozen_v1'",'FROZEN = HERE.parent')
s=s.replace("FROZEN/'draft.txt'","FROZEN/'manuscript.txt'")
s=s.replace(".split('15. Appendix B:',1)[0]",".split('Budget 4; ordered query paths -> output:',1)[0]")
s=s.replace("FROZEN/'MANIFEST_SHA256.json'","HERE/'final_input_manifest.json'")
(a/'retained_referee_check_final.py').write_text(s,encoding='utf-8')
manifest=[{'path':n,'sha256':hashlib.sha256((p/n).read_bytes()).hexdigest()} for n in ['manuscript.tex','manuscript.txt','witness_tables.tex','references.bib','CLAIM_SOURCE_NOVELTY_MATRIX.txt']]
(a/'final_input_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(a/'checker_adaptations.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),fromfile='verification/retained_referee_check.py',tofile='audit/retained_referee_check_final.py')))
(a/'checker_original_sha256.txt').write_text(hashlib.sha256((v/'retained_referee_check.py').read_bytes()).hexdigest()+'  verification/retained_referee_check.py\n')
for n in ['targeted_checks.py','independent_checks.json']:
    (a/n).write_bytes((v/n).read_bytes())
print('Prepared disposable checkers; original retained files untouched.')
