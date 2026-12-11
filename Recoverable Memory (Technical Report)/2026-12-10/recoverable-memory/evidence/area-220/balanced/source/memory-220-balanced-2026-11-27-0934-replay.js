
const ps=(a)=>a.length?a.flatMap((x,i)=>ps(a.filter((_,j)=>i!==j)).map(p=>[x,...p])):[[]];
const labs=ps([0,1,2]);
const n=6, pair=[];
for(let j=0;j<n;j++)for(let k=0;k<n;k++)if(j!==k)pair.push([j,k]);
const rect=[];
for(let a=1;a<64;a++)for(let b=1;b<64;b++)if(!(a&b)){
 const aa=[],bb=[];for(let j=0;j<6;j++){if((a>>j)&1)aa.push(j);if((b>>j)&1)bb.push(j);}
 const cells=pair.flatMap(([j,k],i)=>((a>>j)&1)&&((b>>k)&1)?[i]:[]);
 rect.push({aa,bb,cells});
}
const det=(a)=>a.length===1?a[0][0]:a[0].reduce((s,x,i)=>!x?s:s+(i%2?-1:1)*x*det(a.slice(1).map(r=>r.filter((_,j)=>j!==i))),0);
const cache=new Map();
function catalog(extras){
 const key=extras.slice().sort((a,b)=>a-b).join();if(cache.has(key))return cache.get(key);
 const m=Array.from({length:6},(_,j)=>Array.from({length:6},(_,k)=>+(j!==k)));
 for(const i of extras){const [j,k]=pair[i];m[j][k]++;}
 const dd=det(m);if(!dd)return null;
 const cof=m.map((r,j)=>r.map((_,k)=>((j+k)%2?-1:1)*det(m.filter((_,i)=>i!==j).map(row=>row.filter((_,i)=>i!==k)))));
 const cand=rect.filter(({aa,bb})=>aa.reduce((s,j)=>s+bb.reduce((t,k)=>t+cof[j][k],0),0)===dd);
 const by=pair.map((_,i)=>cand.filter(r=>r.cells.includes(i)));
 const rem=pair.map(([j,k])=>m[j][k]), out=[];
 function visit(used){
  if(used.length===6){if(rem.every(x=>!x))out.push(used);return;}
  let arr;
  for(let i=0;i<30;i++)if(rem[i]){
   const a=by[i].filter(r=>!used.includes(r)&&r.cells.every(c=>rem[c]));
   if(!a.length)return;
   if(!arr||a.length<arr.length)arr=a;
  }
  if(!arr)return;
  for(const r of arr){r.cells.forEach(c=>rem[c]--);visit([...used,r]);r.cells.forEach(c=>rem[c]++);}
 }
 visit([]);
 const final=[...new Map(out.map(rs=>[rs.map(r=>rect.indexOf(r)).sort((a,b)=>a-b).join(),rs])).values()];
 cache.set(key,final);return final;
}
function prepare(geom,vals){
 const tris=[...new Set(geom.split(','))], deg=Array(7).fill(0);
 for(const t of geom.split(','))for(const p of t)deg[+p]++;
 const extras=tris.flatMap(t=>labs.map(q=>q.map(j=>+t[j]))).flatMap((a,i)=>Array.from({length:+vals[i]},()=>a));
 const word=a=>49*a[0]+7*a[1]+a[2];
 const limits=new Map();for(const a of extras)limits.set(word(a),(limits.get(word(a))??1)+1);
 function columns(p,extended=false){
  const other=[0,1,2,3,4,5,6].filter(i=>i!==p), out=[];
  for(let l=0;l<3;l++){
   const q=[0,1,2].filter(i=>i!==l);
   const es=extras.filter(a=>a[l]===p).map(a=>pair.findIndex(([j,k])=>other[j]===a[q[0]]&&other[k]===a[q[1]]));
   const rr=es.length?catalog(es):null;
   if(extended&&es.length&&rr===null)return null;
   if(rr!==null)for(const rs of rr)out.push(rs.map(r=>{const row=Array(7).fill(l);r.aa.forEach(j=>row[other[j]]=q[0]);r.bb.forEach(j=>row[other[j]]=q[1]);return row.join('');}));
  }
  return out;
 }
 return {deg,columns,limits,word};
}

