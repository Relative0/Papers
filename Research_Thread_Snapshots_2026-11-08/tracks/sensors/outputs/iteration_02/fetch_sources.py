from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import requests,json,hashlib
ROOT=Path(__file__).resolve().parent/'sources'
URLS=[('adams_mackay_2007','https://www.cs.princeton.edu/~rpa/pubs/adams2007changepoint.pdf'),
 ('nitinawarat_veeravalli_2015','https://arxiv.org/pdf/1310.1844'),
 ('shiryaev_1963','https://www.mathnet.ru/php/archive.phtml?jrnid=tvp&option_lang=eng&paperid=4645&wshow=paper')]
def fetch(pair):
    name,url=pair;rec={'id':name,'url':url,'access_date':'2026-11-04','utc':datetime.now(timezone.utc).isoformat()}
    try:
        response=requests.get(url,timeout=25);rec['status']=response.status_code;response.raise_for_status()
        data=response.content;assert len(data)<=4000000
        ext='.pdf' if data.startswith(b'%PDF') else '.html';path=ROOT/(name+ext)
        if path.exists():raise FileExistsError(path)
        path.write_bytes(data);rec.update(file=path.name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        if ext=='.pdf':
            from pypdf import PdfReader
            reader=PdfReader(path);rec['pages']=len(reader.pages)
            (ROOT/(name+'.txt')).write_text('\n\n'.join(p.extract_text() or '' for p in reader.pages),encoding='utf-8')
    except Exception as e:rec['error']=str(e)
    return rec
if __name__=='__main__':
    assert not (ROOT/'manifest.json').exists(),'Preserve existing provenance.'
    with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,URLS))
    (ROOT/'manifest.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    for r in rows:print(r)
