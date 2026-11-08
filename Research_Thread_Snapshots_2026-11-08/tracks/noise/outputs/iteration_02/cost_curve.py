from frontier import *
cache={};segments=[]
delta=F(1,50)
def get(x):
    if x not in cache:cache[x]=min_samples(3,delta,x)
    return cache[x]
def split(a,b):
    assert len(cache)<60
    aa,bb=get(a),get(b);va=aa['max_expected_samples'];vb=bb['max_expected_samples']
    sa=-sum(aa['dual']['gamma']);sb=-sum(bb['dual']['gamma'])
    if vb==va+sa*(b-a) or va==vb+sb*(a-b):
        slope=(vb-va)/(b-a);wit=aa if sa==slope else bb
        segments.append({'left':a,'right':b,'intercept':va-slope*a,'slope':slope,'dual':wit['dual']});return
    x=(vb-sb*b-va+sa*a)/(sa-sb)
    assert a<x<b
    get(x);split(a,x);split(x,b)
split(F(463,1125),F(2,3))
merged=[]
for seg in segments:
    if merged and (seg['intercept'],seg['slope'])==(merged[-1]['intercept'],merged[-1]['slope']):merged[-1]['right']=seg['right']
    else:merged.append(dict(seg))
payload={'horizon':3,'risk_cap':delta,'infeasible_below':F(463,1125),'zero_cost_at_and_above':F(2,3),'segments':merged,'knots':[cache[d] for d in sorted(cache)]}
Path(__file__).with_name('cost_curve_n3.json').write_text(json.dumps(encode(payload),indent=2)+'\n')
print(json.dumps(encode([{k:v for k,v in s.items() if k!='dual'} for s in merged])))
