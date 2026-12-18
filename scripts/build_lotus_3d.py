# -*- coding: utf-8 -*-
"""step-37 · 盛開蓮花 · 九蓮子 · 3D 可旋轉（復刻並超越用戶提供的離線版）

用戶「去創造一下吧，復刻一個類似的甚至更好」：
  · 復刻：8 個參數滑塊 / 5 配色 / 實體·線稿·透視三模式 / 自動轉 / 復位 / 折疊面板 /
    HUD / 加載層 / 九宮格 3×3 蓮子 / 蓮蓬 / 花莖的形制與交互。
  · 更好：零 3D 庫、零外鏈、零圓橢圓原語（圓=線取極限認知）；
    新增線密度 n 譜系、九蓮子點選編號、實時 360° 相位讀數、落實鏈 disposition 面板、
    無頭真跑與反事實門；單文件體積遠小於 718KB 的內聯引擎版。

落實鏈（step-35）：用戶 HTML 為形制參考（只讀），生效層為本頁參數與幾何；
明確不生效層 = 其內聯 3D 引擎代碼、既有 spec/dna/網格/閾值/門、既有案例歸屬。
復跑：python3 scripts/build_lotus_3d.py
"""
import json, math, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/lotus_truth";OUT.mkdir(parents=True,exist_ok=True)
DESIGN=ROOT/"design";DESIGN.mkdir(exist_ok=True)
GEOMJS=(ROOT/"scripts/lotus_geometry.js").read_text(encoding="utf-8")
EXPORT=json.loads((ROOT/"runs/lotus_geometry_segments.json").read_text(encoding="utf-8"))
LD=json.loads((ROOT/"runs/line_density_design/experiments.json").read_text(encoding="utf-8"))
SPECTRUM={k:{"ripple":v["azimuth_ripple"],"analytic":v["analytic_1_minus_cos"],"turn":v["turn_angle_deg"]}
          for k,v in LD["spectrum"].items()}
USERDOC="/data/inputs/盛开莲花_九莲子_3D可旋转_离线版 (1).html"
REF_BYTES=Path(USERDOC).stat().st_size

# ---------- S1 形制參考台賬（只讀） ----------
REF={
 "version":"step-37","name":"盛開蓮花 · 九蓮子 · 形制參考台賬（只讀）",
 "user_doc":{"file":Path(USERDOC).name,"bytes":REF_BYTES,
   "kind":"離線版 HTML，內聯 3D 引擎 UMD；8 參數滑塊 / 5 配色 / 3 模式 / 自動轉 / 復位 / 折疊面板"},
 "arbitration":{"rule":"R49：用戶點名的離線版 HTML 為本輪形制與交互的有效參考；"
   "其內聯引擎源碼只作技術背景、不引入本頁；既有 spec/dna/網格/閾值/門與既有案例歸屬明確不生效",
   "effective":"用戶離線版 HTML 的參數範圍、色系、九宮格形制",
   "inert":["內聯 3D 引擎 UMD 源碼","既有 spec/dna/網格/閾值/門","既有案例歸屬"]},
 "form_parameters":{"layers":[2,6,4],"count":[6,20,12],"open":[0.15,1,0.55],
   "curl":[0,1,0.4],"pod":[0.7,1.4,1.0],"seed":[0.6,1.4,1.0],"grad":[0,1.5,1.0],
   "n":[6,48,32],
   "palette":["pink","white","gold","sunset","lotus"],"mode":["solid","wire","xray"],
   "note":"三元組為 [min,max,default]；n 為復刻之外的升級項（線密度譜系）；"
          "每層瓣數 round(count·(0.6+0.4·frac))，層相位 L·0.3",
   "param_slider_keys":["layers","count","open","curl","pod","seed","grad","n"]},
 "form_truth":{"petal":"貝塞爾花瓣輪廓 → 擠出面 + 脊線隆起；len=1.5+0.9·frac、wid=0.5+0.28·frac、ringR=0.35+0.55·frac",
   "pod":"Cylinder(0.15·pod, 0.62·pod, 0.7·pod, 32) + 頂面圓盤",
   "seeds":"九宮格 3×3，spacing=0.26·pod，sr=0.11·seed，孔環 sr·0.9 / sr·1.15",
   "stem":"Cylinder(0.07,0.09,1.6,12)",
   "gradient":"瓣根深 → 瓣尖淺，尖端 glow 提亮，grad 控制強度"},
 "disposition":[
  {"claim":"用戶離線版為形制與交互有效參考","kind":"active",
   "active_layer":"本頁 8 參數範圍 / 5 配色 / 九宮格形制 / 三模式 / 折疊面板",
   "inert_layer":"既有 spec / dna / 網格 / 閾值 / 門、既有案例歸屬（明確不生效，未動）",
   "evidence":"runs/lotus_truth/form_reference.json · form_parameters / form_truth",
   "gate_item":"lotus_3d_gate L-3 / L-4"},
  {"claim":"內聯 3D 引擎源碼不引入","kind":"inert","active_layer":"",
   "inert_layer":"本頁技術層（零 3D 庫、零外鏈、手寫旋轉矩陣與深度排序）",
   "evidence":"lotus_3d.html 無 <script src> / 無 UMD 引擎內聯",
   "gate_item":"lotus_3d_gate L-9"},
  {"claim":"不裁決既有案例歸屬","kind":"inert","active_layer":"",
   "inert_layer":"既有案例歸屬（不新建案例目錄、不改名、不改舊檔）",
   "evidence":"disposition[0].inert_layer","gate_item":"TASK-114 待點名"}],
 "self_audit":[{"where":"lotus_3d_gate L-3","type":"判据对象定义",
   "detail":"初版遍歷所有 len==3 的 form_parameters 列表，把 mode=[solid,wire,xray] 誤當成參數滑塊三元組，L-3 判紅",
   "fix":"改顯式 param_slider_keys 八鍵（含升級項 n）；palette/mode 由 L-4 單獨驗；閾值與讀數未動"}],
 "honesty":"用戶離線版為 AI 生成 HTML、含內聯引擎，只作形制與交互參考，非工程圖紙；"
   "本頁色值取自參考的色系預設（只讀登記），幾何與渲染獨立實現；"
   "花瓣輪廓為貝塞爾近似、蓮子為等角線段環，非 NURBS/布林精確求交；"
   "n 線密度為顯示層等角重採樣示意；UNSET 未填；概念級非工程圖紙；"
   "引擎 7、技能不增、增長形態 15",
}
(OUT/"form_reference.json").write_text(json.dumps(REF,ensure_ascii=False,indent=2),encoding="utf-8")

