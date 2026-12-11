from checker import test
import json
from pathlib import Path
def summarize(width):
    rows=test(width,25,4096,False,False)
    branches=[{'lo':r['lo'],'hi':r['hi'],'components':r['branch']} for r in rows if r['branch']]
    return dict(width=width,step=25,cells=4096,band_count=len(rows),first=rows[0]['lo'],last=rows[-1]['lo'],branch_bands=branches)
if __name__=='__main__':
    import sys
    summary=summarize(int(sys.argv[1]))
    print(json.dumps(summary,indent=2))

