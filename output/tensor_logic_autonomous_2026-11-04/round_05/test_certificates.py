"""Hand-designed policies and deliberate corruptions, independent of solvers."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import json
from policy_checker import verify,Invalid,model_id
HERE=Path(__file__).resolve().parent
def cert(model,roots,nodes,w,e,i):
    return {'model_id':model_id(model),'roots':roots,'nodes':nodes,'claims':dict(worst=w,expected=e,installed=i)}
def leaf(a):return dict(kind='leaf',answer=a)
def test(j,**branches):return dict(kind='test',sensor=j,branches=branches)
def main():
    states=list(product((0,1),repeat=3))
    model=dict(alpha=['a']*8,target=[x[1+x[0]] for x in states],sensors=[[x[j] for x in states] for j in range(3)],
               execution=['1']*3,installation=['2','3','5'],prior=['1']+['0']*7,requires=[[],[],[]])
    policy=cert(model,{'a':'r'},{'r':test(0,**{'0':'d0','1':'d1'}),
                'd0':test(1,**{'0':'f','1':'t'}),'d1':test(2,**{'0':'f','1':'t'}),'f':leaf(0),'t':leaf(1)},'2','2','10')
    gate=dict(alpha=['a','a'],target=[0,1],sensors=[[1,1],[0,1]],execution=['0','2'],installation=['7','11'],prior=['1','0'],requires=[[],[[0,1]]])
    gated=cert(gate,{'a':'g'},{'g':test(0,**{'1':'t'}),'t':test(1,**{'0':'f','1':'y'}),'f':leaf(0),'y':leaf(1)},'2','2','18')
    free=dict(alpha=['a','b'],target=[0,1],sensors=[],execution=[],installation=[],prior=['1/2','1/2'],requires=[])
    freecert=cert(free,{'a':'f','b':'t'},{'f':leaf(0),'t':leaf(1)},'0','0','0')
    uneven=dict(alpha=['a']*3,target=[0,0,1],sensors=[[0,1,1],[0,0,1]],execution=['2','3'],installation=['4','7'],prior=['1/2','1/4','1/4'],requires=[[],[]])
    uneven_cert=cert(uneven,{'a':'r'},{'r':test(0,**{'0':'f','1':'s'}),'s':test(1,**{'0':'f','1':'t'}),'f':leaf(0),'t':leaf(1)},'5','7/2','11')
    # Deliberately suboptimal fixed-order policy: acceptance must not imply optimality.
    nodes={}
    def full(prefix):
        key='n'+''.join(map(str,prefix))
        if len(prefix)==3:nodes[key]=leaf(prefix[1+prefix[0]])
        else:nodes[key]=test(len(prefix),**{str(v):full(prefix+[v]) for v in (0,1)})
        return key
    expensive=cert(model,{'a':full([])},nodes,'3','3','10')
    positives=[('address',model,policy),('zero_cost_unlock',gate,gated),('sunk_alpha',free,freecert),('unequal_objectives',uneven,uneven_cert),('valid_suboptimal',model,expensive)]
    accepted={name:verify(m,c) for name,m,c in positives}
    bad=[]
    def corrupt(name,m,c,fn):
        altered=deepcopy(c);fn(altered);bad.append((name,m,altered))
    corrupt('zero_prior_wrong_leaf',model,policy,lambda c:c['nodes']['t'].update(answer=0))
    corrupt('zero_prior_missing_branch',model,policy,lambda c:c['nodes']['d1']['branches'].pop('1'))
    corrupt('wrong_branch_destination',model,policy,lambda c:c['nodes']['d0']['branches'].update({'1':'f'}))
    for k in ('worst','expected','installed'):
        corrupt('forged_'+k,uneven,uneven_cert,lambda c,k=k:c['claims'].update({k:'0'}))
    corrupt('unknown_sensor',model,policy,lambda c:c['nodes']['r'].update(sensor=99))
    corrupt('cycle',model,policy,lambda c:c['nodes']['r']['branches'].update({'0':'r'}))
    corrupt('prerequisite_bypass',gate,gated,lambda c:c['roots'].update(a='t'))
    corrupt('forged_prerequisite_field',gate,gated,lambda c:c['nodes']['t'].update(requires=[]))
    corrupt('missing_alpha_root',free,freecert,lambda c:c['roots'].pop('b'))
    corrupt('unknown_branch',model,policy,lambda c:c['nodes']['r']['branches'].update({'0':'missing'}))
    corrupt('unreachable_extra_leaf',gate,gated,lambda c:c['nodes'].update(extra=leaf(99)))
    corrupt('unreachable_extra_branch',gate,gated,lambda c:c['nodes']['g']['branches'].update({'0':'f'}))
    corrupt('unsupported_optimality',model,policy,lambda c:c.update(optimal=True))
    altered_model=deepcopy(gate);altered_model['requires']=[[],[]]
    bad.append(('different_model_digest',altered_model,gated))
    impossible=deepcopy(gate)
    impossible.update(alpha=['a']*4,target=[0,1,0,1],sensors=[[0,0,1,1],[0,1,0,1]],prior=['0','0','1/2','1/2'])
    doomed=deepcopy(gated);doomed['model_id']=model_id(impossible)
    doomed['nodes']['g']['branches']['0']='t'
    bad.append(('zero_prior_infeasible_prerequisite',impossible,doomed))
    missing=deepcopy(doomed);missing['nodes']['g']['branches'].pop('0')
    bad.append(('zero_prior_feasible_branch_omitted',impossible,missing))
    # Same observed bit tested twice under distinct node IDs is rejected independently of cycles.
    def repeated(c):
        c['nodes']['again']=test(0,**{'0':'d0'});c['nodes']['r']['branches']['0']='again'
    corrupt('repeat_zero_information_test',model,policy,repeated)
    rejected=[]
    for name,m,c in bad:
        try:verify(m,c)
        except Invalid as e:rejected.append({'name':name,'reason':str(e)})
        else:raise AssertionError(name)
    fixtures={'valid':[dict(name=n,model=m,certificate=c) for n,m,c in positives],
              'invalid':[dict(name=n,model=m,certificate=c) for n,m,c in bad]}
    (HERE/'certificate_fixtures.json').write_text(json.dumps(fixtures,indent=2)+'\n',encoding='utf-8')
    out={'status':'PASS','accepted':accepted,'rejected':rejected,'validity_is_not_optimality':True}
    (HERE/'certificate_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','valid_cases':len(accepted),'corruptions_rejected':len(rejected)},indent=2))
if __name__=='__main__':main()
