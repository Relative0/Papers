"""Independent explicit-table policy verifier. Does not import an optimizer.

Canonical certificates contain precisely nodes/edges used by feasible states.
All feasible states count, including those of zero prior probability.
"""
from fractions import Fraction as Q
import hashlib,json

class Invalid(ValueError):pass
def need(test,message):
    if not test:raise Invalid(message)
def rational(s):
    need(type(s) is str,'rational must be an exact string')
    try:return Q(s)
    except (ValueError,ZeroDivisionError):raise Invalid('invalid rational')
def model_id(model):
    return hashlib.sha256(json.dumps(model,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def verify(model,cert):
    need(set(model)=={'alpha','target','sensors','execution','installation','prior','requires'},'model fields')
    n=len(model['target']);m=len(model['sensors'])
    need(n>0 and len(model['alpha'])==n and len(model['prior'])==n,'state dimensions')
    need(all(type(a) is str for a in model['alpha']),'alpha labels must be strings')
    need(all(type(f) is int for f in model['target']),'target labels must be integers')
    need(all(len(s)==n and all(type(v) is int and v in (0,1) for v in s) for s in model['sensors']),'sensor table')
    need(len(model['execution'])==m and len(model['installation'])==m and len(model['requires'])==m,'sensor dimensions')
    c=list(map(rational,model['execution']));a=list(map(rational,model['installation']));p=list(map(rational,model['prior']))
    need(all(v>=0 for v in c+a+p) and sum(p)==1,'prices/prior')
    for req in model['requires']:
        need(type(req) is list,'prerequisite list')
        for pair in req:
            need(type(pair) is list and len(pair)==2,'prerequisite pair')
            j,v=pair
            need(type(j) is int and 0<=j<m and type(v) is int and v in (0,1),'prerequisite values')
    need(set(cert)=={'model_id','roots','nodes','claims'},'certificate fields; optimality is not a verified claim')
    need(cert['model_id']==model_id(model),'model identity mismatch')
    roots,nodes=cert['roots'],cert['nodes']
    need(type(roots) is dict and set(roots)==set(model['alpha']),'initial observation roots')
    need(type(nodes) is dict and nodes and all(type(k) is str for k in nodes),'node map')
    for node in nodes.values():
        need(type(node) is dict,'node record')
        if node.get('kind')=='leaf':
            need(set(node)=={'kind','answer'} and type(node['answer']) is int,'leaf schema')
        else:
            need(set(node)=={'kind','sensor','branches'} and node['kind']=='test','test schema')
            j=node['sensor'];bs=node['branches']
            need(type(j) is int and 0<=j<m,'unknown sensor')
            need(type(bs) is dict and set(bs)<= {'0','1'},'branch schema')
            need(all(type(v) is str and v in nodes for v in bs.values()),'branch destination')
    need(all(type(r) is str and r in nodes for r in roots.values()),'root destination')
    used=set();reached=set();edges=set();costs=[];traces=[]
    for x in range(n):
        at=roots[model['alpha'][x]];history={};seen=set();price=Q(0);trace=[]
        while True:
            need(at not in seen,'cycle');seen.add(at);reached.add(at)
            node=nodes[at]
            if node['kind']=='leaf':
                need(node['answer']==model['target'][x],f'wrong answer in state {x}')
                break
            j=node['sensor']
            need(j not in history,'repeated test on path')
            need(all(history.get(k)==v for k,v in model['requires'][j]),f'prerequisite for sensor {j} not executed/satisfied')
            value=model['sensors'][j][x];key=str(value)
            need(key in node['branches'],f'missing feasible branch in state {x}')
            edges.add((at,key));history[j]=value;used.add(j);price+=c[j]
            trace.append([at,j,value]);at=node['branches'][key]
        costs.append(price);traces.append(trace)
    need(reached==set(nodes),'unreachable stored node; prune canonical certificate')
    expected_edges={(k,v) for k,node in nodes.items() if node['kind']=='test' for v in node['branches']}
    need(edges==expected_edges,'unreachable stored branch; omit it')
    actual={'worst':str(max(costs)),'expected':str(sum(q*v for q,v in zip(p,costs))),
            'installed':str(sum((a[j] for j in used),Q(0)))}
    need(type(cert['claims']) is dict and set(cert['claims'])==set(actual),'cost claim fields')
    for key in actual:need(rational(cert['claims'][key])==Q(actual[key]),f'incorrect {key} cost')
    return {'valid':True,'costs':actual,'per_state_costs':list(map(str,costs)),
            'installed_sensors':sorted(used),'state_traces':traces,
            'optimality':'not checked','states_checked':n}
