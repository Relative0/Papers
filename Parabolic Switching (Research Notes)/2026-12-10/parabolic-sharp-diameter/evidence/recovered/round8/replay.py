"""Read-only replay of the saved exact finite checks."""
from pathlib import Path
import json, subprocess, sys
from graph import certify
from fractions import Fraction
root=Path(__file__).resolve().parent
for script,name in [("clock.py","words"),("graph.py","graph"),("verify.py","verified")]:
    actual=json.loads(subprocess.check_output([sys.executable,"-B",str(root/script)],cwd=root,timeout=45))
    saved=json.loads((root/(name+".json")).read_text(encoding="utf-8-sig"))
    assert actual==saved,name
    print("PASS",script)
for n in (250,200,128,100):
    try:
        certify(256,Fraction(1,n))
    except AssertionError as e:
        assert e.args[0][0]=="branching component"
        print("EXPECTED unresolved cover width 1/"+str(n),e.args[0])
    else: raise AssertionError("negative control unexpectedly passed")

