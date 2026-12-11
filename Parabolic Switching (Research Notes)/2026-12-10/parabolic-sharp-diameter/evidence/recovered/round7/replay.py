"""Run each standalone check and compare the complete machine-readable evidence."""
import json, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
for script,name in [("algebra.py","algebra"),("verify.py","verified"),("intervals.py","cases")]:
    old=json.loads((root/(name+".json")).read_text(encoding="utf-8-sig"))
    fresh=json.loads(subprocess.check_output([sys.executable,str(root/script)],cwd=root,timeout=60))
    assert fresh==old, name
    print("PASS",script)
read=lambda name: json.loads((root/(name+".json")).read_text(encoding="utf-8-sig"))
a,b=read("algebra"),read("verified")
assert a["seventh_defect_bound"]==b["order2_bound"] and a["ninth_defect_bound"]==b["order3_bound"]
assert a["gap_error"]==b["uniform_error"]==43
print("PASS independent polynomial defect bounds and seven interval cases")

