// Replay with Node: node <saved-file>
const tables=["000022000011000011001010","000022000011001010000011","000022001010101000101000","000022010100010100000101","000022010100010100110000","000022010100110000010100","001021000011000011001010","001021000011000011000101","001021000011001010000011","001021000011000101000011","001021001010000011000011","001021001010101000101000","001021000101000011000011","001021101000001010101000","001021101000101000001010","001111000011000011001010","001111001010000011000011","001111001010101000101000","001111010100000101010100","001111010100010100110000","001111110000010100010100"];
const result=(()=>{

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


const rowsByKey=new Map(), allRows=[];
for(let x=0;x<2187;x++){
 let y=x;const k=[];for(let i=0;i<7;i++){k.push(y%3);y=Math.floor(y/3);}
 const g=[[],[],[]];k.forEach((a,i)=>g[a].push(i));
 const cells=g[0].flatMap(a=>g[1].flatMap(b=>g[2].map(c=>49*a+7*b+c)));
 if(!cells.length)continue;
 const r={k:k.join(''),cells,d:12-cells.length};rowsByKey.set(r.k,r);allRows.push(r);
}
const ww=Array.from({length:343},(_,i)=>i).filter(i=>{const a=Math.floor(i/49),b=Math.floor(i/7)%7,c=i%7;return a!==b&&a!==c&&b!==c;});
const index=Array.from({length:343},(_,i)=>allRows.filter(r=>r.cells.includes(i)));
function solve(geom,vals){
 const {limits}=prepare(geom,vals);
 const cap=Array(343).fill(0);ww.forEach(i=>cap[i]=limits.get(i)??1);
 const points=[];
 for(let p=0;p<7;p++){
  const other=[0,1,2,3,4,5,6].filter(i=>i!==p), ch=[];let all=true;
  for(let l=0;l<3;l++){
   const q=[0,1,2].filter(i=>i!==l);
   const es=[];
   for(const [i,lim] of limits){const a=[Math.floor(i/49),Math.floor(i/7)%7,i%7];if(a[l]===p)for(let h=1;h<lim;h++)es.push(pair.findIndex(([j,k])=>other[j]===a[q[0]]&&other[k]===a[q[1]]));}
   const cr=catalog(es);
   if(cr===null){all=false;break;}
   for(const rs of cr){
    const list=rs.map(r=>{const row=Array(7).fill(l);r.aa.forEach(j=>row[other[j]]=q[0]);r.bb.forEach(j=>row[other[j]]=q[1]);return rowsByKey.get(row.join(''));});
    if(list.reduce((s,r)=>s+r.d,0)<=20)ch.push(list);
   }
  }
  if(all)points.push(ch);
 }
 points.sort((a,b)=>a.length-b.length);
 const chosen=[], seen=new Set(), states=new Set();let nodes=0, leaves=0, exactNodes=0;
 const fits=(r)=>r.cells.every(c=>cap[c]>0);
 const dec=(r)=>r.cells.forEach(c=>cap[c]--),inc=(r)=>r.cells.forEach(c=>cap[c]++);
 function exact(d,left){
  if(++nodes>2000000)throw Error('cap');
  exactNodes++;
  let best, total=0;
  for(const i of ww)if(cap[i]){
   total+=cap[i];
   const arr=index[i].filter(r=>r.d<=d&&fits(r));
   if(!arr.length)return null;
   if(!best||arr.length<best.length)best=arr;
  }
  if(!best)return Array.from({length:left},()=> '0000000');
  if(!left||total>12*left||d!==12*left-total)return null;
  for(const r of best){
   dec(r);const w=exact(d-r.d,left-1);inc(r);
   if(w)return [r.k,...w];
  }
  return null;
 }
 function visit(j,d){
  if(++nodes>2000000)throw Error('cap');
  const state=j+'|'+Array.from(seen).sort().join(',');
  if(states.has(state))return null;states.add(state);
  if(j===points.length){leaves++;const w=exact(20-d,20-chosen.length);return w?[...chosen.map(r=>r.k),...w]:null;}
  for(const list of points[j]){
   const add=list.filter(r=>!seen.has(r.k));
   const nd=d+add.reduce((s,r)=>s+r.d,0);
   if(nd>20||chosen.length+add.length>20)continue;
   let h=0;while(h<add.length&&fits(add[h])){dec(add[h]);h++;}
   if(h===add.length){
    for(const r of add){seen.add(r.k);chosen.push(r);}
    const w=visit(j+1,nd);
    if(w)return w;
    for(const r of add){seen.delete(r.k);chosen.pop();}
   }
   while(h)inc(add[--h]);
  }
  return null;
 }
 let ans=null, capped=false;
 try{ans=visit(0,0);}catch(e){if(e.message!=='cap')throw e;capped=true;}
 if(ans){
  if(ans.length!==20)throw Error("wrong witness length");
  const counts=Array(343).fill(0);for(const k of ans)for(const i of rowsByKey.get(k)?.cells??[])counts[i]++;
  for(const i of ww)if(counts[i] !== (limits.get(i)??1))throw Error("witness invalid");
 }
 return {vals,choices:points.map(p=>p.length),nodes,leaves,exactNodes,capped,ans};
}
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


return ['012,012,034,135,236','012,013,014,025,026'].map(g=>{const out=transforms(g).map(v=>solve(g,v)); return {g,n:out.length,remaining:out.filter(x=>x.leaves!==0||x.capped||x.ans).length}});
})();
console.log(JSON.stringify(result));
