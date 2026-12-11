"""Replay the independently reassembled seven-point 19-symbol exclusion."""
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
import subprocess
import sys
root=Path(__file__).resolve().parent
def check(path,name):
    p=path/name
    expected=pins[name]
    actual=p.read_bytes()
    if sha256(actual).hexdigest()!=expected:
        # Python pathlib text writes on Windows used CRLF in these saved JSONs.
        convert=actual.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
        assert sha256(convert).hexdigest()==expected,name
        p.write_bytes(convert)
def run(path,script):
    subprocess.run([sys.executable,'-B',str(path/script)],check=True,timeout=35)
pins=json.loads((root/'original-pins.json').read_bytes())
with TemporaryDirectory(prefix='btheory-memory19-') as tmp:
    work=Path(tmp)/'packet'
    copytree(root,work)
    first='recoverable-memory-s7-c360b3cc'
    second='recoverable-memory-s7-slices-d5f52074'
    coupled='recoverable-memory-s7-coupled-82a526b8'
    balanced='recoverable-memory-s7-balanced-c588d3b4'
    one='recoverable-memory-s7-one331-c2b5dfef'
    two='recoverable-memory-s7-two331-cd39c91f'
    batches=[
        (first,'verify.py','verified.json'),
        (second,'profiles.py','profiles.json'),
        (second,'slices.py','slice-results.json'),
        (second,'check.py',None),
        (coupled,'replay.py','replay.json'),
        (balanced,'certificate.py','certificate.json'),
        (one,'replay.py','replay.json'),
        (two,'screen.py',None),
        (two,'replay.py','replay.json'),
        ('final19','rebuild-final.py',None),
        ('final19','rebuild-lineage.py',None)
    ]
    for folder,script,output in batches:
        run(work,folder+'/'+script)
        if output:check(work,folder+'/'+output)
print('PASS mathematical exclusion of 19 symbols and public mathematical lineage fields.')
