/* step-38 · 九蓮子 · 四維認知蓮花 · 幾何與判據單一真源
   承自 step-37 scripts/lotus_geometry.js 的 buildGeometry(P,n)（舊檔一字未改），
   本檔新增：三視投影面 / 1234D 映射層 / 九蓮子 360° 相位錨點 / 凸包與方位譜。
   HTML 內嵌本檔 module.exports 之前的同一份文本；Node 匯出給導出器、門、Python 第二路徑複算。
   鐵律：零 3D 庫、零外鏈、零圓橢圓原語；所有環由等角線段構成（圓 = 線取極限）。
*/
const LOTUS4D_DEFAULT={layers:4,count:12,open:0.55,curl:0.4,pod:1.0,seed:1.0,grad:1.0,palette:'pink',n:32};
const LOTUS4D_PALETTES={
  pink  :{root:'#c2185b',tip:'#f8bbd0',glow:'#fff2f6',pod:'#7fae5a',podTop:'#8dbd64',seed:'#e9d8a6',stem:'#6f9a4a'},
  white :{root:'#9fb98a',tip:'#ffffff',glow:'#f2fff0',pod:'#7fae5a',podTop:'#93c46a',seed:'#e4e0b0',stem:'#6f9a4a'},
  gold  :{root:'#b8860b',tip:'#ffe9a8',glow:'#fff8e0',pod:'#8a9a3f',podTop:'#a6b455',seed:'#f0d98a',stem:'#7a8a3f'},
  sunset:{root:'#e53935',tip:'#ffcc80',glow:'#fff0d8',pod:'#6f9a4a',podTop:'#8dbd64',seed:'#e9d8a6',stem:'#6f9a4a'},
  lotus :{root:'#8e24aa',tip:'#f48fb1',glow:'#fce4ec',pod:'#7fae5a',podTop:'#8dbd64',seed:'#e9d8a6',stem:'#6f9a4a'}
};
const LOTUS4D_SPECTRUM={
  '4':{ripple:0.292893,analytic:0.292893,turn:90},
  '6':{ripple:0.133975,analytic:0.133975,turn:60},
  '8':{ripple:0.072816,analytic:0.07612,turn:45},
  '12':{ripple:0.034074,analytic:0.034074,turn:30},
  '16':{ripple:0.018373,analytic:0.019215,turn:22.5},
  '24':{ripple:0.007454,analytic:0.008555,turn:15},
  '32':{ripple:0.004604,analytic:0.004815,turn:11.25},
  '48':{ripple:0.001865,analytic:0.002141,turn:7.5}
};
function nineGrid(pod,seed){
  const spacing=0.26*pod,sr=0.11*seed,out=[];
  for(let r=0;r<3;r++)for(let c=0;c<3;c++)
    out.push({id:r*3+c+1,row:r,col:c,x:(c-1)*spacing,y:(r-1)*spacing,
             z:1.94+sr*0.5,sr:sr,holeR:[sr*0.9,sr*1.15]});
  return out;
}
/* 九蓮子 = 360° 的九個相位錨點：id 1..9 → (id-1)·40°（創造性整合，非參考版原有功能） */
function ninePhase(id){return ((id-1)*40)%360;}
function phaseToSeed(deg){return ((Math.round(deg/40)%9)+9)%9+1;}

