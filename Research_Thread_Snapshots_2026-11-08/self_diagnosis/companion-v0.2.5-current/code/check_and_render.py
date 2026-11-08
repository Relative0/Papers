"""Text, reference and typesetting checks; render every current PDF page."""
from pathlib import Path
import hashlib,json,re,subprocess,shutil,unicodedata,logging
from pypdf import PdfReader
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1]
PDF=R/'output/pdf/diagnosing-while-repairing-companion-v0.2.5.pdf'
def norm(x):return re.sub(r'\s+','',unicodedata.normalize('NFKC',x)).replace(':','.')
logging.getLogger('pypdf').setLevel(logging.ERROR)
reader=PdfReader(PDF);pages=[p.extract_text() or '' for p in reader.pages];text=norm('\n'.join(pages))
for term in ('Companion manuscript v0.2.5','Finite-cap charged completeness','Charging the finite-cap experiment','curtailed sampling','4.64','7.64','4537/31250','2912/15625','116/25','191/25','69/32','765','1,530'):
 assert norm(term) in text,term
assert '\ufffd' not in ''.join(pages)
for term in ('Terminal coins cannot replace acquisition randomness','One statewise-error-constrained expected-read optimum','55/24','127/24','13/96','168/25','156','177'):
 assert norm(term) in text,term
for term in ('Statewise minimax with a hard read cap','What changing only the terminal report can achieve','6353/30625','8011/26075','38/175','125/224','297/30625','4096','unpriced','unrestricted-read','unavailable'):
 assert norm(term) in text,term
log=(R/'verification/build/diagnosing_while_repairing.log').read_text(errors='replace')
errors=[x for x in log.splitlines() if any(w in x for w in ('Overfull','Missing character','undefined references','Citation','LaTeX Warning'))]
assert not errors,errors
src='\n'.join(p.read_text() for p in (R/'paper').glob('*.tex'))
aux=(R/'verification/build/diagnosing_while_repairing.aux').read_text()
labels=re.findall(r'\\newlabel\{([^}]+)\}',aux);refs=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',src)
assert len(labels)==len(set(labels)) and set(refs)<=set(labels)
keys=re.findall(r'@\w+\{([^,]+),',(R/'paper/references.bib').read_text())
cites={k.strip() for g in re.findall(r'\\cite\{([^}]+)\}',src) for k in g.split(',')}
assert len(keys)==len(set(keys)) and cites<=set(keys)
out=R/'tmp/rendered';out.mkdir(parents=True,exist_ok=True)
subprocess.run([str(Path(r'C:\Users\brian\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')),'-png','-r','110',str(PDF),str(out/'page')],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
pngs=sorted(out.glob('page-*.png'));assert len(pngs)==len(pages)
sheets=[]
for start in range(0,len(pngs),6):
 sheet=Image.new('RGB',(1060,2100),'#d9dee4');d=ImageDraw.Draw(sheet)
 for i,p in enumerate(pngs[start:start+6]):
  im=Image.open(p).convert('RGB');im.thumbnail((500,650));x=20+(i%2)*530;y=30+(i//2)*700
  sheet.paste(im,(x,y));d.text((x,y-20),f'Page {start+i+1}',fill='black')
 path=out/f'contact-{start//6+1}.png';sheet.save(path);sheets.append(str(path))
(R/'verification/extracted-text.txt').write_text('\n\n'.join(f'PAGE {i+1}\n{t}' for i,t in enumerate(pages)),encoding='utf-8')
result=dict(status='Technical checks passed; visual inspection pending',pages=len(pages),pdf_sha256=hashlib.sha256(PDF.read_bytes()).hexdigest(),reference_count=len(refs),citations=len(cites),typesetting_errors=errors,rendered_pages=len(pngs),contact_sheets=sheets,visual_review='pending')
(R/'verification/pdf-qa.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
