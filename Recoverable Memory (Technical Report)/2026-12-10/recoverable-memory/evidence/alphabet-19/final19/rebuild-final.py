"""Replay numerical separators from the exact saved witness, without original note."""
import json
from pathlib import Path
from hashlib import sha256
import separators
here=Path(__file__).resolve().parent
p=here/'separators-expected.json'
data=p.read_bytes()
assert sha256(data).hexdigest()=='7f954e14b3a6f6cae7c2f65d253e757aaa15aa7e2ff5b15d3b23698c43744140'
records=json.loads(data)['checks']
separators.load_note=lambda:[(r['m'],len(r['orbit']),r['local_count'],r['stated_minimum'],r['w']) for r in records]
separators.main()
out=here/'separators.json'
assert json.loads(out.read_bytes())==json.loads(data)
print('Verified exact separator scope from the hash-pinned witness array.',flush=True)
