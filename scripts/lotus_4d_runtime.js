// step-38 · 四维认知莲花页无头真跑：几何 + 三视 + 1234D + 相位锚点 + 零原语
const fs=require('fs'),vm=require('vm'),path=require('path');
const ROOT=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(ROOT,'lotus_4d.html'),'utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const handlers={};let raf=0;
const calls={stroke:0,fillRect:0,moveTo:0,lineTo:0,fill:0,beginPath:0,setTransform:0,setLineDash:0,strokeRect:0,fillText:0};
function mkctx(){return new Proxy({},{
 get(t,k){if(k in calls)return(...a)=>{calls[k]++;};
  if(t[k]!==undefined)return t[k];return(...a)=>{};},
 set(t,k,v){t[k]=v;return true;}});}
const ctx=mkctx(),vctx=mkctx();
function el(id){return{id,className:'',textContent:'',innerHTML:'',value:'32',style:{},dataset:{},
 clientWidth:1000,clientHeight:620,classList:{add(){},remove(){}},
 getContext:()=>(id==='views'?vctx:ctx),addEventListener:(ev,fn)=>{handlers['cv:'+ev]=fn;},
 getBoundingClientRect:()=>({left:0,top:0,width:1000,height:620})};}
const els={};
const doc={getElementById:id=>(els[id]=els[id]||el(id)),querySelectorAll:()=>[]};
const win={innerWidth:1000,innerHeight:620,devicePixelRatio:1,
 addEventListener:(ev,fn)=>{handlers['win:'+ev]=fn;}};
const S={document:doc,window:win,console,requestAnimationFrame:fn=>{raf++;},
 Math,JSON,Map,Set,Array,Object,String,Number,Boolean,RegExp,parseFloat,parseInt};
