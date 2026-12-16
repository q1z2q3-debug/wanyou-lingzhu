# -*- coding: utf-8 -*-
"""step-31 · 升级后的水洗 3D 可旋转 HTML（真源双锥菱形形制，单文件零外链）

把 step-29 升级口径做成**可交互**产物：
  · 几何源 = runs/washer_biconical/mesh.obj（step-31 真源双锥菱形回转，512 顶点 / 1024 面）
    实测导出 32 角向 × 8 个 z 层 × 内外壁环，全部以**线段**内嵌
  · Canvas 2D 手写旋转矩阵 + 正交投影 + 深度排序，不引 three.js / 不引任何 CDN
  · 鼠标拖拽 / 触摸拖拽 / 滚轮缩放 / 自动旋转 / 重置
  · 线密度 n 滑块（6~48）：现场重采样等角线段，演示「圆 = 线取极限」
    （如实：重采样为显示示意，不改网格、不改 spec/真源）
  · 模式：線框 / 譜系（高亮 n 条等角线段）/ 實體（三角面深度着色）

只读来源：runs/washer_biconical/mesh.obj、specs/washer_biconical_truth.json、
projects/bodhi-water-washer/line_profile/line_density.json、
runs/washer_form_truth/measurements.json
复跑：python3 scripts/build_washer_3d.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "washer_3d.html"
DATA_OUT = ROOT / "runs/washer_3d_data.json"
SPEC = json.loads((ROOT / "specs/washer_biconical_truth.json").read_text(encoding="utf-8"))
FORM = json.loads((ROOT / "runs/washer_form_truth/measurements.json").read_text(encoding="utf-8"))
PROF = json.loads((ROOT / "projects/bodhi-water-washer/line_profile/line_density.json").read_text(encoding="utf-8"))
LD = json.loads((ROOT / "runs/line_density_design/experiments.json").read_text(encoding="utf-8"))
SPECTRUM = LD["spectrum"]

# ---------- 1. 从 obj 实测导出 ----------
lines = (ROOT / "runs/washer_biconical/mesh.obj").read_text(encoding="utf-8").splitlines()
V = np.array([[float(x) for x in l.split()[1:4]] for l in lines if l.startswith("v ")])
verts = np.unique(np.round(V, 4), axis=0)
idx = {tuple(np.round(v, 4)): i for i, v in enumerate(verts)}
faces = []
for l in lines:
    if l.startswith("f "):
        s = l.split()[1:4]
        try:
            faces.append([idx[tuple(np.round(V[int(t.split("/")[0]) - 1], 4))] for t in s])
        except (KeyError, ValueError):
            pass
zs = np.unique(np.round(verts[:, 2], 3))
rings = []
for z in zs:
    q = verts[np.abs(verts[:, 2] - z) < 1e-3]
    rr = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2)
    for r in np.unique(np.round(rr, 1)):   # 容差 0.05：obj 四位小数会把同一半径裂成 130.455/130.456
        sel = q[np.abs(rr - r) < 0.05]
        th = np.arctan2(sel[:, 1], sel[:, 0])
        sel = sel[np.argsort(th)]
        rings.append({"z": float(z), "r": float(np.mean(rr[np.abs(rr - r) < 0.05])),
                      "pts": [[round(float(p[0]), 4), round(float(p[1]), 4), round(float(p[2]), 4)]
                              for p in sel]})
rings.sort(key=lambda x: (x["z"], x["r"]))
assert len(verts) == 512 and len(faces) == 1024 and len(rings) == 16
assert all(len(x["pts"]) == 32 for x in rings)

DATA = {
    "name": "舍利子空相水洗 · 真源雙錐菱形形制 3D 可旋轉",
    "step": "step-31（承接 step-30 可交互產物 / step-29 升級 / step-27 圓=線取極限 / R49 真源仲裁）",
    "spec": SPEC,
    "form_truth": FORM["form_conclusion"],
    "front_measure": FORM["front_view"],
    "top_measure": FORM["top_view"],
    "profile": PROF["spectrum_coordinate"],
    "line_density": PROF["line_density"],
    "spectrum": {n: {"ripple": SPECTRUM[str(n)]["azimuth_ripple"],
                     "analytic": SPECTRUM[str(n)]["analytic_1_minus_cos"],
                     "turn": SPECTRUM[str(n)]["turn_angle_deg"]}
                 for n in [6, 8, 12, 16, 24, 32, 48]},
    "mesh": {"vertices": len(verts), "faces": len(faces), "rings": len(rings),
             "segments_per_ring": 32, "z_levels": len(zs), "angles_deg": 360 / 32,
             "form": "biconical_rotational", "max_radius": SPEC["sections"][4][1],
             "equator_z": SPEC["sections"][4][0], "height": SPEC["sections"][-1][0]},
    "vertices": [[round(float(x), 4) for x in v] for v in verts],
    "rings": rings,
    "faces": faces,
    "source": "runs/washer_biconical/mesh.obj（只讀導出）",
    "claim": PROF["claim"],
}
DATA_OUT.parent.mkdir(parents=True, exist_ok=True)
DATA_OUT.write_text(json.dumps(DATA, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- 2. 静态预览图（同一投影口径，Python 侧画一张图证） ----------
def preview(path, W=1100, H=760):
    im = Image.new("RGB", (W, H), "#f6f1e7"); d = ImageDraw.Draw(im)
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", 22)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", 13)
        f3 = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", 11)
    except Exception:
        f1 = f2 = f3 = ImageFont.load_default()
    d.rectangle([14, 14, W-14, H-14], outline="#ded3bf")
    d.text((34, 30), "舍利子空相水洗 · 真源雙錐菱形形制（靜態預覽）", font=f1, fill="#2a2622")
    d.text((34, 62), "STEP 31 / 06  |  雙錐菱形：小口→赤道腰線→下錐→矮圈足  |  32 條等角線段 × 16 環  |  拖拽旋轉 · n 可調",
           font=f2, fill="#4b7c88")
    yaw, pitch, sc = math.radians(28), math.radians(18), 1.05
    cY, sY, cP, sP = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    cx, cy = 560, 430
    def rot(p):
        # obj: (x,y) 为水平面，z 为竖直高度轴；yaw 绕 z，pitch 为俯仰
        x, y, z = p
        x1, y1 = x*cY - y*sY, x*sY + y*cY
        return [cx + x1*sc, cy - (z*cP - y1*sP)*sc, y1*cP + z*sP]
    segs = []
    for rg in rings:
        P = rg["pts"]
        for k in range(32):
            segs.append((rot(P[k]), rot(P[(k+1) % 32]), 0))
    lv = {}
    for rg in rings: lv.setdefault(rg["z"], []).append(rg["r"])
    lv = sorted((z, sorted(rs)) for z, rs in lv.items())
    def polar(r, z, k):
        t = 2*math.pi*k/32
        return [r*math.cos(t), r*math.sin(t), z]
    for i in range(len(lv)-1):
        za, ra = lv[i]; zb, rb = lv[i+1]
        for t in range(max(len(ra), len(rb))):
            A, B = ra[min(t, len(ra)-1)], rb[min(t, len(rb)-1)]
            for k in range(0, 32, 2):
                segs.append((rot(polar(A, za, k)), rot(polar(B, zb, k)), 1))
    for z, rs in lv:
        if len(rs) > 1:
            for k in range(0, 32, 4):
                segs.append((rot(polar(rs[0], z, k)), rot(polar(rs[-1], z, k)), 1))
    segs.sort(key=lambda s: (s[0][2] + s[1][2]) / 2)
    for A, Bt, kind in segs:
        dep = (A[2] + Bt[2]) / 2
        col = "#8d8578" if dep < 0 else ("#2a2622" if kind == 0 else "#4b7c88")
        d.line([A[0], A[1], Bt[0], Bt[1]], fill=col, width=1)
    d.line([34, 100, W-34, 100], fill="#ded3bf")
    d.text((34, H-95), "真源形制：口/腰 0.6279　足/腰 0.5393　赤道 0.523·H　|　n=32 起伏 0.004604 / 上界 0.004815 / 外角 11.25°",
           font=f2, fill="#a8802f")
    d.text((34, H-70), "圓 = 線取極限的視覺效果；本頁全部由線段畫成，零 3D 庫、零外鏈、零圓/橢圓原語（R49 真源仲裁後的新形制）",
           font=f3, fill="#4b7c88")
    d.text((34, H-48), "只讀導出 runs/washer_biconical/mesh.obj；名義尺度 350/250/200 非工程尺寸；UNSET 未填；概念級非工程圖紙",
           font=f3, fill="#b03a2e")
    im.save(path)

PREV = ROOT / "design/12_水洗3D可旋轉_靜態預覽.png"
preview(PREV)

# ---------- 3. 单文件 HTML ----------
blob = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))
HTML = r'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0,user-scalable=no">
<title>舍利子空相水洗 · 真源雙錐菱形形制 3D 可旋轉｜step-31</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f1e7;color:#2a2622;
 font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.7}
.wrap{max-width:1080px;margin:0 auto;padding:18px 14px 46px}
h1{font-size:21px;margin:0 0 4px;letter-spacing:.5px}
.sub{color:#7a6f5c;font-size:12px;margin-bottom:12px}
.stage{position:relative;background:#fffdf8;border:1px solid #ded3bf;overflow:hidden}
canvas{display:block;width:100%;height:auto;touch-action:none;cursor:grab}
canvas:active{cursor:grabbing}
.hud{position:absolute;left:12px;top:10px;font-size:11px;color:#4b7c88;
 background:rgba(255,253,248,.86);padding:5px 9px;border-left:2px solid #a8802f;pointer-events:none}
.badge{position:absolute;right:12px;top:10px;font-size:11px;color:#a8802f;
 background:rgba(255,253,248,.86);padding:5px 9px;pointer-events:none}
.ctrl{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:12px 0;
 background:#fffdf8;border:1px solid #ded3bf;padding:10px 12px}
button{background:#fffdf8;border:1px solid #4b7c88;color:#2a2622;padding:6px 12px;
 font-size:12px;cursor:pointer;font-family:inherit;border-radius:2px}
button.on{background:#4b7c88;color:#fffdf8}
.ctrl label{font-size:12px;color:#7a6f5c}
input[type=range]{width:190px;accent-color:#a8802f}
.nval{font-size:15px;color:#a8802f;min-width:132px;font-weight:bold}
.grid{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.card{flex:1;min-width:150px;background:#fffdf8;border-left:3px solid #4b7c88;padding:9px 11px;font-size:12px}
.card b{display:block;font-size:17px;color:#a8802f}
.note{background:#fffdf8;border-left:4px solid #a8802f;padding:9px 13px;font-size:12px;margin:12px 0}
.warn{border-left-color:#b03a2e;color:#7a352c}
code{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:11px}
footer{margin-top:22px;color:#7a6f5c;font-size:11px}
@media(max-width:640px){.stage{margin:0 -2px}input[type=range]{width:140px}.nval{min-width:110px}}
</style></head><body><div class="wrap">
<h1>舍利子空相水洗 · 真源雙錐菱形形制 3D 可旋轉</h1>
<div class="sub">STEP 31　|　R49 真源仲裁：4 圖為有效真源，形制重建為雙錐菱形　|　32 條等角線段 × 16 環　|　單文件零外鏈、零 3D 庫</div>
<div class="stage"><canvas id="cv" width="1000" height="620"></canvas>
<div class="hud" id="hud">yaw 28.0° · pitch 18.0° · zoom 1.00</div>
<div class="badge" id="badge">線框模式 · n=32</div></div>
<div class="ctrl">
<button id="bWire" class="on">線框</button>
<button id="bSpec">譜系高亮</button>
<button id="bSolid">實體</button>
<button id="bSpin">自動旋轉</button>
<button id="bReset">重置視角</button>
<label>線密度 n</label><input id="rng" type="range" min="6" max="48" step="1" value="32">
<span class="nval" id="nval">n=32 · 0.004604</span>
</div>
<div class="grid">
<div class="card"><b>n = 32</b>等角線段 / 環</div>
<div class="card"><b>0.004604</b>360° 方位起伏</div>
<div class="card"><b>0.004815</b>解析上界 1−cos(π/n)</div>
<div class="card"><b>11.25°</b>相鄰段外角</div>
<div class="card"><b>512 / 1024</b>頂點 / 面</div></div>
<div class="note"><b>怎麼玩</b>：在圖上拖拽（手機直接手指拖）改 yaw / pitch，滾輪或雙指縮放；
按「自動旋轉」看 360° 相位；拖「線密度 n」滑塊，從 n=6 的六折角一路拉到 n=48，
親眼看見<b>線排到極致時被讀成「圓」</b> —— 這就是 step-27 的認知、step-29 的升級口徑。
「譜系高亮」只點亮一個斷面環的 n 條等角線段，「實體」用三角面深度著色對照。</div>
<div class="note"><b>同源證據</b>：幾何由 <code>runs/washer_biconical/mesh.obj</code> 只讀導出
（step-31 按用戶點名的 4 張真源圖重建雙錐菱形母線，512 頂點 / 1024 面 / 邊界邊 0 / 非流形邊 0）；
真源實測：口/腰 <b>0.6279</b>、足/腰 <b>0.5393</b>、赤道在 <b>0.523·H</b>、俯視放射網平均 <b>11.04°</b>（與 n=32 的 11.25° 同族）；
譜系讀數取自 <code>line_profile/line_density.json</code> 與 <code>runs/line_density_design/experiments.json</code>，
與案例清單 step-29 追加章節逐項一致。旋轉矩陣、投影、深度排序全在本頁手寫，<b>沒引 three.js、沒引 CDN、沒用任何圓/橢圓原語</b>。</div>
<div class="note warn"><b>誠實</b>：n 滑塊是<b>顯示層等角重採樣示意</b>，不改網格 / spec / 2D 真源 / wire6 / 既有閾值；
解析值為連續方位上界，360 整數度採樣誤差有界；
名義尺寸 350/250/200 與 AI 圖像素不自洽（高/徑 0.714 vs 0.605、足/腰 0.571 vs 0.539）已逐條登記，
形制按實測比例建模、不取標註平均；舊 <code>specs/washer_rotational.json</code> 降歷史旁證、不刪不改名；
wire6 造型掛名等既有矛盾只登記不擅修；UNSET 未填；概念級、非工程圖紙。引擎仍 7、技能不增、增長形態仍 15。</div>
<footer>萬有靈助 · 器物造像　|　STEP 31　|　真源形制重建後的水洗 3D 可旋轉　|　本頁 0 個外部資源</footer>
</div>
<script>
const D = __DATA__;
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const hud=document.getElementById('hud'),badge=document.getElementById('badge');
const rng=document.getElementById('rng'),nval=document.getElementById('nval');
let yaw=28*Math.PI/180,pitch=18*Math.PI/180,zoom=1,mode='wire',spin=false,n=32,drag=null,lastPinch=0;
const INK='#2a2622',CYAN='#4b7c88',SAND='#ded3bf',GOLD='#a8802f',RED='#b03a2e',PAPER='#fffdf8';
function rot(p){const x=p[0],y=p[1],z=p[2],cY=Math.cos(yaw),sY=Math.sin(yaw),cP=Math.cos(pitch),sP=Math.sin(pitch);
 const x1=x*cY-y*sY,y1=x*sY+y*cY;return [x1,z*cP-y1*sP,y1*cP+z*sP];}
function project(p){const q=rot(p),s=1.05*zoom;return [500+q[0]*s,480-q[1]*s,q[2]];}
function ringPts(rg,N){const out=[];for(let k=0;k<N;k++){const t=2*Math.PI*k/N;out.push([rg.r*Math.cos(t),rg.r*Math.sin(t),rg.z]);}return out;}
function levels(){const m=new Map();
 for(const rg of D.rings){if(!m.has(rg.z))m.set(rg.z,[]);m.get(rg.z).push(rg.r);}
 return [...m.entries()].sort((a,b)=>a[0]-b[0]).map(([z,rs])=>[z,rs.sort((a,b)=>a-b)]);}
function polar(r,z,k,N){const t=2*Math.PI*k/N;return [r*Math.cos(t),r*Math.sin(t),z];}
function segments(N){const S=[],LV=levels();
 for(let ri=0;ri<D.rings.length;ri++){const P=ringPts(D.rings[ri],N);
  for(let k=0;k<N;k++)S.push([P[k],P[(k+1)%N],0,ri]);}
 // 跨 z 層：半徑鏈按大小順序配對（小對小=內壁、大對大=外壁），腹段長直壁也連上
 for(let i=0;i<LV.length-1;i++){const [za,ra]=LV[i],[zb,rb]=LV[i+1],m=Math.max(ra.length,rb.length);
  for(let t=0;t<m;t++){const A=ra[Math.min(t,ra.length-1)],B=rb[Math.min(t,rb.length-1)];
   for(let k=0;k<N;k+=2)S.push([polar(A,za,k,N),polar(B,zb,k,N),1,i]);}}
 // 同 z 層內外壁徑向線（口沿/底厚度）
 for(const [z,rs] of LV)if(rs.length>1){for(let k=0;k<N;k+=4)
  S.push([polar(rs[0],z,k,N),polar(rs[rs.length-1],z,k,N),1,0]);}
 return S;}
function draw(){
 ctx.fillStyle=PAPER;ctx.fillRect(0,0,1000,620);
 // 米格紙底（仍為線段，不用任何圓原語）
 ctx.strokeStyle='#efe8d8';ctx.lineWidth=1;
 for(let x=0;x<1000;x+=40){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,620);ctx.stroke();}
 for(let y=0;y<620;y+=40){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(1000,y);ctx.stroke();}
 // 基準軸
 const ax=project([0,0,0]),az=project([0,0,250]);
 ctx.strokeStyle=SAND;ctx.setLineDash([5,5]);ctx.beginPath();ctx.moveTo(ax[0],ax[1]);ctx.lineTo(az[0],az[1]);ctx.stroke();ctx.setLineDash([]);
 if(mode==='solid'){
  const F=[];for(const f of D.faces){const P=[project(D.vertices[f[0]]),project(D.vertices[f[1]]),project(D.vertices[f[2]])];
   F.push([P,(P[0][2]+P[1][2]+P[2][2])/3]);}
  F.sort((a,b)=>a[1]-b[1]);
  for(const [P,dep] of F){const u=[P[1][0]-P[0][0],P[1][1]-P[0][1]],v=[P[2][0]-P[0][0],P[2][1]-P[0][1]];
   const cr=u[0]*v[1]-u[1]*v[0];if(cr<=0)continue;const sh=Math.min(1,Math.abs(cr)/9000);
   ctx.fillStyle='rgba(122,111,92,'+(0.10+0.42*sh).toFixed(3)+')';
   ctx.beginPath();ctx.moveTo(P[0][0],P[0][1]);ctx.lineTo(P[1][0],P[1][1]);ctx.lineTo(P[2][0],P[2][1]);ctx.closePath();ctx.fill();}
 }
 const S=segments(n),pp=[];
 for(const [a,b,k,ri] of S){const A=project(a),B=project(b);pp.push([A,B,k,ri,(A[2]+B[2])/2]);}
 pp.sort((x,y)=>x[4]-y[4]);
 const hiIdx=Math.floor(D.rings.length/2),hi=D.rings[hiIdx];
 for(const [A,B,k,ri,dep] of pp){
  let c=dep<0?'#a79e8e':(k===0?INK:CYAN),w=dep<0?0.8:1.2;
  if(mode==='spec'){if(k===0&&ri===hiIdx){c=GOLD;w=2.4;}
   else{c=dep<0?'#d8cfbe':'#c9bfae';w=0.7;}}
  if(mode==='solid'){c=dep<0?'rgba(160,150,135,.25)':'rgba(42,38,34,.55)';w=0.7;}
  ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.stroke();}
 // n 條等角線段的起點（譜系高亮時）
 if(mode==='spec'){const P=ringPts(hi,n);for(const q of P){const Q=project(q);
  ctx.fillStyle=RED;ctx.fillRect(Q[0]-1.5,Q[1]-1.5,3,3);}}
 hud.textContent='yaw '+(yaw*180/Math.PI).toFixed(1)+'° · pitch '+(pitch*180/Math.PI).toFixed(1)+'° · zoom '+zoom.toFixed(2);
 badge.textContent=(mode==='wire'?'線框模式':mode==='spec'?'譜系高亮':'實體模式')+' · n='+n;
}
function setMode(m){mode=m;for(const [id,mm] of [['bWire','wire'],['bSpec','spec'],['bSolid','solid']])
 document.getElementById(id).className=(mm===m?'on':'');draw();}
document.getElementById('bWire').onclick=()=>setMode('wire');
document.getElementById('bSpec').onclick=()=>setMode('spec');
document.getElementById('bSolid').onclick=()=>setMode('solid');
document.getElementById('bSpin').onclick=e=>{spin=!spin;e.target.className=spin?'on':'';};
document.getElementById('bReset').onclick=()=>{yaw=28*Math.PI/180;pitch=18*Math.PI/180;zoom=1;draw();};
rng.oninput=e=>{n=+e.target.value;const s=D.spectrum[n]||{ripple:(1-Math.cos(Math.PI/n)),turn:360/n};
 nval.textContent='n='+n+' · '+(s.ripple||0).toFixed(6);draw();};
function down(x,y){drag=[x,y];}
function move(x,y){if(!drag)return;yaw+=(x-drag[0])*0.008;pitch+=(y-drag[1])*0.006;
 pitch=Math.max(-1.4,Math.min(1.4,pitch));drag=[x,y];draw();}
cv.addEventListener('mousedown',e=>down(e.offsetX*1000/cv.clientWidth,e.offsetY*620/cv.clientHeight));
window.addEventListener('mousemove',e=>{if(drag)move(e.clientX-cv.getBoundingClientRect().left,e.clientY-cv.getBoundingClientRect().top);});
window.addEventListener('mouseup',()=>drag=null);
cv.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.45,Math.min(2.6,zoom*(e.deltaY>0?.92:1.08)));draw();},{passive:false});
cv.addEventListener('touchstart',e=>{e.preventDefault();if(e.touches.length===1){const r=cv.getBoundingClientRect();
 drag=[(e.touches[0].clientX-r.left)*1000/r.width,(e.touches[0].clientY-r.top)*620/r.height];}
 else if(e.touches.length===2){lastPinch=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);drag=null;}},{passive:false});
cv.addEventListener('touchmove',e=>{e.preventDefault();const r=cv.getBoundingClientRect();
 if(e.touches.length===1&&drag){move((e.touches[0].clientX-r.left)*1000/r.width,(e.touches[0].clientY-r.top)*620/r.height);}
 else if(e.touches.length===2){const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);
  if(lastPinch){zoom=Math.max(.45,Math.min(2.6,zoom*d/lastPinch));draw();}lastPinch=d;}},{passive:false});
cv.addEventListener('touchend',()=>{drag=null;lastPinch=0;});
function loop(){if(spin){yaw+=0.006;draw();}requestAnimationFrame(loop);}
draw();loop();
</script></body></html>'''
HTML = HTML.replace("__DATA__", blob)
OUT.write_text(HTML, encoding="utf-8")
print(json.dumps({"html": str(OUT), "bytes": OUT.stat().st_size,
                  "data": str(DATA_OUT), "preview": str(PREV),
                  "vertices": len(verts), "faces": len(faces), "rings": len(rings),
                  "n_default": 32, "n_range": [6, 48]}, ensure_ascii=False, indent=1))
