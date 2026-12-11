from pathlib import Path
import sys, subprocess, tempfile
from cached import optimize
d=Path(__file__).resolve().parent
def rewrite(src):
    a=src.index('function catalog(extras)')
    b=src.index('function prepare(',a)
    return src[:a]+(d/'clique.js').read_text()+src[b:]
if __name__=='__main__':
    src=next((d/'source').glob('*0934-replay.js')).read_text()
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'clique-catalog.js';p.write_text(optimize(rewrite(src)))
        subprocess.run(['node',str(p),*sys.argv[1:]],check=True)
