"""Cache pure functions of local inputs. Emitted rows use the original catalogue format."""
from pathlib import Path
def optimize(src):
    def swap(old,new):
        nonlocal src
        if old not in src:raise ValueError(old)
        src=src.replace(old,new,1)
    swap('function prepare(geom,vals)', 'const localColumns=new Map(), packedChoices=new WeakMap();\nfunction prepare(geom,vals)')
    swap('function columns(p,extended=false){','''function columns(p,extended=false){
   const key=p+';'+extended+';'+extras.filter(a=>a.includes(p)).map(word).sort((a,b)=>a-b).join(',');
   if(localColumns.has(key))return localColumns.get(key);''')
    swap('if(extended&&es.length&&rr===null)return null;', 'if(extended&&es.length&&rr===null){localColumns.set(key,null);return null;}')
    swap('  return out;\n }\n return {deg,columns', '  localColumns.set(key,out);return out;\n }\n return {deg,columns')
    swap('for(let i=0;i<choices.length;i++)choices[i]=choices[i].map(rs=>rs.map(r=>{','''for(let i=0;i<choices.length;i++){
  const raw=choices[i];if(packedChoices.has(raw)){choices[i]=packedChoices.get(raw);continue;}
  choices[i]=raw.map(rs=>rs.map(r=>{''')
    swap(' }));\n const seen=new Set();',' }));packedChoices.set(raw,choices[i]);}\n const seen=new Set();')
    return src
if __name__=='__main__':
    import sys
    p=Path(__file__).resolve().parent
    original=next((p/'source').glob('*0934-replay.js'))
    with __import__('tempfile').TemporaryDirectory() as tmp:
        js=Path(tmp)/'cached.js';js.write_text(optimize(original.read_text()))
        __import__('subprocess').run(['node',str(js),*sys.argv[1:]],check=True)
