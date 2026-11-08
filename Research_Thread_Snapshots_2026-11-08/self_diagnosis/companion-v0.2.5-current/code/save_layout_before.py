from pathlib import Path
import shutil,json,hashlib
R=Path(__file__).resolve().parents[1];D=R/'verification/layout-before';assert not D.exists();D.mkdir()
for name in ('diagnosing_while_repairing.tex','I_acquisition_randomness.tex','J_statewise_cost.tex'):
    shutil.copyfile(R/'paper'/name,D/name)
(D/'SHA256.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in D.glob('*.tex')},indent=2)+'\n')
