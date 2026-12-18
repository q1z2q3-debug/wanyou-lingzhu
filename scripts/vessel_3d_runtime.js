// step-36 · 鼓腹陶罐 3D 页无头真跑：几何 + 交互 + 台账 + 零原语一起验
const fs=require('fs'),vm=require('vm'),path=require('path');
const ROOT=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(ROOT,'vessel_3d.html'),'utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const handlers={};
const calls={stroke:0,fillRect:0,moveTo:0,lineTo:0,fill:0,beginPath:0,setLineDash:0};
const ctx=new Proxy({},{
 get(t,k){if(k in calls)return(...a)=>{calls[k]++;};
  if(k==='canvas')return null;
  if(typeof t[k]==='function')return t[k];
  if(t[k]!==undefined)return t[k];
  return(...a)=>{};},
 set(t,k,v){t[k]=v;return true;}});
function el(id){return{id,className:'',textContent:'',innerHTML:'',value:'32',width:1000,height:620,
 clientWidth:1000,clientHeight:620,dataset:{},classList:{add(){},remove(){}},
 getContext:()=>ctx,addEventListener:(ev,fn)=>{handlers['cv:'+ev]=fn;},
 getBoundingClientRect:()=>({left:0,top:0,width:1000,height:620})};}
const els={};
const doc={getElementById:id=>(els[id]=els[id]||el(id)),querySelectorAll:()=>[]};
const win={addEventListener:(ev,fn)=>{handlers['win:'+ev]=fn;}};
let rafCount=0;
const S={document:doc,window:win,console,requestAnimationFrame:fn=>{rafCount++;},
 Math,JSON,Map,Set,Array,Object,String,Number,Boolean,RegExp};
vm.createContext(S);
const out={};
try{
 vm.runInContext(js,S,{timeout:8000});
 out.script_ran=true;
 out.draw_exists=typeof S.draw==='function';
 out.segments_exists=typeof S.segments==='function';
 const probe=[[60,0,0],[0,0,110],[37,21,64]];
 out.rot_orthonormal=probe.every(p=>Math.abs(Math.hypot(...S.rot(p))-Math.hypot(...p))<1e-6);
 out.z_is_vertical=S.project([0,0,110.4])[1]<S.project([0,0,0])[1]-100;
 const counts=[6,8,16,32,48].map(n=>[n,S.segments(n).length]);
 out.segment_counts=counts;
 out.segments_monotonic=counts.every((c,i)=>i===0||c[1]>counts[i-1][1]);
 out.event_handlers_ok=['cv:mousedown','cv:touchstart','cv:touchmove','cv:touchend','cv:wheel',
  'win:mousemove','win:mouseup'].every(k=>k in handlers);
 const yawOf=()=>parseFloat((els.hud.textContent.match(/yaw (-?[\d.]+)/)||[0,NaN])[1]);
 const yaw0=yawOf();
 handlers['cv:mousedown']({offsetX:100,offsetY:100});
 handlers['win:mousemove']({clientX:220,clientY:130});
 handlers['win:mouseup']({});
 out.drag_changed_yaw=Math.abs(yawOf()-yaw0)>5;
 S.setMode('spec');out.badge_spec=els.badge.textContent;
 S.setMode('solid');out.badge_solid=els.badge.textContent;
 S.setMode('wire');out.badge_wire=els.badge.textContent;
 els.rng.oninput({target:{value:'6'}});
 out.nval_after_slider=els.nval.textContent;
 S.loop();out.raf_called=rafCount>0;
 out.canvas_drawn=calls.stroke>100&&calls.lineTo>100;
 // 数据层
 out.H_over_D=S.D?S.D.mesh.H_over_D:null;  // const 不挂 sandbox，用 HTML 文本层另验
 out.data_in_html=/"H_over_D":0.92/.test(html)&&/"height":110.4/.test(html)&&/"D":120/.test(html);
 out.rnodes_10=(html.match(/"id"\s*:\s*"T\d\d"/g)||[]).length===10;
 out.table_rows=(html.match(/<tr><td>T\d\d<\/td>/g)||[]).length===10;
 out.zero_primitives=!/<circle|<ellipse/.test(html);
 out.no_external=!/<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["']https?:/.test(html);
 out.disposition_in_html=/落實鏈 disposition/.test(html)&&/明確不生效/.test(html)
   &&/只作形制旁證、不出複刻數值、不取平均/.test(html);
 out.claim=html.includes('圓是線排到極致的視覺效果');
 out.all_pass=out.script_ran&&out.draw_exists&&out.rot_orthonormal&&out.z_is_vertical
  &&out.segments_monotonic&&out.event_handlers_ok&&out.drag_changed_yaw
  &&out.nval_after_slider.startsWith('n=6')&&out.raf_called&&out.canvas_drawn
  &&out.badge_spec.includes('譜系高亮')&&out.badge_solid.includes('實體模式')
  &&out.badge_wire.includes('線框模式')&&out.data_in_html&&out.rnodes_10&&out.table_rows
  &&out.zero_primitives&&out.no_external&&out.disposition_in_html&&out.claim;
}catch(e){out.all_pass=false;out.error=String(e&&e.stack||e);}
fs.writeFileSync(path.join(ROOT,'runs/vessel_3d_runtime.json'),JSON.stringify(out,null,2));
console.log(JSON.stringify({all_pass:out.all_pass,data_in_html:out.data_in_html,
 rnodes_10:out.rnodes_10,drag_changed_yaw:out.drag_changed_yaw,canvas_drawn:out.canvas_drawn,
 error:out.error},null,1));