const rowCache=new Map(), guard=Array.from({length:343},(_,i)=>8n<<BigInt(4*i)).reduce((a,b)=>a|b);
const off=Array.from({length:343},(_,i)=>1n<<BigInt(4*i));
const base=off.reduce((a,b)=>a+b*6n,0n);
function search(geom,vals,extra=[]){
 const {deg,columns,limits,word}=prepare(geom,vals);
 const points=deg.flatMap((d,p)=>d===1?[p]:[]).concat(extra);
 const choices=points.map(p=>columns(p,extra.includes(p))).filter(v=>v!==null).sort((a,b)=>a.length-b.length);
 if(choices.some(x=>!x.length))return false;
 let start=base;for(const [a,l] of limits)start-=off[a]*BigInt(l-1);
 for(let i=0;i<choices.length;i++)choices[i]=choices[i].map(rs=>rs.map(r=>{
  if(!rowCache.has(r)){
   const g=[[],[],[]];[...r].forEach((v,j)=>g[+v].push(j));
   const cells=g[0].flatMap(i=>g[1].flatMap(j=>g[2].map(k=>word([i,j,k]))));
   rowCache.set(r,{m:cells.reduce((s,a)=>s|off[a],0n),d:12-cells.length,r});
  }
  return rowCache.get(r);
 }));
 const seen=new Set();
 function join(i,d,state){
  if(i===choices.length)return true;
  for(const rs of choices[i]){
   const add=rs.filter(r=>!seen.has(r.r));if(seen.size+add.length>20)continue;
   let dn=d, z=state;for(const r of add){dn+=r.d;z+=r.m;}
   if(dn>20||(z&guard))continue;
   add.forEach(r=>seen.add(r.r));if(join(i+1,dn,z))return true;add.forEach(r=>seen.delete(r.r));
  }
  return false;
 }
 return join(0,0,start);
}
const profile=["012,012,012,013,456","012,012,012,034,056","012,012,012,034,156","012,012,012,034,356","012,012,012,345,346","012,012,013,013,456","012,012,013,456,456","012,012,034,034,056","012,012,034,034,156","012,012,034,356,356"];
const sign=p=>p.reduce((s,u,i)=>s+p.slice(i+1).filter(v=>v<u).length,0)%2;
const compose=(k,n)=>n===1?[[k]]:Array.from({length:k+1},(_,i)=>compose(k-i,n-1).map(v=>[i,...v])).flat();
const pointPerms=ps([0,1,2,3,4,5,6]);
function transforms(geom) {
 const ts=geom.split(','), distinct=[...new Set(ts)], mult=distinct.map(x=>ts.filter(y=>y===x).length);
 const st=pointPerms.filter(p=>ts.map(t=>[...t].map(j=>p[+j]).sort().join('')).sort().join()===geom);
 const words=distinct.flatMap(t=>labs.map(q=>q.map(j=>t[j]).join('')));
 const ix=new Map(words.map((v,i)=>[v,i]));
 const maps=st.flatMap(p=>labs.map(q=>words.map(w=>ix.get(q.map(j=>p[+w[j]]).join('')))));
 const vs=mult.map(k=>compose(k,3).flatMap(u=>compose(k,3).map(v=>{
   let i=0,j=0;return labs.map(p=>sign(p)?v[j++]:u[i++]);
 })));
 const result=[], seen=new Set();let count=0;
 function visit(k,t) {
  if(k<vs.length){for(const x of vs[k])visit(k+1,t.concat(x));return;}
  count++;const id=t.join('');if(seen.has(id))return;
  result.push(id);for(const f of maps)seen.add(f.map(j=>t[j]).join(''));
 }
 visit(0,[]);if(count!==seen.size)throw Error('Orbit not closed');return result;
}


const tris=[];
for(let i=0;i<7;i++)for(let j=i+1;j<7;j++)for(let k=j+1;k<7;k++)tris.push(''+i+j+k);
const renamed=pointPerms.map(p=>tris.map(t=>[...t].map(i=>p[i]).sort().join('')));
const done=new Set(), geoms=[];
function visitGeoms(min, stack){
 if(stack.length<5){for(let i=min;i<tris.length;i++)visitGeoms(i,[...stack,i]);return;}
 const geom=stack.map(i=>tris[i]).join(',');
 if(done.has(geom))return;
 for(const p of renamed)done.add(stack.map(i=>p[i]).sort().join(','));
 if(new Set(geom.replaceAll(',','')).size!==7)return;
 const ts=geom.split(','), deg=Array(7).fill(0);
 for(const t of ts)for(const p of t)deg[p]++;
 geoms.push({geom,distinct:new Set(stack).size,d:deg.filter(x=>x===1).length,degreeTwo:deg.flatMap((x,i)=>x===2?[i]:[])});
}
visitGeoms(0,[]);
if(done.size!==575757||geoms.length!==150)throw Error('Wrong number of geometries');
const five=geoms.filter(g=>g.distinct===5);
const panel=five.filter((g,i)=>i===five.findIndex(x=>x.d===g.d));
const mode=process.argv[2]??'panel';
const four=geoms.filter(g=>g.distinct===4);
if(four.length!==46||five.length!==94)throw Error('Wrong multiplicity profile');
const groups={four,panel,star:five.filter(g=>g.d===5),five};
if(!Object.hasOwn(groups,mode))throw Error('Mode must be four, panel, star, or five');
const start=Number(process.argv[3]??0);
const stop=Number(process.argv[4]??groups[mode].length);
if(!Number.isInteger(start)||!Number.isInteger(stop)||start<0||stop<start||stop>groups[mode].length)throw Error('Invalid geometry range');
for(const g of groups[mode].slice(start,stop)){
 const vals=transforms(g.geom);
 const pass=vals.filter(v=>search(g.geom,v,g.degreeTwo));
 const extendedStar=g.d===5?pass.filter(v=>search(g.geom,v,[0])):null;
 console.log(JSON.stringify({...g,classes:vals.length,pass:pass.length,sample:pass.slice(0,3),extendedStar:extendedStar?.length??null}));
}
