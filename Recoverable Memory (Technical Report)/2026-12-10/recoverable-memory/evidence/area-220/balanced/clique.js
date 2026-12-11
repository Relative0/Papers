function catalog(extras){
 const key=extras.slice().sort((a,b)=>a-b).join();
 if(cache.has(key))return cache.get(key);
 const m=Array.from({length:6},(_,j)=>Array.from({length:6},(_,k)=>+(j!==k)));
 for(const i of extras){const [j,k]=pair[i];m[j][k]++;}
 const dd=det(m);
 if(!dd){cache.set(key,null);return null;}
 const cof=m.map((row,j)=>row.map((_,k)=>((j+k)%2?-1:1)*det(m.filter((_,i)=>i!==j).map(r=>r.filter((_,i)=>i!==k)))));
 const weights=Array.from({length:64},(_,mask)=>Array.from({length:64},(_,b)=>0));
 for(let a=1;a<64;a++){
   const bit=a&-a,j=Math.log2(bit), prev=weights[a-bit];
   const single=Array(64).fill(0);
   for(let b=1;b<64;b++){
     const last=b&-b;
     single[b]=single[b-last]+cof[j][Math.log2(last)];
     weights[a][b]=prev[b]+single[b];
   }
 }
 const mask=v=>v.reduce((s,i)=>s|(1<<i),0);
 const candidates=rect.map(r=>({r,a:mask(r.aa),b:mask(r.bb)})).filter(t=>weights[t.a][t.b]===dd);
 const out=[];
 function visit(prefix,tail){
   if(prefix.length===6){out.push(prefix);return;}
   for(let i=0;i<=tail.length-(6-prefix.length);i++){
     const x=tail[i];
     visit([...prefix,x.r],tail.slice(i+1).filter(y=>weights[x.a][y.b]===0&&weights[y.a][x.b]===0));
   }
 }
 visit([],candidates);
 cache.set(key,out);return out;
}
