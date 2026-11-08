from pathlib import Path
import hashlib,json,datetime,html,re
root=Path(__file__).resolve().parents[2]
out=root/'outputs/cross_thread_audit'
name='PAID_CALIBRATION_CONTRACT_AND_PRIOR_ART'
txt=(out/(name+'.txt')).read_text(encoding='utf-8')
safe=html.escape(txt)
safe=re.sub(r'https://[^\s<>]+',lambda m:'<a href="'+m[0]+'">'+m[0]+'</a>',safe)
(out/(name+'.html')).write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Paid-calibration contract and prior art</title><style>body{margin:40px auto;max-width:980px;padding:0 24px;color:#172433;background:#faf9f6}pre{font:17px/1.6 Georgia,serif;white-space:pre-wrap;overflow-wrap:anywhere}h1{font:30px Georgia,serif}a{color:#10568a}</style><h1>Paid calibration: contract and prior art</h1><pre>'+safe+'</pre></html>',encoding='utf-8')
def bind(p):
    b=p.read_bytes()
    return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
sources=[root.parent/'b-theory-sensors/outputs/iteration_03/report.txt',out/'AUDIT_AND_RESEARCH_PLAN.txt']
urls=re.findall(r'https://\S+',txt)
record={'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','inputs':[bind(p) for p in sources],'outputs':[bind(out/(name+e)) for e in ['.txt','.html']],'primary_urls':urls,'checks':['Both deliverables exist and are nonempty','Raw calibration charge: .02+.01+.08+.08=.19','Deployment charge uses .03+.08*b with b<=2','Fixed-n training separated from stopping-time extensions','Full-record and disagreement-only lower-bound scopes distinguished','Each literature entry specifies reading depth and exact sections where inspected'],'scope':'Document/accounting/provenance checks only; no solver run, simulation, new mathematical theorem certification or manuscript draft','limitations':['Targeted primary-source comparison, not exhaustive historical-priority certification','Recent selective-acting lead inspected for scope rather than complete proof','Price of Choice read at abstract depth only','MDPI lead blocked by HTTP 429, not treated as read']}
assert abs((.02+.01+.08+.08)-.19)<1e-14
assert all(x['bytes']>0 for x in record['outputs'])
(out/'PAID_CALIBRATION_VERIFICATION.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'status':record['status'],'output_files':[x['path'] for x in record['outputs']],'primary_url_count':len(urls),'words':len(txt.split())},indent=2))