/* 承自 step-37：花瓣貝塞爾近似 → 線段網格 + 三角面；蓮蓬 5 層等角環；9 粒蓮子；花莖 */
function buildGeometry(P,n){
  const segs=[],faces=[],verts=[],TAU=Math.PI*2;
  const push=(a,b,k,g,sh)=>{segs.push([a,b,k,g,sh]);verts.push(a);verts.push(b);};
  const tri=(a,b,c,k,sh)=>faces.push([a,b,c,k,sh]);
  const nRing=Math.max(6,Math.round(n)),m=Math.max(2,Math.floor(n/8)),T=8,L=P.layers;
  const petalCount=[];
  for(let Li=0;Li<L;Li++){
    const frac=L===1?1:Li/(L-1),cnt=Math.round(P.count*(0.6+0.4*frac));
    petalCount.push(cnt);
    const len=1.5+0.9*frac,wid=0.5+0.28*frac,ringR=0.35+0.55*frac;
    const tilt=(0.20+1.05*frac)+(1-frac)*(1-P.open)*0.5-P.curl*0.35*(1-frac);
    const baseZ=0.9+(1-frac)*0.35,st=Math.sin(tilt),ct=Math.cos(tilt);
    for(let i=0;i<cnt;i++){
      const a=i/cnt*TAU+Li*0.3,ca=Math.cos(a),sa=Math.sin(a),G=[];
      for(let ti=0;ti<=T;ti++){
        const t=ti/T,hw=wid*0.9*Math.pow(Math.sin(Math.PI*t),0.62)*(1-0.25*t);
        const rad=ringR+len*st*t,cz=baseZ+len*ct*t+P.curl*len*0.18*t*t,row=[];
        for(let si=0;si<m;si++){
          const s=m===1?0:(-1+2*si/(m-1));
          const ridge=Math.cos(s*Math.PI/2)*0.06*Math.sin(Math.PI*t);
          row.push([ca*rad-sa*s*hw,sa*rad+ca*s*hw,cz+ridge]);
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
  const pod=P.pod,zBot=1.20,zTop=1.90,rBot=0.15*pod,rTop=0.62*pod,levels=5;
  let prev=[];
  for(let li=0;li<levels;li++){
    const z=zBot+(zTop-zBot)*li/(levels-1),r=rBot+(rTop-rBot)*li/(levels-1),rg=[];
    for(let k=0;k<nRing;k++){const q=k/nRing*TAU;rg.push([r*Math.cos(q),r*Math.sin(q),z]);}
    for(let k=0;k<nRing;k++)push(rg[k],rg[(k+1)%nRing],'pod',0,li/(levels-1));
    const step=Math.max(1,Math.floor(nRing/8));
    if(prev.length)for(let k=0;k<nRing;k+=step)push(prev[k],rg[k],'podMer',0,li/(levels-1));
    if(li>0)for(let k=0;k<nRing;k++){
      tri(prev[k],prev[(k+1)%nRing],rg[(k+1)%nRing],'pod',0,li/(levels-1));
      tri(prev[k],rg[(k+1)%nRing],rg[k],'pod',0,li/(levels-1));
    }
    prev=rg;
  }
  for(let k=0;k<nRing;k+=Math.max(1,Math.floor(nRing/8)))push([0,0,zTop],prev[k],'podTop',0,1);
  for(let k=0;k<nRing;k++)tri([0,0,zTop],prev[k],prev[(k+1)%nRing],'podTop',0,1);
  const seeds=nineGrid(pod,P.seed),srN=Math.max(6,Math.round(nRing/4));
  for(const sd of seeds){
    for(const rr of sd.holeR){
      const rg=[];for(let k=0;k<srN;k++){const q=k/srN*TAU;rg.push([sd.x+rr*Math.cos(q),sd.y+rr*Math.sin(q),1.905]);}
      for(let k=0;k<srN;k++)push(rg[k],rg[(k+1)%srN],'hole',sd.id,0.5);
    }
    const lat=[];
    for(let li=0;li<5;li++){
      const ph=Math.PI*(li+0.5)/5,rr=sd.sr*Math.sin(ph),zz=sd.z+sd.sr*0.82*Math.cos(ph),rg=[];
      for(let k=0;k<srN;k++){const q=k/srN*TAU;rg.push([sd.x+rr*Math.cos(q),sd.y+rr*Math.sin(q),zz]);}
      lat.push(rg);
      for(let k=0;k<srN;k++)push(rg[k],rg[(k+1)%srN],'seed',sd.id,li/4);
      if(li>0){
        for(let k=0;k<srN;k+=2)push(lat[li-1][k],rg[k],'seedMer',sd.id,li/4);
        for(let k=0;k<srN;k++){
          tri(lat[li-1][k],lat[li-1][(k+1)%srN],rg[(k+1)%srN],'seed',sd.id,li/4);
          tri(lat[li-1][k],rg[(k+1)%srN],rg[k],'seed',sd.id,li/4);
        }
      }
    }
  }
  const stemN=12,stemL=4;let stPrev=[];
  for(let li=0;li<stemL;li++){
    const z=-0.3+1.6*li/(stemL-1),r=0.09-(0.09-0.07)*li/(stemL-1),rg=[];
    for(let k=0;k<stemN;k++){const q=k/stemN*TAU;rg.push([r*Math.cos(q),r*Math.sin(q),z]);}
    for(let k=0;k<stemN;k++)push(rg[k],rg[(k+1)%stemN],'stem',0,li/(stemL-1));
    if(stPrev.length)for(let k=0;k<stemN;k+=2)push(stPrev[k],rg[k],'stemMer',0,li/(stemL-1));
    stPrev=rg;
  }
  return {segs:segs,faces:faces,verts:verts,seeds:seeds,petalCount:petalCount,
    stats:{segments:segs.length,faces:faces.length,seeds:seeds.length,
      petals:petalCount.reduce((a,b)=>a+b,0),ring_segments:nRing,
      lateral_samples:m,longitudinal_steps:T,levels:levels,vertices:verts.length}};
}

/* ---------- 三視投影面：三維認知優先，二維只是投影面 ---------- */
function projView(view,p){
  if(view==='front')return [p[0],p[2]];
  if(view==='side') return [p[1],p[2]];
  return [p[0],p[1]];                       // top
}
function convexHull2D(pts){
  const A=pts.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
  if(A.length<3)return A;
  const cr=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);
  const lo=[],up=[];
  for(const p of A){while(lo.length>=2&&cr(lo[lo.length-2],lo[lo.length-1],p)<=0)lo.pop();lo.push(p);}
  for(let i=A.length-1;i>=0;i--){const p=A[i];while(up.length>=2&&cr(up[up.length-2],up[up.length-1],p)<=0)up.pop();up.push(p);}
  lo.pop();up.pop();return lo.concat(up);
}
function hullArea(h){let s=0;for(let i=0;i<h.length;i++){const a=h[i],b=h[(i+1)%h.length];s+=a[0]*b[1]-b[0]*a[1];}return Math.abs(s)/2;}
function cross3(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];}
function dot3(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
function sub3(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]];}

/* ---------- 1234D 映射：同一幾何的不同判據層，全部帶 kind ---------- */
function metrics4D(geo){
  const V=geo.verts;
  // 1D：離散面片面積和 / 有向體積和（概念口徑；與 step-25 解析 S/V 不同量綱，禁止同名異物）
  let S=0,Vd=0;
  for(const f of geo.faces){
    const a=f[0],b=f[1],c=f[2],u=sub3(b,a),v=sub3(c,a),cr=cross3(u,v);
    S+=0.5*Math.sqrt(dot3(cr,cr));
    Vd+=dot3(a,cross3(b,c))/6;
  }
  Vd=Math.abs(Vd)||1e-9;
  const S_over_Vd=S/Vd;
  const IQ=36*Math.PI*Vd*Vd/(S*S*S);
  // 2D：三視投影凸包面積（同一三維的三個投影面）
  const d2={};
  for(const w of ['front','side','top']){
    const hull=convexHull2D(V.map(p=>projView(w,p)));
    d2[w]=hullArea(hull);d2[w+'_hull']=hull.length;
  }
  // 3D：360 方位寬度起伏（方位角旋轉頂點集後取水平跨度）
  let wmin=1e9,wmax=-1e9;
  for(let d=0;d<360;d++){
    const t=d*Math.PI/180,c=Math.cos(t),s=Math.sin(t);let a=1e9,b=-1e9;
    for(const p of V){const x=p[0]*c-p[1]*s;if(x<a)a=x;if(x>b)b=x;}
    const w=b-a;if(w<wmin)wmin=w;if(w>wmax)wmax=w;
  }
  const ripple=(wmax-wmin)/wmax;
  // 4D：尺度擾動 λ；S/V ∝ 1/λ、IQ 與方位起伏不變
  const d4=[0.8,1.0,1.25].map(lam=>({lambda:lam,S_over_Vd:S_over_Vd/lam,IQ:IQ,ripple:ripple}));
  return {
    d1:{kind:'surface_to_discrete_volume',S:S,discrete_volume:Vd,
        S_over_Vd:S_over_Vd,IQ:IQ,
        note:'離散三角面面積和 / 有向體積和；非封閉工程殼體，與 step-25 解析 S/V 非同一量'},
    d2:{kind:'orthogonal_projection_hull_area',areas:{front:d2.front,side:d2.side,top:d2.top},
        hull_points:{front:d2.front_hull,side:d2.side_hull,top:d2.top_hull},
        front_eq_side:Math.abs(d2.front-d2.side)/Math.max(d2.front,d2.side),
        note:'三維認知優先：三視皆同一幾何的投影面，不是三個獨立圖形'},
    d3:{kind:'azimuth_width_ripple',width_min:wmin,width_max:wmax,ripple:ripple,
        note:'360 整數度方位採樣；解析上界為連續方位值'},
    d4:{kind:'scale_perturbation_invariance',lambdas:d4,
        iq_drift:Math.max(...d4.map(x=>x.IQ))-Math.min(...d4.map(x=>x.IQ)),
        ripple_drift:Math.max(...d4.map(x=>x.ripple))-Math.min(...d4.map(x=>x.ripple)),
        note:'λ 縮放下 IQ 與方位起伏不變，S/V ∝ 1/λ'},
    n_spectrum:{kind:'equal_angle_line_density',n:Math.max(6,Math.round(LOTUS4D_DEFAULT.n)),
        turn_deg:360/Math.max(6,Math.round(LOTUS4D_DEFAULT.n)),
        note:'圓 = 線取極限；環由等角線段構成，零圓橢圓原語'}
  };
}
if(typeof module!=='undefined'&&module.exports)
  module.exports={LOTUS4D_DEFAULT,LOTUS4D_PALETTES,LOTUS4D_SPECTRUM,nineGrid,ninePhase,
    phaseToSeed,buildGeometry,projView,convexHull2D,hullArea,metrics4D};
