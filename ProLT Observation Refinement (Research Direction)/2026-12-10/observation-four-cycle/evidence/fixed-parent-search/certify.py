"""Construct chain and integral link certificates from raw covers for the smallest witness."""
from pathlib import Path
import os,json,sys
from search import D,closure,replay,links
import independent,audit_certificate
from orders import quotient

def main():
    graph=json.loads((D/'graph.json').read_text())
    near=json.loads((D/'neighbors.json').read_text())
    nodes=graph['nodes'];hits=[h for row in near['rows'] for h in row['hits']]
    best=min(range(len(nodes)),key=lambda i:len(nodes[i]['model']['allowed_bits']))
    parent=best if not hits else hits[0]['parent']
    path=[];idx=parent
    while nodes[idx]['parent'] is not None:
        n=nodes[idx];path.append(dict(pair=n['merge'],child=idx));idx=n['parent']
    path.reverse()
    raw=json.loads((D/'inputs/endpoint-raw.json').read_text())
    for step in path:
        vs=sorted(raw['allowed_bits']);r=closure(vs,raw['covers'])
        a,b=step['pair'];vs,r=quotient(vs,r,a,b)
        raw=dict(allowed_bits={v:raw['allowed_bits'][v] for v in vs},covers=[list(e) for e in replay.covers(vs,r)])
        assert raw==nodes[step['child']]['model']
    if hits:
        from neighbors import variants
        h=hits[0];v=h['removed'];vs=sorted(set(raw['allowed_bits'])-{v})
        rel=closure(sorted(raw['allowed_bits']),raw['covers'])
        r=next(s for e,s in variants(vs,{e for e in rel if v not in e}) if e==h['edit'])
        raw=dict(allowed_bits={x:raw['allowed_bits'][x] for x in vs},covers=[list(e) for e in replay.covers(vs,r)])
        assert raw==h['model']
        path.append(dict(deleted=v,edit=h['edit']))
    out=D/'witness';out.mkdir(exist_ok=True);os.chdir(out);replay.ROOT=out
    replay.write('best-raw.json',raw);replay.write('path.json',path)
    result=replay.replay(raw,'best');linkdata=links.run('best',raw)
    alt=independent.reduce_raw(raw);audit=audit_certificate.verify('best','best-raw.json')
    assert abs(result['multiplier'])==abs(alt['signed_coefficient'])==2
    assert alt['shape']==[(4,2),(5,4)] and alt['filtration_drop']==2
    assert len(linkdata)==9 and audit['refined_reduced_F2_betti']=={2:1,3:1}
    assert len(result['contraction'])==len(raw['allowed_bits'])-1
    replay.write('audit.json',dict(alternate=alt,audit=audit,links=linkdata))
    print('certified',result['states'],result['world_count'],'multipliers',result['multiplier'],alt['signed_coefficient'])
if __name__=='__main__':main()
