"""Compile the companion using cached TeX resources; never edit baseline v0.3."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[2]
SOURCE=ROOT/'paper/diagnosing_while_repairing.tex'
OUTPUT=ROOT/'output/pdf/diagnosing-while-repairing-companion-v0.2.5.pdf'


def main():
    inherited=json.loads((ROOT/'verification/inherited-inputs.json').read_text())
    available=[item for item in inherited['records'] if Path(item['path']).is_file()]
    for item in available:
        assert hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
    if len(available)<len(inherited['records']):
        print(f"Original-path preservation checks available: {len(available)}/{len(inherited['records'])}. "
              "Missing originals are not required to typeset the portable manuscript.")
    installed=shutil.which('tectonic')
    prior=Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-2\runtime')
    exe=installed or str(prior/'tectonic.exe')
    if not Path(exe).is_file():
        raise SystemExit('Tectonic is required; alternatively use LaTeX/BibTeX as documented.')
    cache=ROOT/'tmp/tex-cache'
    if not cache.exists() and (prior/'cache').is_dir():
        shutil.copytree(prior/'cache',cache)
    env=os.environ.copy()
    env['TECTONIC_CACHE_DIR']=str(cache)
    build=ROOT/'verification/build'
    build.mkdir(parents=True,exist_ok=True)
    working=build/'input'
    working.mkdir(exist_ok=True)
    for source in SOURCE.parent.iterdir():
        if source.is_file() and source.suffix in {'.tex','.bib'}:
            shutil.copyfile(source,working/source.name)
    if (SOURCE.parent/'figures').is_dir():
        shutil.copytree(SOURCE.parent/'figures',working/'figures',dirs_exist_ok=True)
    # The old cache lacks some small-size physical CM fonts. Use installed
    # TeX fonts in the isolated input; no download or original-cache write.
    fonts=Path(r'C:\Users\brian\AppData\Local\Programs\MiKTeX\fonts\type1\public\amsfonts\cm')
    if fonts.is_dir():
        for font in fonts.glob('*.pfb'):
            shutil.copyfile(font,working/font.name)
    process=subprocess.run([exe,'--only-cached','--keep-logs','--keep-intermediates',
                            '--outdir',str(build),SOURCE.name],
                           cwd=working,env=env,text=True,
                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (ROOT/'verification/build-output.txt').write_text(process.stdout,encoding='utf-8')
    print(process.stdout)
    process.check_returncode()
    pdf=build/'diagnosing_while_repairing.pdf'
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(pdf,OUTPUT)
    print(OUTPUT)


if __name__=='__main__':
    main()