DATA={
 "version":"step-37","name":"盛開蓮花 · 九蓮子 · 3D 可旋轉",
 "claim":"圓是線排到極致的視覺效果；本頁所有環與瓣皆由等角線段 / 三角面構成，零圓橢圓原語",
 "defaults":EXPORT["params"],"palettes":EXPORT and json.loads(
   (ROOT/"runs/lotus_geometry_segments.json").read_text(encoding="utf-8")).get("palettes") or None,
 "spectrum":SPECTRUM,
 "geometry":EXPORT["stats"],"petalCount":EXPORT["petalCount"],
 "seeds":[{"id":s["id"],"row":s["row"],"col":s["col"],"x":s["x"],"y":s["y"],"z":s["z"],"sr":s["sr"]}
          for s in EXPORT["seeds"]],
 "form_reference":"runs/lotus_truth/form_reference.json",
 "geometry_source":"scripts/lotus_geometry.js（HTML 內嵌同一份 buildGeometry）",
}
# palettes 从 JS 常量解析
pm=re.search(r'const LOTUS_PALETTES = \{(.*?)\n\};',GEOMJS,re.S)
pals={}
for line in pm.group(1).strip().splitlines():
    mm=re.match(r"\s*(\w+)\s*:\s*\{(.*)\}",line)
    if mm:pals[mm.group(1)]={k:v for k,v in re.findall(r"(\w+):'(#[0-9a-fA-F]{6})'",mm.group(2))}
DATA["palettes"]=pals
(ROOT/"runs/lotus_3d_data.json").write_text(json.dumps(DATA,ensure_ascii=False,indent=2),encoding="utf-8")

# ---------- S2 可旋轉 HTML ----------
geom_inline=GEOMJS.split("if(typeof module")[0].rstrip()
blob=json.dumps({"defaults":EXPORT["params"],"palettes":pals,"spectrum":SPECTRUM,
                 "stats":EXPORT["stats"],"seeds":DATA["seeds"]},ensure_ascii=False,separators=(",",":"))
rows="".join(f'<tr><td>{k}</td><td>{v[0]} – {v[1]}</td><td><b>{v[2]}</b></td></tr>'
             for k,v in REF["form_parameters"].items() if isinstance(v,list) and len(v)==3)
