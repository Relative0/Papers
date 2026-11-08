from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import json,csv
r=Path(__file__).resolve().parent
ledger=json.loads((r/'iteration_ledger.json').read_text(encoding='utf-8'))
with (r/'thread_register.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['area','title','thread_id','iterations_completed','final_report'])
 for a in ledger['areas']:
  w.writerow([a['key'],a['title'],a['threadId'],sum(t.get('status')=='completed' for t in a['iterations']),a['iterations'][-1]['report']])
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':self.links.extend(v for k,v in attrs if k=='href')
links=[]
for name in ['RESEARCH_SUMMARY.html','RESEARCH_PROGRAMME.html']:
 parser=Links();parser.feed((r/name).read_text(encoding='utf-8'))
 links.extend((name,u) for u in parser.links)
missing=[]
for name,url in links:
 if url.startswith('file:'):
  target=unquote(urlparse(url).path)
  if len(target)>2 and target[0]=='/' and target[2]==':':target=target[1:]
  if not Path(target).is_file():missing.append({'report':name,'url':url})
result={'summary_and_index_links':len(links),'missing_links':missing,'thread_register_rows':len(ledger['areas']),'all_reports_exist':not missing}
(r/'deliverable_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
assert not missing
