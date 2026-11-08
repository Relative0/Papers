"""Package authored results and provenance without copying primary full texts."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import html
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work' / 'iteration_01'
OUT = ROOT / 'outputs' / 'iteration_01'

retrievals = json.loads((WORK / 'source_retrieval.json').read_text(encoding='utf-8'))
scope = {
 'r4.html': 'Abstract; sections 1 and 3-4 on mechanism, timing, and controlled equivalence; section 7 interpretation.',
 'acquisition.html': 'Abstract and sections 2-4; query/action timing and section 7 comparison. General theorem statements and relevant proofs inspected.',
 'cm.html': 'Abstract and typed LM/CM definitions; no detailed re-audit of the entire manuscript.',
 'lawvere.pdf': 'Original theorem and proof pp.136-137 and surrounding weak point-surjectivity definitions; original-scan PDF via web reader.',
 'reflective_oracles.html': 'Introduction; section 2 definitions and Theorem 2.3, independence convention, liar example; not a full audit of the oracle existence proof.',
 'g_leakage.pdf': 'Definitions 3.1-3.3, especially posterior generalized-gain vulnerability; channel-factorization comparison identified, not fully audited.',
 'calibration.pdf': 'Game/randomization timing and calibration statement; not a reproduction of the full asymptotic proof.',
}
for item in retrievals:
    item['reading_scope'] = scope[item['file']]
    item['snapshot_path'] = str(WORK / 'sources' / item['file'])
    item['snapshot_delivery'] = 'Research scratch only; primary full texts are not duplicated in deliverables.'
retrievals.append({
    'url': 'https://proceedings.mlr.press/v33/javdani14.html',
    'access_date_local': '2026-11-04', 'status': 'original proceedings page read via web tool',
    'reading_scope': 'Problem statement, abstract, publication metadata; full proof not audited.',
    'sha256': None, 'reason_no_snapshot': 'Only original proceedings page inspected in web tool.'})
inherited = []
for path in [
 Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-4\source\b-theory-self-awareness-review.html'),
 Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-4\source\bundle\source-inventory.json'),
 Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-4\source\bundle\mathematical-checks.json'),
 Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-2\results\draft-extracted.txt'),
 Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-2\paper\references.bib'),
]:
    inherited.append({'path': str(path), 'bytes': path.stat().st_size,
                      'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                      'access': 'read only; not modified or copied into deliverables'})
(OUT / 'sources.json').write_text(json.dumps({
    'access_date': '2026-11-04', 'timezone': 'Asia/Bangkok',
    'primary_sources': retrievals, 'inherited_inputs': inherited,
    'retrieval_limits': ['TAC PDF web-reader request returned 502; original Caltech-hosted scan read.',
                         'R4 web-reader request inaccessible; direct unauthenticated public retrieval succeeded.'],
    'priority_status': 'No external priority claim established. Leakage expression is a direct specialization of g-vulnerability.'
}, indent=2), encoding='utf-8')

for original, target in [('reviewer_report.txt', 'ai_review.txt'),
                         ('review_checks.py', 'ai_review_checks.py'),
                         ('review_checks.json', 'ai_review_checks.json')]:
    dest = OUT / target
    if not dest.exists():
        shutil.copyfile(ROOT / 'work' / 'reviewer' / original, dest)

text = (OUT / 'report.txt').read_text(encoding='utf-8')
blocks = []
for chunk in re.split(r'\n\s*\n', text.strip()):
    lines = chunk.splitlines()
    if len(lines) == 1 and re.match(r'^\d+\. [A-Z]', chunk):
        blocks.append('<h2>' + html.escape(chunk) + '</h2>')
    elif len(lines) == 1 and re.match(r'^\d+\.\d+ ', chunk):
        blocks.append('<h3>' + html.escape(chunk) + '</h3>')
    elif chunk in ('RESULT IN BRIEF', 'PRIMARY SOURCES (all accessed 4 November 2026)'):
        blocks.append('<h2>' + html.escape(chunk.title()) + '</h2>')
    elif any(line.startswith('    ') for line in lines):
        blocks.append('<pre>' + html.escape(chunk) + '</pre>')
    else:
        escaped = html.escape(' '.join(line.strip() for line in lines))
        escaped = re.sub(r'https://[^\s<]+', lambda match: '<a href="' + match.group() + '">' + match.group() + '</a>', escaped)
        blocks.append('<p>' + escaped + '</p>')
body = '\n'.join(blocks)
document = '''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Typed finite self-prediction — iteration 1</title>
<style>body{margin:0;background:#f8f7f3;color:#18332f;font:18px/1.65 Georgia,serif}
main{max-width:980px;margin:0 auto;padding:48px 30px 80px}h1,h2,h3,nav{font-family:system-ui,sans-serif}
h1{font-size:36px;line-height:1.2}h2{font-size:26px;border-top:1px solid #cad6d0;padding-top:26px;margin-top:42px}
h3{font-size:21px}a{color:#086d63;overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;
font:15px/1.6 Consolas,monospace;background:#eaf0eb;padding:18px}nav{font-size:15px}
@media(max-width:600px){main{padding:24px 18px}h1{font-size:28px}body{font-size:17px}}
</style><main><h1>Typed finite self-prediction</h1>
<nav>Iteration 1 · 4 November 2026 · <a href="report.txt">Plain text</a> ·
<a href="checks.json">Exact CPU results</a> · <a href="sources.json">Source inventory</a> ·
<a href="ai_review.txt">Independent AI review</a></nav>''' + body + '</main></html>'
(OUT / 'report.html').write_text(document, encoding='utf-8')

manifest = []
for path in sorted(OUT.iterdir()):
    if path.is_file() and path.name != 'manifest.json':
        data = path.read_bytes()
        manifest.append({'file': path.name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
(OUT / 'manifest.json').write_text(json.dumps({
    'iteration': 1, 'status': 'complete; awaiting coordinator choice for iteration 2',
    'date_local': '2026-11-04', 'files': manifest
}, indent=2), encoding='utf-8')
print(json.dumps({'packaged_files': len(manifest), 'directory': str(OUT),
                  'report_words': len(text.split())}, indent=2))
