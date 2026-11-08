from pathlib import Path
import argparse,subprocess,json,time
p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--pass-number',type=int,required=True);a=p.parse_args()
d=Path(a.directory).resolve(); assert d.name.startswith('pass_')
log=d/f'compiler_pass_{a.pass_number}.txt';assert not log.exists()
cmd=[r'C:\Users\brian\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe','--disable-installer','-interaction=nonstopmode','-halt-on-error','-file-line-error','-no-shell-escape','-jobname=terminal_response_manuscript','manuscript.tex']
start=time.monotonic()
try:
    with log.open('wb') as out: result=subprocess.run(cmd,cwd=d,stdout=out,stderr=subprocess.STDOUT,timeout=60)
    status={'exit_code':result.returncode,'seconds':round(time.monotonic()-start,2),'timed_out':False}
except subprocess.TimeoutExpired:
    status={'exit_code':None,'seconds':round(time.monotonic()-start,2),'timed_out':True}
(d/f'compiler_pass_{a.pass_number}.json').write_text(json.dumps(status,indent=2)+'\n')
print(json.dumps(status));print(log.read_text(errors='replace')[-7000:])
