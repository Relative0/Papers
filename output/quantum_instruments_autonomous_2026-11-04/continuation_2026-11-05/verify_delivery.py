"""Read-only checks of earlier packages; writes only this continuation's records."""
from pathlib import Path
import difflib
import hashlib
import json
import re
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OLD = ROOT/'round_08'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

prior = json.loads((OLD/'PRIOR_HASHES.json').read_text(encoding='utf-8'))
for rel, sha in prior.items():
    assert digest(ROOT/rel) == sha, rel
manifest = json.loads((OLD/'MANIFEST_SHA256.json').read_text(encoding='utf-8'))
for row in manifest:
    assert digest(OLD/row['path']) == row['sha256'], row['path']

old = (OLD/'manuscript.tex').read_text(encoding='utf-8')
new = (HERE/'pdf_build/manuscript.tex').read_text(encoding='utf-8')
pattern = re.compile(r'\\begin\{(proof|theorem|lemma|corollary)\}.*?\\end\{\1\}',re.S)
old_blocks = [m.group(0) for m in pattern.finditer(old)]
new_blocks = [m.group(0) for m in pattern.finditer(new)]
assert old_blocks == new_blocks
assert digest(OLD/'references.bib') == digest(HERE/'pdf_build/references.bib')
(HERE/'review_copy.diff').write_text(''.join(difflib.unified_diff(
    old.splitlines(True),new.splitlines(True),fromfile='round_08/manuscript.tex',
    tofile='continuation_2026-11-05/pdf_build/manuscript.tex')),encoding='utf-8')

log = (HERE/'pdf_build/manuscript.log').read_text(encoding='utf-8',errors='replace')
assert 'Output written on manuscript.pdf (7 pages,' in log
assert 'Overfull' not in log
assert 'undefined' not in log.lower()
assert 'Rerun to get' not in log
pdf = HERE/'pdf_build/manuscript.pdf'
reader = PdfReader(pdf)
assert len(reader.pages) == 7
texts = [p.extract_text() for p in reader.pages]
assert all(len(t.strip()) > 500 for t in texts)
assert 'References' in texts[-1]
assert all((HERE/f'pdf_build/renders/page-{i}.png').is_file() for i in range(1,8))

extension = json.loads((HERE/'extension_results.json').read_text())
assert extension['status'] == 'PASS'
assert digest(HERE/'verify_extension.py') == extension['script_sha256']
assert extension['total_assertions'] == sum(extension['counts'].values())
assert extension['total_assertions'] == 27805
note = (HERE/'RANDOMNESS_AND_CUTS_ADDENDUM.txt').read_text(encoding='utf-8')
assert '27,805' in note
assert 'not a fresh independent review' in note

results = {
    'status':'PASS',
    'prior_rounds_01_to_07_files_unchanged':len(prior),
    'round_08_manifest_entries_unchanged':len(manifest),
    'unchanged_theorem_lemma_corollary_proof_blocks':len(old_blocks),
    'bibliography_unchanged':True,
    'review_pdf_pages':len(reader.pages),
    'final_log_overfull_or_undefined':False,
    'remaining_log_note':'One underfull bibliography paragraph; visual review found no clipping or unreadable layout.',
    'rendered_pages':7,
    'visual_review':'All seven final page PNGs inspected by the authoring agent in this chat.',
    'fresh_extension_assertions':extension['total_assertions'],
    'fresh_extension_status':'self-checked, not independently reviewed',
    'pdf_sha256':digest(pdf),
    'extension_note_sha256':digest(HERE/'RANDOMNESS_AND_CUTS_ADDENDUM.txt'),
    'limits':'Not human peer review, formal verification, novelty clearance, or publication clearance.'}
(HERE/'delivery_validation.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
inventory = [{'path':str(p.relative_to(HERE)), 'sha256':digest(p),'bytes':p.stat().st_size}
             for p in sorted(HERE.rglob('*')) if p.is_file() and p.name != 'MANIFEST_SHA256.json']
(HERE/'MANIFEST_SHA256.json').write_text(json.dumps(inventory,indent=2)+'\n',encoding='utf-8')
print(json.dumps(results,indent=2))
