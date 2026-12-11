"""Verify the signed census, rank catalogues, completions and positive controls in scratch."""
from pathlib import Path
from shutil import copytree, copyfile
import json
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    for name in ["cocycles", "norm8", "norm10"]:
        copytree(root / name, work / name)
    python = [sys.executable, "-B"]
    subprocess.run(python + ["check_memory220_cocycles.py"], cwd=work/"cocycles", check=True)
    census = "memory220-cocycle-check.json"
    assert json.loads((work/"cocycles"/census).read_text()) == json.loads((root/census).read_text())
    copyfile(work/"cocycles"/census, work/census)
    for sector, enumeration, size in [
        ("norm8", ["verify_enumeration.py"], 16437), ("norm10", ["enumerate.py", "--verify"], 1768)
    ]:
        scripts = work / sector / "scripts"
        for command in [enumeration, ["verify_catalogs.py"], ["verify_exclusions.py"]]:
            subprocess.run(python + command, cwd=scripts, check=True, timeout=1200)
        generated = work/sector/"results"
        for name in ["enumeration-independent.json", "catalogs-independent.json", "exclusions-independent.json",
                     "filler-obstructions-independent.json", *sorted(p.name for p in generated.glob("verified-??.json"))]:
            assert json.loads((generated/name).read_text()) == json.loads((root/sector/"results"/name).read_text()), name
        receipt = json.loads((generated/"exclusions-independent.json").read_text())
        assert receipt["all_excluded"] and receipt["classes"] == size
        print("PASS", sector, size, flush=True)
