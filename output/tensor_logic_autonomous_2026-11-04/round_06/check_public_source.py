"""Optional read-only network recheck; no public/local source copies written."""
from pathlib import Path
import urllib.request,zipfile,io,hashlib
ROOT=Path(__file__).resolve().parents[3]
url='https://www.b-theory.com/manuscripts-html/correspondence-matrices/source.zip'
local=ROOT/'CM LM Boolean Calculus (Research Manuscript)/CM_LM_Final_Adversarial_Review_and_Revision_2026-09-27/final_bundle/revised_manuscript/CM_LM_Boolean_Operator_Calculus_Revised.tex'
data=urllib.request.urlopen(url,timeout=30).read()
raw=zipfile.ZipFile(io.BytesIO(data)).read('manuscript.tex')
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)==sha(local.read_bytes())=='cdaf20bda704ccd6758832027f7f2a177eb37a7e08bcdb45ffd926056548b955'
print('PASS: public source bytes hash matches cited local source; archive SHA256',sha(data))