seed_opts="".join(f'<option value="{i}">蓮子 {i}</option>' for i in range(1,10))
HTML=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>盛開蓮花 · 九蓮子 · 3D可旋轉｜step-37</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:100%;height:100%;overflow:hidden;background:#eef3f5;
 font-family:-apple-system,"PingFang SC","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif}}
canvas{{display:block;touch-action:none}}
.hud{{position:fixed;top:14px;left:14px;z-index:10;background:rgba(255,255,255,.82);
 border:1px solid rgba(0,0,0,.08);border-radius:12px;padding:9px 14px;box-shadow:0 4px 14px rgba(0,0,0,.06)}}
.hud h1{{font-size:14px;color:#2b3a2f;letter-spacing:1px}}
.hud p{{font-size:11px;color:#7a8a7e;margin-top:2px}}
.hud .live{{font-size:10px;color:#4b7c88;margin-top:4px;line-height:1.5}}
.panel{{position:fixed;top:14px;right:14px;z-index:10;width:214px;background:rgba(255,255,255,.88);
 border:1px solid rgba(0,0,0,.08);border-radius:12px;box-shadow:0 4px 14px rgba(0,0,0,.06)}}
.panel .hd{{display:flex;align-items:center;justify-content:space-between;padding:9px 12px;cursor:pointer;
 font-size:12px;color:#2b3a2f;font-weight:600;border-bottom:1px solid rgba(0,0,0,.06)}}
.panel .bd{{padding:10px 12px 12px;max-height:76vh;overflow:auto}}
.panel.collapsed .bd{{display:none}}
.row{{margin:9px 0}}.row label{{font-size:11px;color:#5a6a5e;display:flex;justify-content:space-between;margin-bottom:3px}}
.row input[type=range]{{width:100%;accent-color:#e07aa0}}
.row select{{width:100%;padding:5px;border-radius:6px;border:1px solid #e0c8d0;font-size:11px;color:#3a4a3e}}
.btns{{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}}
.btn{{flex:1;min-width:52px;font-size:11px;padding:6px 4px;border:1px solid rgba(0,0,0,.12);border-radius:8px;
 background:#fff;color:#3a4a3e;cursor:pointer;text-align:center}}
.btn.on{{background:#e07aa0;color:#fff;border-color:#e07aa0}}
.minibtn{{width:22px;height:22px;border:none;background:transparent;font-size:16px;color:#8a9a8e;cursor:pointer;line-height:1}}
.fab{{position:fixed;top:14px;right:14px;z-index:9;width:40px;height:40px;border-radius:50%;
 background:#e07aa0;color:#fff;border:none;font-size:18px;cursor:pointer;display:none}}
.hint{{position:fixed;bottom:12px;left:50%;transform:translateX(-50%);z-index:8;font-size:11px;color:#8a9a8e;
 background:rgba(255,255,255,.65);padding:4px 12px;border-radius:20px;white-space:nowrap}}
.chain{{position:fixed;bottom:44px;left:14px;z-index:9;max-width:330px;background:rgba(255,255,255,.82);
 border:1px solid rgba(0,0,0,.08);border-radius:10px;padding:8px 11px;font-size:10px;color:#5a6a5e;line-height:1.6}}
.chain b{{color:#a8802f}}.chain .off{{color:#b03a2e}}
#msg{{position:fixed;inset:0;z-index:50;display:flex;align-items:center;justify-content:center;
 background:#eef3f5;color:#5a6a5e;font-size:13px}}
</style></head><body>
<canvas id="cv"></canvas>
<div id="msg">正在裝載線段幾何…</div>
<div class="hud"><h1>🪷 盛開的蓮花</h1>
 <p>中央蓮蓬 · 九粒蓮子（九宮格）· 可旋轉 · 零 3D 庫</p>
 <div class="live" id="live"></div></div>
<div class="panel" id="panel"><div class="hd"><span>⚙ 參數</span><button class="minibtn" id="fold">–</button></div>
<div class="bd">
 <div class="row"><label>花瓣層數 <span id="vLayers">4</span></label><input type="range" id="layers" min="2" max="6" step="1" value="4"></div>
 <div class="row"><label>每層瓣數 <span id="vCount">12</span></label><input type="range" id="count" min="6" max="20" step="1" value="12"></div>
 <div class="row"><label>開放程度 <span id="vOpen">0.55</span></label><input type="range" id="open" min="0.15" max="1" step="0.01" value="0.55"></div>
 <div class="row"><label>花瓣上揚 <span id="vCurl">0.4</span></label><input type="range" id="curl" min="0" max="1" step="0.01" value="0.4"></div>
 <div class="row"><label>蓮蓬大小 <span id="vPod">1.0</span></label><input type="range" id="pod" min="0.7" max="1.4" step="0.01" value="1.0"></div>
 <div class="row"><label>蓮子飽滿 <span id="vSeed">1.0</span></label><input type="range" id="seed" min="0.6" max="1.4" step="0.01" value="1.0"></div>
 <div class="row"><label>漸變強度 <span id="vGrad">1.0</span></label><input type="range" id="grad" min="0" max="1.5" step="0.01" value="1.0"></div>
 <div class="row"><label>線密度 n <span id="vN">32</span></label><input type="range" id="n" min="6" max="48" step="2" value="32"></div>
 <div class="row"><label>配色色系</label><select id="palette">
  <option value="pink">🌸 粉荷（經典）</option><option value="white">🤍 白蓮（素雅）</option>
  <option value="gold">🌕 金蓮（佛光）</option><option value="sunset">🔥 晚霞（暖橙）</option>
  <option value="lotus">💜 紫蓮（夢幻）</option></select></div>
 <div class="row"><label>蓮子高亮</label><select id="hl"><option value="0">全部</option>{seed_opts}</select></div>
 <div class="btns"><div class="btn on" id="mSolid">實體</div><div class="btn" id="mWire">線稿</div>
  <div class="btn" id="mXray">透視</div><div class="btn" id="mSpec">譜系</div></div>
 <div class="btns"><div class="btn on" id="rot">▶ 自動轉</div><div class="btn" id="reset">↺ 復位</div></div>
</div></div>
<button class="fab" id="fab">⚙</button>
<div class="hint">拖拽旋轉 · 滾輪/雙指縮放 · 點選蓮子</div>
<div class="chain"><b>落實鏈 disposition</b>　生效層：本頁參數與幾何（形制參考 = 用戶離線版 HTML，只讀）。
<span class="off">明確不生效：其內聯 3D 引擎源碼、既有 spec/dna/網格/閾值/門、既有案例歸屬（不裁決、不改名）。</span>
零圓橢圓原語 · 零外鏈 · n 為顯示層等角重採樣示意 · UNSET 未填 · 概念級非工程圖紙</div>
<script>
const D = {blob};
{geom_inline}
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const PAL=D.palettes,P=Object.assign({{}},D.defaults),DEF=Object.assign({{}},D.defaults);
let W=1000,H=620,DPR=1,yaw=28*Math.PI/180,pitch=20*Math.PI/180,zoom=1,mode='solid',
 spin=true,n=32,drag=null,lastPinch=0,hlSeed=0,GEO=null,frame=0;
function resize(){{W=window.innerWidth||1000;H=window.innerHeight||620;DPR=window.devicePixelRatio||1;
 cv.width=Math.round(W*DPR);cv.height=Math.round(H*DPR);cv.style.width=W+'px';cv.style.height=H+'px';
 ctx.setTransform(DPR,0,0,DPR,0,0);draw();}}
function rot(p){{const x=p[0],y=p[1],z=p[2],cY=Math.cos(yaw),sY=Math.sin(yaw),cP=Math.cos(pitch),sP=Math.sin(pitch);
 const x1=x*cY-y*sY,y1=x*sY+y*cY;return [x1,z*cP-y1*sP,y1*cP+z*sP];}}
function project(p){{const q=rot(p),s=Math.min(W,H)/4.0*zoom;return [W/2+q[0]*s,H*0.60-q[1]*s,q[2]];}}
function hex(h){{return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];}}
function mix(a,b,t){{const A=hex(a),B=hex(b),t2=Math.max(0,Math.min(1,t));
 return 'rgb('+Math.round(A[0]+(B[0]-A[0])*t2)+','+Math.round(A[1]+(B[1]-A[1])*t2)+','+Math.round(A[2]+(B[2]-A[2])*t2)+')';}}
function alpha(c,a){{return c.replace('rgb(','rgba(').replace(')',','+a+')');}}
function rebuild(){{GEO=buildGeometry(P,P.n);}}
function colorOf(k,sh,g){{
 const p=PAL[P.palette]||PAL.pink, L=Math.max(1,P.layers), frac=g/L;
 let c;
 if(k==='petal'||k==='petalRib'){{c=mix(p.root,p.tip,0.15+0.55*frac+0.30*sh);
   if(sh>0.82)c=mix(p.root,p.glow,0.45+0.55*(sh-0.82)/0.18*(0.4+0.6*P.grad));}}
 else if(k==='pod'||k==='podMer')c=mix(p.pod,p.podTop,sh);
 else if(k==='podTop')c=p.podTop;
 else if(k==='seed'||k==='seedMer')c=mix(p.seed,p.glow,0.10+0.25*sh);
 else if(k==='hole')c=p.pod;
 else c=p.stem;
 return c;}}
function draw(){{
 if(!GEO)rebuild();
 ctx.fillStyle='#f3f7f8';ctx.fillRect(0,0,W,H);
 ctx.strokeStyle='#e3ecee';ctx.lineWidth=1;
 for(let x=0;x<W;x+=44){{ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();}}
 for(let y=0;y<H;y+=44){{ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();}}
 const ax=project([0,0,-0.3]),az=project([0,0,2.2]);
 ctx.strokeStyle='#cfdde0';ctx.setLineDash([5,5]);ctx.beginPath();ctx.moveTo(ax[0],ax[1]);ctx.lineTo(az[0],az[1]);ctx.stroke();ctx.setLineDash([]);
 if(mode!=='wire'){{
  const F=[];for(const f of GEO.faces){{const P3=[project(f[0]),project(f[1]),project(f[2])];
   F.push([P3,f[3],f[4],f[4],(P3[0][2]+P3[1][2]+P3[2][2])/3]);}}
  F.sort((a,b)=>a[4]-b[4]);
  const a=mode==='xray'?0.16:0.80;
  for(const [Q,k,sh,g,dep] of F){{
   ctx.fillStyle=alpha(colorOf(k,sh,g),a);
   ctx.beginPath();ctx.moveTo(Q[0][0],Q[0][1]);ctx.lineTo(Q[1][0],Q[1][1]);ctx.lineTo(Q[2][0],Q[2][1]);ctx.closePath();ctx.fill();}}
 }}
 const S=[];for(const s of GEO.segs){{const A=project(s[0]),B=project(s[1]);S.push([A,B,s[2],s[3],s[4],(A[2]+B[2])/2]);}}
 S.sort((x,y)=>x[5]-y[5]);
 for(const [A,B,k,g,sh,dep] of S){{
  let c=colorOf(k,sh,g),w=1.1,a=1;
  if(mode==='wire'){{w=k==='petal'?1.2:0.8;a=dep<0?0.55:1;}}
  else if(mode==='xray'){{w=0.8;a=0.55;}}
  else if(mode==='spec'){{const on=k==='pod'&&g===0;c=on?'#a8802f':'#c9d4d6';w=on?2.0:0.6;a=on?1:0.45;}}
  else {{w=dep<0?0.6:1.0;a=dep<0?0.35:0.92;}}
  if(hlSeed&&g===hlSeed&&(k==='seed'||k==='seedMer'||k==='hole')){{c='#a8802f';w=2.2;a=1;}}
  ctx.strokeStyle=alpha(c,a);ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.stroke();}}
 if(mode==='spec'){{const pts=[];for(let k=0;k<P.n;k++){{const q=k/P.n*Math.PI*2;
   pts.push(project([0.62*P.pod*Math.cos(q),0.62*P.pod*Math.sin(q),1.90]));}}
  for(const Q of pts){{ctx.fillStyle='#b03a2e';ctx.fillRect(Q[0]-2,Q[1]-2,4,4);}}}}
 const sp=D.spectrum[String(P.n)]||{{ripple:(1-Math.cos(Math.PI/P.n)),turn:360/P.n}};
 document.getElementById('live').textContent='yaw '+(yaw*180/Math.PI).toFixed(1)+'° · pitch '+(pitch*180/Math.PI).toFixed(1)+'°'
  +' · zoom '+zoom.toFixed(2)+' · n='+P.n+' · '+sp.ripple.toFixed(6)+'\\n'
  +'線段 '+GEO.stats.segments+' / 面 '+GEO.stats.faces+' / 瓣 '+GEO.stats.petals
  +' / 蓮子 '+GEO.stats.seeds+(hlSeed?' · 高亮 #'+hlSeed:'')+' · '+(mode==='solid'?'實體':mode==='wire'?'線稿':mode==='xray'?'透視':'譜系');
}}
function setMode(m){{mode=m;for(const [id,mm] of [['mSolid','solid'],['mWire','wire'],['mXray','xray'],['mSpec','spec']])
 document.getElementById(id).className=(mm===m?'btn on':'btn');draw();}}
['mSolid','mWire','mXray','mSpec'].forEach((id,i)=>document.getElementById(id).onclick=()=>
 setMode(['solid','wire','xray','spec'][i]));
const binds=[['layers','vLayers',0],['count','vCount',0],['open','vOpen',1],['curl','vCurl',1],
 ['pod','vPod',1],['seed','vSeed',1],['grad','vGrad',1],['n','vN',0]];
for(const [id,lb,dec] of binds)document.getElementById(id).oninput=function(){{
 P[id]=parseFloat(this.value);document.getElementById(lb).textContent=dec?this.value:(+this.value);
 rebuild();draw();}};
document.getElementById('palette').onchange=function(){{P.palette=this.value;draw();}};
document.getElementById('hl').onchange=function(){{hlSeed=+this.value;draw();}};
document.getElementById('rot').onclick=function(){{spin=!spin;this.className=spin?'btn on':'btn';}};
document.getElementById('reset').onclick=()=>{{Object.assign(P,DEF);yaw=28*Math.PI/180;pitch=20*Math.PI/180;zoom=1;
 hlSeed=0;for(const [id,lb,dec] of binds){{document.getElementById(id).value=P[id];
  document.getElementById(lb).textContent=dec?String(P[id]):P[id];}}
 document.getElementById('palette').value='pink';document.getElementById('hl').value='0';
 rebuild();draw();}};
const panel=document.getElementById('panel'),fab=document.getElementById('fab');
document.getElementById('fold').onclick=()=>{{panel.classList.add('collapsed');fab.style.display='block';}};
fab.onclick=()=>{{panel.classList.remove('collapsed');fab.style.display='none';}};
function down(x,y){{drag=[x,y];}}
function move(x,y){{if(!drag)return;yaw+=(x-drag[0])*0.008;pitch+=(y-drag[1])*0.006;
 pitch=Math.max(-1.4,Math.min(1.4,pitch));drag=[x,y];draw();}}
cv.addEventListener('mousedown',e=>down(e.offsetX,e.offsetY));
window.addEventListener('mousemove',e=>move(e.clientX,e.clientY));
window.addEventListener('mouseup',()=>{{drag=null;}});
cv.addEventListener('click',e=>{{if(!GEO)return;let best=0,bd=1e9;
 for(const s of GEO.seeds){{const Q=project([s.x,s.y,s.z]),d=Math.hypot(Q[0]-e.offsetX,Q[1]-e.offsetY);
  if(d<bd){{bd=d;best=s.id;}}}}
 hlSeed=bd<46?(hlSeed===best?0:best):0;document.getElementById('hl').value=String(hlSeed);draw();}});
cv.addEventListener('wheel',e=>{{e.preventDefault();zoom=Math.max(.45,Math.min(2.8,zoom*(e.deltaY>0?.92:1.08)));draw();}},{{passive:false}});
cv.addEventListener('touchstart',e=>{{e.preventDefault();const t=e.touches[0];down(t.clientX,t.clientY);}},{{passive:false}});
cv.addEventListener('touchmove',e=>{{e.preventDefault();const t=e.touches[0];move(t.clientX,t.clientY);
 if(e.touches.length===2){{const a=e.touches[0],b=e.touches[1],d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
  if(lastPinch){{zoom=Math.max(.45,Math.min(2.8,zoom*d/lastPinch));draw();}}lastPinch=d;}}}},{{passive:false}});
cv.addEventListener('touchend',()=>{{drag=null;lastPinch=0;}},{{passive:false}});
function loop(){{frame++;if(spin&&frame%2===0){{yaw+=0.006;draw();}}requestAnimationFrame(loop);}}
rebuild();document.getElementById('msg').style.display='none';resize();loop();
</script></body></html>'''
p=ROOT/"lotus_3d.html";p.write_text(HTML,encoding="utf-8")

# ---------- S3 四相位静态预览（Python 独立投影，第二路径） ----------
def render_phase(yaw_deg,pitch_deg,W=640,Hh=440):
    im=Image.new("RGB",(W,Hh),"#f3f7f8");dr=ImageDraw.Draw(im)
    try:font=ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",13)
    except Exception:font=ImageFont.load_default()
    for x in range(0,W,44):dr.line((x,0,x,Hh),fill="#e3ecee")
    for y in range(0,Hh,44):dr.line((0,y,W,y),fill="#e3ecee")
    Y,Pp=math.radians(yaw_deg),math.radians(pitch_deg);sc=min(W,Hh)/4.0
    def proj(q):
        x,y,z=q;x1=x*math.cos(Y)-y*math.sin(Y);y1=x*math.sin(Y)+y*math.cos(Y)
        return (W/2+(x1)*sc,Hh*0.60-(z*math.cos(Pp)-y1*math.sin(Pp))*sc,
                y1*math.cos(Pp)+z*math.sin(Pp))
    pal=pals["pink"]
    def hx(h):return tuple(int(h[i:i+2],16) for i in (1,3,5))
    def mix(a,b,t):
        A,B=hx(a),hx(b);t=max(0,min(1,t));return tuple(round(A[i]+(B[i]-A[i])*t) for i in range(3))
    def col(k,sh,g):
        L=max(1,EXPORT["params"]["layers"]);frac=g/L
        if k in ("petal","petalRib"):return mix(pal["root"],pal["tip"],0.15+0.55*frac+0.30*sh)
        if k in ("pod","podMer"):return mix(pal["pod"],pal["podTop"],sh)
        if k=="podTop":return hx(pal["podTop"])
        if k in ("seed","seedMer"):return mix(pal["seed"],pal["glow"],0.1+0.25*sh)
        if k=="hole":return hx(pal["pod"])
        return hx(pal["stem"])
    faces=[]
    for f in EXPORT["faces"]:
        Q=[proj(v) for v in f[:3]];faces.append((sum(q[2] for q in Q)/3,Q,col(f[3],f[4],f[4])))
    faces.sort(key=lambda x:x[0])
    for dep,Q,c in faces:
        dr.polygon([(q[0],q[1]) for q in Q],fill=tuple(min(255,int(v*0.92+18)) for v in c))
    segs=[]
    for s in EXPORT["segments"]:
        A,B=proj(s[0]),proj(s[1]);segs.append(((A[2]+B[2])/2,A,B,col(s[2],s[4],s[3])))
    segs.sort(key=lambda x:x[0])
    for dep,A,B,c in segs:dr.line((A[0],A[1],B[0],B[1]),fill=c,width=1)
    dr.text((10,Hh-22),f"yaw {yaw_deg}° · pitch {pitch_deg}° · 同一 buildGeometry 線段",font=font,fill="#4b7c88")
    return im
phases=[(28,20),(110,20),(205,64),(300,-6)]
ims=[render_phase(*q) for q in phases]
board=Image.new("RGB",(1280,880),"#eef3f5")
for i,im in enumerate(ims):board.paste(im,((i%2)*640,(i//2)*440))
prev=DESIGN/"19_蓮花_四相位.png";board.save(prev)

# ---------- S4 结果页 ----------
import base64
b64="data:image/png;base64,"+base64.b64encode(prev.read_bytes()).decode()
cf="".join(f'<tr><td>{k}</td><td>{v[0]} – {v[1]}</td><td><b>{v[2]}</b></td></tr>'
           for k,v in REF["form_parameters"].items() if isinstance(v,list) and len(v)==3)
st=EXPORT["stats"]
RESULT=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0"><title>盛開蓮花 3D 復刻結果｜step-37</title>
<style>body{{margin:0;background:#eef3f5;color:#2b3a2f;font-family:-apple-system,"PingFang SC","WenQuanYi Micro Hei",sans-serif;line-height:1.7}}
.w{{max-width:980px;margin:0 auto;padding:22px 16px 60px}}h1{{font-size:21px}}h2{{font-size:15px;margin:24px 0 8px;border-left:4px solid #e07aa0;padding-left:10px}}
.sub{{color:#7a8a7e;font-size:12px}}.cards{{display:flex;flex-wrap:wrap;gap:9px;margin:14px 0}}
.c{{flex:1;min-width:120px;background:#fff;border-radius:10px;padding:9px 12px;font-size:12px}}
.c b{{display:block;font-size:17px;color:#a8802f}}img{{width:100%;border-radius:8px;display:block;margin:10px 0}}
table{{border-collapse:collapse;width:100%;font-size:11px;background:#fff}}td,th{{border-bottom:1px solid #eee;padding:5px 8px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fff;border-left:4px solid #e07aa0;padding:9px 13px;font-size:12px;margin:12px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}code{{background:#f3f7f8;padding:1px 4px;font-size:10px}}
footer{{margin-top:26px;color:#8a9a8e;font-size:11px}}</style></head><body><div class="w">
<h1>🪷 盛開蓮花 · 九蓮子 · 3D 可旋轉（復刻並升級）</h1>
<div class="sub">STEP 37　|　主頁：<a href="lotus_3d.html">lotus_3d.html</a>（可直接拖著轉）　|　零 3D 庫 / 零外鏈 / 零圓橢圓原語</div>
<div class="cards"><div class="c"><b>{st['segments']}</b>線段</div><div class="c"><b>{st['faces']}</b>三角面</div>
<div class="c"><b>{st['petals']}</b>花瓣</div><div class="c"><b>9</b>蓮子（3×3）</div>
<div class="c"><b>32</b>等角線段 / 環</div><div class="c"><b>{p.stat().st_size//1024} KB</b>單文件</div></div>
<h2>一 · 四相位靜態預覽（Python 獨立投影讀同一份幾何）</h2><img src="{b64}" alt="莲花四相位">
<h2>二 · 復刻口徑對照（參數範圍與預設值逐項一致）</h2>
<table><tr><th>參數</th><th>範圍</th><th>預設</th></tr>{cf}</table>
<div class="note"><b>復刻</b>：8 個參數滑塊、5 配色、實體 / 線稿 / 透視三模式、自動轉、復位、折疊面板、
HUD、加載層、中央蓮蓬、九宮格 3×3 蓮子、孔環、花莖、瓣根→瓣尖漸變。
<b>更好</b>：零 3D 庫與零外鏈（718KB 內聯引擎 → {p.stat().st_size//1024}KB 單文件）、
零圓橢圓原語（圓=線取極限）、新增<b>線密度 n 譜系</b>（6–48）、
<b>九蓮子點選編號高亮</b>、實時 360° 相位與線段/面讀數、落實鏈面板、
無頭真跑與反事實門。</div>
<h2>三 · 幾何與落實鏈</h2>
<div class="note">花瓣貝塞爾輪廓近似 → 線段網格 + 三角面；蓮蓬 5 層等角環；
每粒蓮子 5 緯環 + 經線；孔環 2 圈。每層瓣數 <code>round(count·(0.6+0.4·frac))</code>，
層相位 <code>L·0.3</code>，與形制參考一致。幾何只有一份：
<code>scripts/lotus_geometry.js</code>，HTML 內嵌同一 <code>buildGeometry()</code>，
Node 匯出 <code>runs/lotus_geometry_segments.json</code> 供對照板與門復用。</div>
<div class="note warn"><b>落實鏈 disposition</b>：用戶離線版 HTML 為形制與交互的有效參考（只讀），
生效層為本頁參數與幾何；<b>明確不生效</b>：其內聯 3D 引擎源碼、既有 spec / dna / 網格 / 閾值 / 門、
既有案例歸屬（不裁決、不新建案例目錄）。</div>
<div class="note warn"><b>誠實</b>：用戶離線版為 AI 生成 HTML、只作形制與交互參考，非工程圖紙；
色值取自其色系預設（只讀登記），幾何與渲染獨立實現；花瓣輪廓與蓮子為等角線段近似，
非 NURBS / 布林精確求交；n 線密度為顯示層等角重採樣示意；UNSET 未填、概念級非工程圖紙；
引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。</div>
<footer>萬有靈助 · 器物造像　|　STEP 37　|　1 張內嵌圖，0 個外部資源</footer></div></body></html>'''
(ROOT/"lotus_result.html").write_text(RESULT,encoding="utf-8")

ext=re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+',HTML)
print(json.dumps({"html":str(p),"bytes":p.stat().st_size,"ref_bytes":REF_BYTES,
 "result":str(ROOT/'lotus_result.html'),"preview":str(prev),
 "data":str(ROOT/'runs/lotus_3d_data.json'),"ref":str(OUT/'form_reference.json'),
 "stats":st,"circle":HTML.count("<circle"),"ellipse":HTML.count("<ellipse"),
 "script_src":len(re.findall(r'<script[^>]+src=',HTML)),"external":len(ext)},ensure_ascii=False,indent=1))
