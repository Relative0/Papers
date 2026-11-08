"""Exact course examples. Run with Python 3.10+, no dependencies."""
from itertools import product
from copy import deepcopy
from policy_checker import verify, model_id, Invalid

def certificate(model, roots, nodes, costs):
    return dict(model_id=model_id(model), roots=roots, nodes=nodes,
                claims=dict(zip(('worst','expected','installed'),map(str,costs))))

def rejects(model, cert):
    try: verify(model, cert)
    except Invalid as exc: print('Expected rejection:',exc);return
    raise AssertionError('Corrupted policy unexpectedly accepted')

def main():
    states=list(product((0,1),repeat=3))
    model=dict(alpha=['free']*8,target=[x[1+x[0]] for x in states],
        sensors=[[x[j] for x in states] for j in range(3)],
        execution=['1']*3,installation=['1']*3,prior=['1/8']*8,requires=[[],[],[]])
    nodes={'a':dict(kind='test',sensor=0,branches={'0':'d0','1':'d1'}),
        'd0':dict(kind='test',sensor=1,branches={'0':'zero','1':'one'}),
        'd1':dict(kind='test',sensor=2,branches={'0':'zero','1':'one'}),
        'zero':dict(kind='leaf',answer=0),'one':dict(kind='leaf',answer=1)}
    cert=certificate(model,{'free':'a'},nodes,(2,2,3))
    result=verify(model,cert)
    assert result['costs']=={'worst':'2','expected':'2','installed':'3'}
    print('Address policy:',result['costs'])
    bad=deepcopy(cert);bad['claims']['installed']='2';rejects(model,bad)
    bad=deepcopy(cert);bad['nodes']['zero']['answer']=1;rejects(model,bad)
    gate=dict(alpha=['free']*2,target=[0,1],sensors=[[1,1],[0,1]],
        execution=['0','1'],installation=['1','1'],prior=['1/2','1/2'],requires=[[],[[0,1]]])
    nodes={'g':dict(kind='test',sensor=0,branches={'1':'t'}),
        't':dict(kind='test',sensor=1,branches={'0':'zero','1':'one'}),
        'zero':dict(kind='leaf',answer=0),'one':dict(kind='leaf',answer=1)}
    cert=certificate(gate,{'free':'g'},nodes,(1,1,2))
    result=verify(gate,cert)
    assert result['costs']=={'worst':'1','expected':'1','installed':'2'}
    print('Prerequisite policy:',result['costs'])
    bad=deepcopy(cert);bad['roots']['free']='t';del bad['nodes']['g'];rejects(gate,bad)
    print('PASS: two valid policies and three deliberate corruptions. Optimality is not checked.')

if __name__=='__main__':main()
