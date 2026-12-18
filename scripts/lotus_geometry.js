/* step-37 · 盛開蓮花 · 九蓮子 · 幾何單一真源
   HTML 頁內嵌本檔同一份 buildGeometry()；Node 匯出給 SVG 對照板與門復用。
   純線段 / 三角面，零圓橢圓原語、零 3D 庫。 */
const LOTUS_DEFAULT = {layers:4,count:12,open:0.55,curl:0.4,pod:1.0,seed:1.0,grad:1.0,palette:'pink',n:32};
const LOTUS_PALETTES = {
  pink  :{root:'#c2185b',tip:'#f8bbd0',glow:'#fff2f6',pod:'#7fae5a',podTop:'#8dbd64',seed:'#e9d8a6',stem:'#6f9a4a'},
  white :{root:'#9fb98a',tip:'#ffffff',glow:'#f2fff0',pod:'#7fae5a',podTop:'#93c46a',seed:'#e4e0b0',stem:'#6f9a4a'},
  gold  :{root:'#b8860b',tip:'#ffe9a8',glow:'#fff8e0',pod:'#8a9a3f',podTop:'#a6b455',seed:'#f0d98a',stem:'#7a8a3f'},
  sunset:{root:'#e53935',tip:'#ffcc80',glow:'#fff0d8',pod:'#6f9a4a',podTop:'#8dbd64',seed:'#e9d8a6',stem:'#6f9a4a'},
  lotus :{root:'#8e24aa',tip:'#f48fb1',glow:'#fce4ec',pod:'#7fae5a',podTop:'#8dbd64',seed:'#e9d8a6',stem:'#6f9a4a'}
};
function nineGrid(pod,seed){
  const spacing=0.26*pod, sr=0.11*seed, out=[];
  for(let r=0;r<3;r++)for(let c=0;c<3;c++)
    out.push({id:r*3+c+1,row:r,col:c,x:(c-1)*spacing,y:(r-1)*spacing,
             z:1.94+sr*0.5,sr:sr,holeR:[sr*0.9,sr*1.15]});
  return out;
}
function buildGeometry(P,n){
  const segs=[],faces=[],TAU=Math.PI*2;
  const push=(a,b,k,g,sh)=>segs.push([a,b,k,g,sh]);
  const tri=(a,b,c,k,sh)=>faces.push([a,b,c,k,sh]);
  const nRing=Math.max(6,Math.round(n));
  const m=Math.max(2,Math.floor(n/8)), T=8;
  const L=P.layers;
  // ---- 花瓣（貝塞爾輪廓近似 → 線段網格 + 三角面）----
  const petalCount=[];
  for(let Li=0;Li<L;Li++){
    const frac=L===1?1:Li/(L-1);
    const cnt=Math.round(P.count*(0.6+0.4*frac));
    petalCount.push(cnt);
    const len=1.5+0.9*frac, wid=0.5+0.28*frac, ringR=0.35+0.55*frac;
    const tilt=(0.20+1.05*frac)+(1-frac)*(1-P.open)*0.5-P.curl*0.35*(1-frac);
    const baseZ=0.9+(1-frac)*0.35, st=Math.sin(tilt), ct=Math.cos(tilt);
    for(let i=0;i<cnt;i++){
      const a=i/cnt*TAU+Li*0.3, ca=Math.cos(a), sa=Math.sin(a), G=[];
      for(let ti=0;ti<=T;ti++){
        const t=ti/T;
        const hw=wid*0.9*Math.pow(Math.sin(Math.PI*t),0.62)*(1-0.25*t);
        const rad=ringR+len*st*t, cz=baseZ+len*ct*t+P.curl*len*0.18*t*t, row=[];
        for(let si=0;si<m;si++){
          const s=m===1?0:(-1+2*si/(m-1));
          const ridge=Math.cos(s*Math.PI/2)*0.06*Math.sin(Math.PI*t);
          row.push([ca*rad-sa*s*hw, sa*rad+ca*s*hw, cz+ridge]);
        }
        G.push(row);
      }
      for(let si=0;si<m;si++)for(let ti=0;ti<T;ti++)push(G[ti][si],G[ti+1][si],'petal',Li,ti/T);
      for(let ti=0;ti<=T;ti++)for(let si=0;si<m-1;si++)push(G[ti][si],G[ti][si+1],'petalRib',Li,ti/T);
      for(let ti=0;ti<T;ti++)for(let si=0;si<m-1;si++){
        tri(G[ti][si],G[ti+1][si],G[ti+1][si+1],'petal',Li,ti/T);
        tri(G[ti][si],G[ti+1][si+1],G[ti][si+1],'petal',Li,ti/T);
      }
    }
  }
  // ---- 蓮蓬 ----
  const pod=P.pod, zBot=1.20, zTop=1.90, rBot=0.15*pod, rTop=0.62*pod, levels=5;
  let prev=[];
  for(let li=0;li<levels;li++){
    const z=zBot+(zTop-zBot)*li/(levels-1), r=rBot+(rTop-rBot)*li/(levels-1);
    const rg=[];for(let k=0;k<nRing;k++){const q=k/nRing*TAU;rg.push([r*Math.cos(q),r*Math.sin(q),z]);}
    for(let k=0;k<nRing;k++)push(rg[k],rg[(k+1)%nRing],'pod',0,li/(levels-1));
    const step=Math.max(1,Math.floor(nRing/8));
    if(prev.length)for(let k=0;k<nRing;k+=step)push(prev[k],rg[k],'podMer',0,li/(levels-1));
    if(li>0)for(let k=0;k<nRing;k++)tri(prev[k],prev[(k+1)%nRing],rg[(k+1)%nRing],'pod',0,li/(levels-1)),
                                        tri(prev[k],rg[(k+1)%nRing],rg[k],'pod',0,li/(levels-1));
    prev=rg;
  }
  for(let k=0;k<nRing;k+=Math.max(1,Math.floor(nRing/8)))push([0,0,zTop],prev[k],'podTop',0,1);
  for(let k=0;k<nRing;k++)tri([0,0,zTop],prev[k],prev[(k+1)%nRing],'podTop',0,1);
  // ---- 九宮格蓮子（3×3 = 9）----
  const seeds=nineGrid(pod,P.seed), srN=Math.max(6,Math.round(nRing/4));
  for(const sd of seeds){
    for(const rr of sd.holeR){
      const rg=[];for(let k=0;k<srN;k++){const q=k/srN*TAU;rg.push([sd.x+rr*Math.cos(q),sd.y+rr*Math.sin(q),1.905]);}
      for(let k=0;k<srN;k++)push(rg[k],rg[(k+1)%srN],'hole',sd.id,0.5);
    }
    const lat=[];
    for(let li=0;li<5;li++){
      const ph=Math.PI*(li+0.5)/5, rr=sd.sr*Math.sin(ph), zz=sd.z+sd.sr*0.82*Math.cos(ph);
      const rg=[];for(let k=0;k<srN;k++){const q=k/srN*TAU;rg.push([sd.x+rr*Math.cos(q),sd.y+rr*Math.sin(q),zz]);}
      lat.push(rg);
      for(let k=0;k<srN;k++)push(rg[k],rg[(k+1)%srN],'seed',sd.id,li/4);
      if(li>0){
        for(let k=0;k<srN;k+=2)push(lat[li-1][k],rg[k],'seedMer',sd.id,li/4);
        for(let k=0;k<srN;k++)tri(lat[li-1][k],lat[li-1][(k+1)%srN],rg[(k+1)%srN],'seed',sd.id,li/4),
                                 tri(lat[li-1][k],rg[(k+1)%srN],rg[k],'seed',sd.id,li/4);
      }
    }
  }
  // ---- 莖 ----
  const stemN=12, stemL=4;let stPrev=[];
  for(let li=0;li<stemL;li++){
    const z=-0.3+1.6*li/(stemL-1), r=0.09-(0.09-0.07)*li/(stemL-1), rg=[];
    for(let k=0;k<stemN;k++){const q=k/stemN*TAU;rg.push([r*Math.cos(q),r*Math.sin(q),z]);}
    for(let k=0;k<stemN;k++)push(rg[k],rg[(k+1)%stemN],'stem',0,li/(stemL-1));
    if(stPrev.length)for(let k=0;k<stemN;k+=2)push(stPrev[k],rg[k],'stemMer',0,li/(stemL-1));
    stPrev=rg;
  }
  return {segs:segs,faces:faces,seeds:seeds,petalCount:petalCount,
          stats:{segments:segs.length,faces:faces.length,seeds:seeds.length,
                 petals:petalCount.reduce((a,b)=>a+b,0),ring_segments:nRing,
                 lateral_samples:m,longitudinal_steps:T,levels:levels}};
}
if(typeof module!=='undefined'&&module.exports)
  module.exports={LOTUS_DEFAULT,LOTUS_PALETTES,nineGrid,buildGeometry};