vm.createContext(S);
const o={};
try{
 vm.runInContext(js,S,{timeout:12000});
 o.script_ran=true;
 o.buildGeometry_exists=typeof S.buildGeometry==='function';
 o.metrics4D_exists=typeof S.metrics4D==='function';
 o.projView_exists=typeof S.projView==='function';
 o.drawViews_exists=typeof S.drawViews==='function';
 o.ninePhase_exists=typeof S.ninePhase==='function';
 // vm 的 const 不挂 sandbox：在同一 context 内用 JSON 往返取回 D.defaults（检测对象定义修正）
 const P=vm.runInContext('JSON.parse(JSON.stringify(D.defaults))',S);
 const G=S.buildGeometry(P,32),M=S.metrics4D(G);
 o.stats=G.stats;
 o.stats_match=G.stats.segments===3156&&G.stats.faces===2688&&G.stats.seeds===9
   &&G.stats.petals===38&&G.stats.ring_segments===32;
 // 三视同源：projView 三个方向都由同一顶点集导出
 o.three_views=['front','side','top'].every(w=>{
   const q=S.projView(w,[1,2,3]);return q.length===2&&q.every(v=>typeof v==='number');});
 o.front_eq_side=M.d2.front_eq_side<0.02;
 o.top_gt_front=M.d2.areas.top/M.d2.areas.front>2;
 o.metrics_layers=['d1','d2','d3','d4'].every(k=>M[k]&&M[k].kind);
 o.scale_invariance=M.d4.iq_drift===0&&M.d4.ripple_drift===0
   &&Math.abs(M.d4.lambdas[0].S_over_Vd/M.d4.lambdas[1].S_over_Vd-1.25)<1e-9;
 o.ripple_vs_spectrum=Math.abs(M.d3.ripple-0.004604)>0.01; // 本体离散 ≠ 段数极限
 const ph=[1,5,9].map(S.ninePhase);
 o.phases=ph.join('/')==='0/160/320';
 o.phase_roundtrip=[0,40,160,320].every(d=>S.phaseToSeed(d)===Math.round(d/40)%9+1);
 o.rot_orthonormal=[[60,0,0],[0,0,110],[37,21,64]].every(p=>
   Math.abs(Math.hypot(...S.rot(p))-Math.hypot(...p))<1e-6);
 // 交互
 const live=()=>els.live.textContent||'';
 const yawOf=()=>parseFloat((live().match(/yaw ([\d.]+)/)||[0,NaN])[1]);
 const y0=yawOf();
 handlers['cv:mousedown']({offsetX:100,offsetY:100});
 handlers['win:mousemove']({clientX:230,clientY:140});handlers['win:mouseup']({});
 o.drag_changed_yaw=Math.abs(yawOf()-y0)>5;
 o.live_readout=/線段 3156 \/ 面 2688 \/ 瓣 38 \/ 蓮子 9/.test(live());
 for(const [id,m,kw] of [['mSolid','solid','實體'],['mWire','wire','線稿'],
   ['mXray','xray','透視'],['mSpec','spec','譜系']]){
  els[id].onclick();o['mode_'+m]=live().includes(kw);}
 o.modes_ok=['solid','wire','xray','spec'].every(m=>o['mode_'+m]);
 // 相位锚点联动：选 5 号 → yaw 160°
 els.hl.value='5';els.hl.onchange.call(els.hl);
 o.anchor_yaw=Math.abs(yawOf()-160)<0.01;
 o.anchor_live=live().includes('錨點 #5 @ 160°');
 o.dimtxt_1234=['1D','2D','3D','4D'].every(k=>els.dimtxt.innerHTML.includes('<b>'+k+'</b>'));
 const segBefore=(live().match(/線段 (\d+)/)||[])[1];
 els.n.value='6';els.n.oninput.call(els.n);
 o.n_generation=live().includes('n=6')&&(live().match(/線段 (\d+)/)||[])[1]!==segBefore;
 els.palette.value='gold';els.palette.onchange.call(els.palette);o.palette_ok=true;
 handlers['cv:click']({offsetX:500,offsetY:300});o.click_ok=true;
 els.fold.onclick();els.fab.onclick();o.panel_ok=true;
 els.rot.onclick();els.rot.onclick();o.rot_ok=true;
 els.reset.onclick();o.reset_ok=String(els.layers.value)==='4';
 S.loop();o.raf_called=raf>0;
 o.canvas_drawn=calls.stroke>100&&calls.lineTo>100&&calls.fill>100;
 o.views_drawn=calls.strokeRect>=3&&calls.fillText>=3;
 // 纪律层
 o.zero_primitives=!/<circle|<ellipse/.test(html);
 o.no_external=!/<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["']https?:/.test(html);
 o.no_script_src=!/<script[^>]+src=/.test(html);
 o.no_umd_engine=!/function\(t,e\)\{"object"==typeof exports/.test(html);
 o.single_geometry_source=html.includes('function buildGeometry(P,n)')
   &&fs.readFileSync(path.join(ROOT,'scripts/lotus_4d_geometry.js'),'utf8').includes('function buildGeometry(P,n)');
 o.disposition=/落實鏈/.test(html)&&/明確不生效/.test(html)&&/維度|映射/.test(html);
 o.chain_panel=/零圓橢圓原語/.test(html)&&/UNSET 未填/.test(html);
 o.param_ranges=['layers','count','open','curl','pod','seed','grad','n'].every(id=>
   new RegExp('id="'+id+'"[^>]*min=').test(html));
 o.all_pass=o.script_ran&&o.buildGeometry_exists&&o.metrics4D_exists&&o.projView_exists
  &&o.drawViews_exists&&o.ninePhase_exists&&o.stats_match&&o.three_views&&o.front_eq_side
  &&o.top_gt_front&&o.metrics_layers&&o.scale_invariance&&o.ripple_vs_spectrum
  &&o.phases&&o.phase_roundtrip&&o.rot_orthonormal&&o.drag_changed_yaw&&o.live_readout
  &&o.modes_ok&&o.anchor_yaw&&o.anchor_live&&o.dimtxt_1234&&o.n_generation
  &&o.palette_ok&&o.click_ok&&o.panel_ok&&o.rot_ok&&o.reset_ok&&o.raf_called
  &&o.canvas_drawn&&o.views_drawn&&o.zero_primitives&&o.no_external&&o.no_script_src
  &&o.no_umd_engine&&o.single_geometry_source&&o.disposition&&o.chain_panel&&o.param_ranges;
}catch(e){o.all_pass=false;o.error=String(e&&e.stack||e);}
fs.writeFileSync(path.join(ROOT,'runs/lotus_4d_runtime.json'),JSON.stringify(o,null,2));
console.log(JSON.stringify({all_pass:o.all_pass,stats_match:o.stats_match,three_views:o.three_views,
 anchor_yaw:o.anchor_yaw,dimtxt_1234:o.dimtxt_1234,views_drawn:o.views_drawn,
 canvas_drawn:o.canvas_drawn,error:o.error},null,1));
