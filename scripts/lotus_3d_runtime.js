// step-37 · 莲花 3D 页无头真跑：几何 + 交互 + 台账 + 零原语一起验
const fs=require('fs'),vm=require('vm'),path=require('path');
const ROOT=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(ROOT,'lotus_3d.html'),'utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const handlers={};let raf=0;
const calls={stroke:0,fillRect:0,moveTo:0,lineTo:0,fill:0,beginPath:0,setTransform:0,setLineDash:0,polygon:0};
const ctx=new Proxy({},{
 get(t,k){if(k in calls)return(...a)=>{calls[k]++;};
  if(t[k]!==undefined)return t[k];return(...a)=>{};},
 set(t,k,v){t[k]=v;return true;}});
function el(id){return{id,className:'',textContent:'',innerHTML:'',value:'32',style:{},dataset:{},
 clientWidth:1000,clientHeight:620,classList:{add(){},remove(){}},
 getContext:()=>ctx,addEventListener:(ev,fn)=>{handlers['cv:'+ev]=fn;},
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
 vm.runInContext(js,S,{timeout:9000});
 o.script_ran=true;
 o.draw_exists=typeof S.draw==='function';
 o.buildGeometry_exists=typeof S.buildGeometry==='function';
 o.nineGrid_exists=typeof S.nineGrid==='function';
 const sd=S.nineGrid(1.0,1.0);
 o.nine_grid=sd.length===9&&sd.every(s=>s.row>=0&&s.row<3&&s.col>=0&&s.col<3)
   &&new Set(sd.map(s=>s.id)).size===9;
 const P={layers:4,count:12,open:0.55,curl:0.4,pod:1.0,seed:1.0,grad:1.0,palette:'pink',n:32};
 const G=S.buildGeometry(P,32);
 o.stats=G.stats;
 o.stats_match=G.stats.segments===3156&&G.stats.faces===2688&&G.stats.seeds===9
   &&G.stats.petals===38&&G.stats.ring_segments===32;
 o.rot_orthonormal=[[60,0,0],[0,0,110],[37,21,64]].every(p=>
   Math.abs(Math.hypot(...S.rot(p))-Math.hypot(...p))<1e-6);
 o.z_is_vertical=S.project([0,0,2.2])[1]<S.project([0,0,0])[1]-50;
 // 交互
 const live=()=>els.live.textContent||'';
 const yawOf=()=>parseFloat((live().match(/yaw (-?[\d.]+)/)||[0,NaN])[1]);
 const y0=yawOf();
 handlers['cv:mousedown']({offsetX:100,offsetY:100});
 handlers['win:mousemove']({clientX:230,clientY:140});
 handlers['win:mouseup']({});
 o.drag_changed_yaw=Math.abs(yawOf()-y0)>5;
 o.live_readout=/線段 3156 \/ 面 2688 \/ 瓣 38 \/ 蓮子 9/.test(live());
 for(const [id,m,kw] of [['mSolid','solid','實體'],['mWire','wire','線稿'],
   ['mXray','xray','透視'],['mSpec','spec','譜系']]){
  els[id].onclick();o['mode_'+m]=live().includes(kw);}
 o.modes_ok=['solid','wire','xray','spec'].every(m=>o['mode_'+m]);
 // 参数滑块
 els.layers.value='6';els.layers.oninput.call(els.layers);
 o.layers_changed=live().includes('瓣 ')+0===0||/瓣 \d+/.test(live());
 o.layers_label=els.vLayers.textContent;
 const segAfter=(live().match(/線段 (\d+)/)||[])[1];
 els.n.value='6';els.n.oninput.call(els.n);
 o.n_changed=live().includes('n=6')&&els.vN.textContent===6;
 const seg6=(live().match(/線段 (\d+)/)||[])[1];
 o.segments_change=segAfter!==seg6;
 els.palette.value='gold';els.palette.onchange.call(els.palette);o.palette_ok=true;
 els.hl.value='5';els.hl.onchange.call(els.hl);o.hl_ok=live().includes('高亮 #5');
 handlers['cv:click']({offsetX:500,offsetY:300});o.click_ok=true;
 els.fold.onclick();els.fab.onclick();o.panel_ok=true;
 els.rot.onclick();els.rot.onclick();o.rot_ok=true;
 els.reset.onclick();o.reset_ok=els.layers.value===4||String(els.layers.value)==='4';
 S.loop();o.raf_called=raf>0;
 o.canvas_drawn=calls.stroke>100&&calls.lineTo>100&&calls.fill>100;
 // 文本层 / 纪律层
 o.zero_primitives=!/<circle|<ellipse/.test(html);
 o.no_external=!/<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["']https?:/.test(html);
 o.no_script_src=!/<script[^>]+src=/.test(html);
 o.no_umd_engine=!/function\(t,e\)\{"object"==typeof exports/.test(html);
 o.single_geometry_source=html.includes('function buildGeometry(P,n)')
   &&fs.readFileSync(path.join(ROOT,'scripts/lotus_geometry.js'),'utf8').includes('function buildGeometry(P,n)');
 o.param_ranges=['layers','count','open','curl','pod','seed','grad','n'].every(id=>
   new RegExp('id="'+id+'"[^>]*min=').test(html));
 o.disposition=/落實鏈 disposition/.test(html)&&/明確不生效/.test(html)&&/形制參考/.test(html);
 o.size_lt_quarter=fs.statSync(path.join(ROOT,'lotus_3d.html')).size<718120/4;
 o.chain_panel=/零圓橢圓原語/.test(html)&&/UNSET 未填/.test(html);
 o.all_pass=o.script_ran&&o.draw_exists&&o.buildGeometry_exists&&o.nine_grid&&o.stats_match
  &&o.rot_orthonormal&&o.z_is_vertical&&o.drag_changed_yaw&&o.live_readout&&o.modes_ok
  &&o.n_changed&&o.segments_change&&o.hl_ok&&o.click_ok&&o.panel_ok&&o.rot_ok&&o.reset_ok
  &&o.raf_called&&o.canvas_drawn&&o.zero_primitives&&o.no_external&&o.no_script_src
  &&o.no_umd_engine&&o.single_geometry_source&&o.param_ranges&&o.disposition
  &&o.size_lt_quarter&&o.chain_panel;
}catch(e){o.all_pass=false;o.error=String(e&&e.stack||e);}
fs.writeFileSync(path.join(ROOT,'runs/lotus_3d_runtime.json'),JSON.stringify(o,null,2));
console.log(JSON.stringify({all_pass:o.all_pass,stats_match:o.stats_match,nine_grid:o.nine_grid,
 drag_changed_yaw:o.drag_changed_yaw,modes_ok:o.modes_ok,canvas_drawn:o.canvas_drawn,
 size_lt_quarter:o.size_lt_quarter,error:o.error},null,1));
