from pathlib import Path
import hashlib,json,datetime,html,re
root=Path(__file__).resolve().parents[2]
out=root/'outputs/cross_thread_audit'
p=out/'PAID_CALIBRATION_THEORY_RESULTS.txt'
safe=html.escape(p.read_text(encoding='utf-8'))
safe=re.sub(r'https://[^\s<>]+',lambda m:'<a href="'+m[0]+'">'+m[0]+'</a>',safe)
q=p.with_suffix('.html')
q.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Paid calibration: analytic results</title><style>body{margin:40px auto;max-width:980px;padding:0 24px;color:#172433;background:#faf9f6}pre{font:17px/1.6 Georgia,serif;white-space:pre-wrap;overflow-wrap:anywhere}h1{font:30px Georgia,serif}a{color:#10568a}</style><h1>Paid calibration: analytic results</h1><pre>'+safe+'</pre></html>',encoding='utf-8')
def bind(p):
    b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
sensor=root.parent/'b-theory-sensors/outputs/iteration_03/report.txt'
old=json.loads((out/'evidence_inventory.json').read_text(encoding='utf-8'))
saved=next(r['report']['sha256'] for a in old['areas'] if a['area']=='sensors' for r in a['reports'] if r['iteration']==3)
assert bind(sensor)['sha256']==saved
checks=json.loads((out/'PAID_CALIBRATION_THEORY_CHECKS.json').read_text(encoding='utf-8'))
assert checks['status']=='PASS' and checks['checks_count']==25
obj=dict(verified_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PASS',inherited_sensor_report_unchanged=True,inputs=[bind(sensor),bind(out/'PAID_CALIBRATION_CONTRACT_AND_PRIOR_ART.txt')],outputs=[bind(p),bind(q),bind(out/'PAID_CALIBRATION_THEORY_CHECKS.json'),bind(root/'work/cross_audit/check_paid_theory.py')],proof_status='Analytic derivations and exact algebra audit; no independent proof review, empirical experiments, or historical-priority certification',publication_recommendation='Technical addendum to sensor I3; standalone paper not justified by current scope')
(out/'PAID_CALIBRATION_THEORY_VERIFICATION.json').write_text(json.dumps(obj,indent=2),encoding='utf-8')
print(json.dumps({'status':'PASS','algebra_checks':checks['checks_count'],'inherited_sensor_report_unchanged':True,'reading_copy':str(q)},indent=2))
