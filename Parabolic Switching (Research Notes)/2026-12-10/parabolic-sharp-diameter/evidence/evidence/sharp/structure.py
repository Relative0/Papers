"""Coarse structural superset at width 5500 millionths. No optimization over finer bands."""
from checker import test
import json
def word(i):
    return ''.join(str(i//4**p%4) for p in range(4,-1,-1))
def certificate():
    rows=test(5500,200,1024,False,False)
    groups=[dict(low=r["lo"],high=r["hi"],components=[sorted(word(i) for i in g) for _,g in r["branch"]]) for r in rows if r["branch"]]
    expected="01110 01111 10111 11011 11101 11110 11111".split()
    assert len(rows)==208 and [g['low'] for g in groups]==[-18200,-18000]
    assert all(g['components']==[expected] for g in groups)
    return dict(cells=1024,step=200,width=5500,band_width=5700,bands=len(rows),groups=groups)
if __name__=="__main__": print(json.dumps(certificate(),indent=2))

