"""Verify artifact hashes and reproduce each certificate sequentially in the private folder."""
from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys

root = Path(__file__).resolve().parent
receipt = json.loads((root / "receipt.json").read_bytes())
for name, digest in receipt["sha256"].items():
    assert sha256((root / name).read_bytes()).hexdigest() == digest, name
print("Verified", len(receipt["sha256"]), "artifact hashes.", flush=True)
for argv, saved in [
    (["classify.py", "5300"], "preset.json"),
    (["structure.py"], "structure.json"),
    (["independent.py"], "independent.json"),
]:
    output = subprocess.check_output([sys.executable, "-B", *argv], cwd=root, timeout=120)
    actual = json.loads(output)
    assert actual == json.loads((root / saved).read_bytes()), saved
    if saved == "preset.json":
        assert actual["band_count"] == 1655 and actual["branch_bands"] == []
    print("PASS", saved, flush=True)
print("PASS exact extremal diameter and paired-zero control intervals")

