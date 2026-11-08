"""Exact initial-to-final affected recheck, with no compiler or Git."""
from pathlib import Path
import difflib,hashlib,json

P=Path(__file__).resolve().parent
initial=P/'initial_reviewed'; final=P/'final_reviewed'
names=('manuscript.tex','manuscript.txt','references.bib','reference_metadata.json')
digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((initial/'SNAPSHOT_SHA256.json').read_text(encoding='utf-8'))
assert all(digest(initial/name)==old[name] for name in names)
a=(initial/'manuscript.tex').read_text(encoding='utf-8')
b=(final/'manuscript.tex').read_text(encoding='utf-8')
expected=a.replace('Only $n$ cyclic query orders attain the randomized\noptimum.',
                   'A mixture of $n$ cyclic query orders attains the\nrandomized optimum.')
assert expected==b
a=(initial/'manuscript.txt').read_text(encoding='utf-8')
b=(final/'manuscript.txt').read_text(encoding='utf-8')
expected=a.replace('Only n cyclic query orders attain the randomized\noptimum.',
                   'A mixture of n cyclic query orders attains the\nrandomized optimum.')
expected=expected.replace('&C_y(w)&a_y\na_y^T&b_y\\succeq0',
                          '&\\begin{pmatrix}C_y(w)&a_y\na_y^T&b_y\\end{pmatrix}\\succeq0')
assert expected==b
for name in names[2:]:
    assert (initial/name).read_bytes()==(final/name).read_bytes()
assert all((final/name).read_bytes()==(P.parent/name).read_bytes() for name in names)
hashes={name:digest(final/name) for name in names}
(final/'SNAPSHOT_SHA256.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
diff=''.join(''.join(difflib.unified_diff((initial/name).read_text(encoding='utf-8').splitlines(True),
                                      (final/name).read_text(encoding='utf-8').splitlines(True),
                                      fromfile='initial/'+name,tofile='final/'+name))
             for name in names)
(P/'INITIAL_TO_FINAL.diff').write_text(diff,encoding='utf-8')
r={'status':'PASS','initial_manifest_matches':True,'source_change':'only F1 abstract sufficiency correction',
   'text_changes':['F1 matching abstract correction','F2 explicit pmatrix delimiters restored'],
   'bibliography_and_metadata_unchanged':True,'final_snapshot_equals_main':True,
   'final_snapshot_hashes':hashes,'initial_report_sha256':digest(P/'INITIAL_HOSTILE_REPORT.txt'),
   'independent_initial_assertions':5048,'independent_final_rerun_assertions':5048,
   'counting_note':'Same targeted checks rerun on final snapshot; do not sum as distinct evidence.',
   'retained_checker_sha256':digest(P/'retained_checker_reproduction'/'verify_family.py')}
(P/'affected_recheck.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print(json.dumps(r,indent=2))
