"""Replay original orientation and slice catalogues with an independent integer join."""
import subprocess,tempfile,sys,json
from pathlib import Path
from cached import optimize
d=Path(__file__).resolve().parent
source=next((d/'source').glob('*0934-replay.js'))
strong='--all-points' in sys.argv
alternate='--cliques' in sys.argv
args=[a for a in sys.argv[1:] if a not in ('--all-points','--cliques')]
original=source.read_text()
if alternate:
    from clique_runner import rewrite
    original=rewrite(original)
src=optimize(original).replace('const groups={four,panel,','const groups={three:geoms.filter(g=>g.distinct===3),four,panel,')
src=src[:src.index('for(const g of groups[mode].slice')]+'''
const ids=new WeakMap();let count=0;
function emit(g,v,points,tag){
 const {columns,limits}=prepare(g.geom,v);
 const selected=g.degreeTwo;
 const lists=points.map(([p,extended])=>columns(p,extended)).filter(a=>a!==null).sort((a,b)=>a.length-b.length);
 const indices=lists.map(rs=>{
  if(!ids.has(rs)){
   const id=count++;ids.set(rs,id);
   console.log('L',id,rs.length,rs.map(rows=>rows.map(r=>parseInt(r,3)).join(' ')).join(' '));
  }
  return ids.get(rs);
 });
 const extras=[...limits].flatMap(([word,n])=>Array(n-1).fill(word));
 if(extras.length!==10)throw Error('wrong area');
 console.log(tag,extras.join(' '),indices.length,indices.join(' '));
}
for(const g of groups[mode].slice(start,stop)){
 console.log('G',g.geom);
 const deg=Array(7).fill(0);for(const t of g.geom.split(','))for(const x of t)deg[x]++;
 const base=deg.flatMap((d,i)=>d===1?[[i,false]]:[]);
 for(const v of transforms(g.geom)){
  emit(g,v,base.concat(g.degreeTwo.map(p=>[p,true])),'T');
  if(g.d===5)emit(g,v,base.concat([[0,true]]),'S');
 }
 console.log('E');
}
'''
if strong:
    src=src.replace("if(g.d===5)emit", "emit(g,v,deg.map((d,p)=>[p,true]),'A'); if(g.d===5)emit")
with tempfile.TemporaryDirectory() as t:
    p=Path(t)/'queries.js';p.write_text(src)
    exe=Path(t)/'check';subprocess.run(['g++','-std=c++17','-O3',str(d/'join.cpp'),'-o',str(exe)],check=True)
    with subprocess.Popen(['node',str(p),*args],stdout=subprocess.PIPE) as queries:
        result=subprocess.run([str(exe)],stdin=queries.stdout,check=True,text=True,stdout=subprocess.PIPE,timeout=720)
        assert queries.wait(timeout=20)==0
for line in result.stdout.splitlines():
    left,right=line.split('|');g,n,b,c,*ix=left.split()
    deg=[g.count(str(i)) for i in range(7)]
    print(json.dumps(dict(geom=g,classes=int(n),d=deg.count(1),**({'all_point_survivor_indices':list(map(int,ix))} if strong else {}),weak_indices=list(map(int,right.split())),pass_count=int(b),extendedStar=int(c) if deg.count(1)==5 else None)))
