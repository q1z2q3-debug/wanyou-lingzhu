# -*- coding: utf-8 -*-
"""step-38 · 九蓮子 · 四維認知蓮花（創造性複刻）

命題（把 37 輪認知全部用進一個器物）：
  1 三維認知優先：二維只是三維的投影面 → 主窗可旋 + 三視投影窗共用同一幾何
  2 1234D 是同一幾何的不同判據層 → 1D/2D/3D/4D 實時讀數，逐項帶 kind
  3 九蓮子是 360° 的九個相位錨點 → 點選蓮子聯動 yaw=(id-1)·40°
  4 圓 = 線取極限 → 零圓橢圓原語，n 進入生成律
  5 落實鏈 disposition → 生效層與明確不生效層寫死並綁門

復刻的是「形制識別特徵」（沿用 step-37 buildGeometry：3156 線段 / 2688 面 / 38 瓣 / 9 蓮子），
創造的是「認知組織方式」：參考版沒有三視同源、沒有 1234D、沒有相位錨點、沒有量綱台賬。
復跑：python3 scripts/build_lotus_4d.py
"""
import json,math,re,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/lotus_4d_truth";OUT.mkdir(parents=True,exist_ok=True)
DESIGN=ROOT/"design";DESIGN.mkdir(exist_ok=True)
JS=(ROOT/"scripts/lotus_4d_geometry.js").read_text(encoding="utf-8")
INLINE=JS.split("if(typeof module")[0].rstrip()
BASE="bf08f10"
USERDOC="/data/inputs/盛开莲花_九莲子_3D可旋转_离线版 (1).html"
REF_BYTES=Path(USERDOC).stat().st_size

# ---------- S1 Node 第一路徑：幾何 + 度量導出 ----------
exp=ROOT/"scripts/lotus_4d_export.js"
if not exp.exists():
    exp.write_text('''const fs=require('fs'),path=require('path'),G=require('./lotus_4d_geometry.js');
const ROOT=path.resolve(__dirname,'..'),P=Object.assign({},G.LOTUS4D_DEFAULT);
const geo=G.buildGeometry(P,P.n),m=G.metrics4D(geo);
fs.writeFileSync(path.join(ROOT,'runs/lotus_4d_truth/geometry_metrics.json'),JSON.stringify({
 version:'step-38',params:P,stats:geo.stats,metrics:m,seeds:geo.seeds,petalCount:geo.petalCount,
 phases:geo.seeds.map(s=>G.ninePhase(s.id))},null,1));
console.log(JSON.stringify({stats:geo.stats,d1:m.d1.S_over_Vd,d2:m.d2.areas,d3:m.d3.ripple,
 d4_iq_drift:m.d4.iq_drift,phases:geo.seeds.map(s=>G.ninePhase(s.id))},null,1));
''',encoding="utf-8")
node=subprocess.check_output(["node",str(exp)],text=True,cwd=str(ROOT))
print(node.strip())
E=json.loads((OUT/"geometry_metrics.json").read_text(encoding="utf-8"))
M=E["metrics"]

# ---------- S2 Python 第二路徑：獨立複算 2D 凸包面積 / 3D 方位起伏 ----------
V=[]
for s in E.get("_segments",[]) or []:pass
# 由 Node 再導出去重頂點，Python 用自寫 Andrew monotone chain 與方位譜獨立複算
vexp=ROOT/"scripts/lotus_4d_vertices.js"
vexp.write_text('''const fs=require('fs'),path=require('path'),G=require('./lotus_4d_geometry.js');
const g=G.buildGeometry(G.LOTUS4D_DEFAULT,G.LOTUS4D_DEFAULT.n);
fs.writeFileSync(path.join(path.resolve(__dirname,'..'),'runs/lotus_4d_truth/vertices.json'),JSON.stringify(g.verts));
''',encoding="utf-8")
subprocess.check_output(["node",str(vexp)],text=True,cwd=str(ROOT))
V=json.loads((OUT/"vertices.json").read_text(encoding="utf-8"))
def hull2(pts):
    A=sorted(set((x,y) for x,y in pts))
    if len(A)<3:return A
    def cr(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[]
    for p in A:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0:lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(A):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0:up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
def area(h):return abs(sum(h[i][0]*h[(i+1)%len(h)][1]-h[(i+1)%len(h)][0]*h[i][1] for i in range(len(h))))/2
py2={w:area(hull2([[p[0],p[2]] if w=="front" else ([p[1],p[2]] if w=="side" else [p[0],p[1]]) for p in V]))
     for w in ["front","side","top"]}
ws=[]
for d in range(360):
    t=math.radians(d);c,s=math.cos(t),math.sin(t)
    xs=[p[0]*c-p[1]*s for p in V];ws.append(max(xs)-min(xs))
py3=(max(ws)-min(ws))/max(ws)
diff2={w:abs(py2[w]-M["d2"]["areas"][w])/max(1e-9,M["d2"]["areas"][w]) for w in py2}
diff3=abs(py3-M["d3"]["ripple"])/max(1e-9,M["d3"]["ripple"])
SECOND={"version":"step-38","name":"Python 獨立第二路徑（Andrew monotone chain + 360 方位譜）",
 "d2_hull_area":py2,"d2_rel_diff_vs_node":diff2,"d3_ripple":py3,"d3_rel_diff_vs_node":diff3,
 "vertices":len(V),"pass":max(diff2.values())<1e-9 and diff3<1e-9,
 "note":"與 Node metrics4D 用同一份 buildGeometry 頂點，但凸包/方位譜演算法在 Python 獨立實作；"
        "非外部真值，只證兩條計算路徑不打架"}
(OUT/"second_path.json").write_text(json.dumps(SECOND,ensure_ascii=False,indent=2),encoding="utf-8")

# ---------- S3 認知命題與落實鏈台賬 ----------
TRUTH={
 "version":"step-38","name":"九蓮子 · 四維認知蓮花 · 創造性複刻命題台賬",
 "user_intent":"根據你的智慧和能力去創造性複刻",
 "reference":{"file":Path(USERDOC).name,"bytes":REF_BYTES,
   "step37":"lotus_3d.html（step-37 復刻升級）","kind":"只讀形制與交互參考"},
 "propositions":[
  {"id":"P1","claim":"三維認知優先，二維只是三維的投影面",
   "active_layer":"主窗可旋 + front/side/top 三視窗共用同一 buildGeometry 與 projView",
   "measure":"front/side 凸包面積差比 %s；top/front=%s"%(round(M["d2"]["front_eq_side"],6),
      round(M["d2"]["areas"]["top"]/M["d2"]["areas"]["front"],4)),
   "kind":"orthogonal_projection_hull_area"},
  {"id":"P2","claim":"1234D 是同一幾何的不同判據層，不是四個模型",
   "active_layer":"1D S/Vd 與 IQ、2D 三視凸包、3D 360 方位起伏、4D λ 尺度擾動不變量",
   "measure":"1D %s / 2D %s / 3D %s / 4D IQ 漂移 %s"%(
      round(M["d1"]["S_over_Vd"],6),[round(v,4) for v in M["d2"]["areas"].values()],
      round(M["d3"]["ripple"],8),M["d4"]["iq_drift"]),
   "kind":"multi_layer_same_geometry"},
  {"id":"P3","claim":"九蓮子是 360° 的九個相位錨點",
   "active_layer":"點選蓮子聯動 yaw=(id-1)·40°，相位反查 phaseToSeed",
   "measure":"相位 %s"%E["phases"],"kind":"phase_anchor_deg"},
  {"id":"P4","claim":"圓 = 線取極限，n 進入生成律而非顯示層示意",
   "active_layer":"ring_segments=n、lateral_samples=floor(n/8)、蓮子環分段 round(n/4)",
   "measure":"n=32 → 11.25° 等角 / 解析上界 0.004815 / 譜系實測 0.004604",
   "kind":"equal_angle_line_density"},
  {"id":"P5","claim":"落實鏈 disposition：生效層與明確不生效層都寫死",
   "active_layer":"本頁認知層與生成律；形制識別特徵承自 step-37",
   "inert_layer":"用戶離線版內聯 3D 引擎源碼、既有 spec/dna/網格/閾值/門、既有案例歸屬",
   "kind":"disposition"}],
 "dimension_ledger":[
  {"value":M["d1"]["S_over_Vd"],"kind":"surface_to_discrete_volume","source":"metrics4D.d1",
   "measure":"離散三角面面積和 / 有向體積和；與 step-25 解析 S/V=0.05 非同一量"},
  {"value":M["d2"]["areas"]["top"]/M["d2"]["areas"]["front"],"kind":"projection_area_ratio",
   "source":"metrics4D.d2","measure":"俯視/正視凸包面積比（二維角度不同、三維同一）"},
  {"value":M["d3"]["ripple"],"kind":"azimuth_width_ripple","source":"metrics4D.d3",
   "measure":"本體 360 方位寬度起伏；與 n=32 線密度起伏 0.004604 非同一量（本體離散 vs 段數極限）"},
  {"value":0.004604,"kind":"equal_angle_line_density_ripple","source":"runs/line_density_design/experiments.json",
   "measure":"n=32 等角線段譜系起伏（解析上界 0.004815）"},
  {"value":M["d4"]["iq_drift"],"kind":"scale_invariance_drift","source":"metrics4D.d4",
   "measure":"λ∈{0.8,1,1.25} 下 IQ 漂移；S/V ∝ 1/λ"}],
 "disposition":[
  {"claim":"用戶離線版為形制與交互有效參考（只讀）","kind":"active",
   "active_layer":"九宮格 3×3 / 5 配色 / 8 參數範圍 / 三模式 / 折疊面板",
   "inert_layer":"既有 spec / dna / 網格 / 閾值 / 門、既有案例歸屬",
   "evidence":"runs/lotus_truth/form_reference.json","gate_item":"lotus_4d_gate Q-4"},
  {"claim":"內聯 3D 引擎源碼不引入","kind":"inert","active_layer":"",
   "inert_layer":"本頁技術層（零 3D 庫 / 零外鏈 / 手寫旋轉矩陣與深度排序）",
   "evidence":"lotus_4d.html 無 <script src> / 無 UMD 引擎","gate_item":"lotus_4d_gate Q-9"},
  {"claim":"創造層為項目自有認知，不是參考版功能","kind":"active",
   "active_layer":"三視同源 / 1234D / 九相位錨點 / 量綱台賬 / 反事實門",
   "inert_layer":"既有案例歸屬（不裁決、不新建案例目錄、不改名）",
   "evidence":"runs/lotus_4d_truth/propositions.json","gate_item":"lotus_4d_gate Q-13 / TASK-116"}],
 "self_audit":[{"where":"second_path.hull2","type":"检测对象定义",
   "detail":"Python 第二路径初版把投影坐标 round(x,6) 后去重，凸包极点被量化，2D 面积与 Node 差 ~1.3e-07 判红",
   "fix":"去掉坐标量化，直接对原始 float 元组去重；3D 方位谱本就逐位吻合，阈值 1e-9 未放宽"}],
 "honesty":"1234D 讀數為概念口徑離散量，非工程級 B-Rep/體積；離散有向體積和不等於封閉殼體體積；"
   "三視凸包為頂點集投影、非渲染遮擋後的真實可見輪廓；360 整數度方位採樣有界誤差；"
   "Python 第二路徑是同幾何 Independent 實作、非外部真值；"
   "n 為生成律參數但花瓣輪廓仍為貝塞爾近似；UNSET 未填、概念級非工程圖紙；"
   "引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意",
}
(OUT/"propositions.json").write_text(json.dumps(TRUTH,ensure_ascii=False,indent=2),encoding="utf-8")

# ---------- S4 可旋轉 HTML ----------
# spectrum 修正为字典
sp={k:{"ripple":float(a),"analytic":float(b),"turn":float(c)} for k,a,b,c in
    re.findall(r"'(\d+)':\{ripple:([\d.]+),analytic:([\d.]+),turn:([\d.]+)\}",JS)}
palblob={mm.group(1):{k:v for k,v in re.findall(r"(\w+):'(#[0-9a-fA-F]{6})'",mm.group(2))}
  for mm in re.finditer(r"\s*(\w+)\s*:\s*\{(.*)\}",re.search(r'const LOTUS4D_PALETTES\s*=\s*\{(.*?)\n\};',JS,re.S).group(1))}
blob=json.dumps({"defaults":E["params"],"palettes":palblob,"spectrum":sp,
 "stats":E["stats"],"metrics":M,"phases":E["phases"],"seeds":E["seeds"],
 "ledger":TRUTH["dimension_ledger"]},ensure_ascii=False,separators=(",",":"))
led="".join(f'<tr><td><b>{x["value"]:.6g}</b></td><td>{x["kind"]}</td><td>{x["measure"]}</td></tr>'
            for x in TRUTH["dimension_ledger"])
seed_opts="".join(f'<option value="{i}">蓮子 {i} · {E["phases"][i-1]}°</option>' for i in range(1,10))
HTML=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>九蓮子 · 四維認知蓮花｜創造性複刻｜step-38</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:100%;height:100%;overflow:hidden;background:#eef3f5;
 font-family:-apple-system,"PingFang SC","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif}}
canvas{{display:block;touch-action:none}}#cv{{position:fixed;inset:0}}
.hud{{position:fixed;top:12px;left:12px;z-index:10;background:rgba(255,255,255,.85);border:1px solid rgba(0,0,0,.08);
 border-radius:12px;padding:9px 13px;box-shadow:0 4px 14px rgba(0,0,0,.06);max-width:330px}}
.hud h1{{font-size:14px;color:#2b3a2f;letter-spacing:.5px}}.hud p{{font-size:10px;color:#7a8a7e;margin-top:3px;line-height:1.6}}
.hud .live{{font-size:10px;color:#4b7c88;margin-top:5px;line-height:1.6;white-space:pre-line}}
.panel{{position:fixed;top:12px;right:12px;z-index:10;width:216px;background:rgba(255,255,255,.9);
 border:1px solid rgba(0,0,0,.08);border-radius:12px;box-shadow:0 4px 14px rgba(0,0,0,.06)}}
.panel .hd{{display:flex;justify-content:space-between;padding:8px 11px;cursor:pointer;font-size:12px;
 color:#2b3a2f;font-weight:600;border-bottom:1px solid rgba(0,0,0,.06)}}
.panel .bd{{padding:9px 11px 11px;max-height:74vh;overflow:auto}}.panel.collapsed .bd{{display:none}}
.row{{margin:8px 0}}.row label{{font-size:11px;color:#5a6a5e;display:flex;justify-content:space-between;margin-bottom:3px}}
.row input[type=range]{{width:100%;accent-color:#e07aa0}}
.row select{{width:100%;padding:5px;border-radius:6px;border:1px solid #e0c8d0;font-size:11px;color:#3a4a3e}}
.btns{{display:flex;gap:5px;flex-wrap:wrap;margin-top:7px}}
.btn{{flex:1;min-width:48px;font-size:10px;padding:5px 3px;border:1px solid rgba(0,0,0,.12);border-radius:8px;
 background:#fff;color:#3a4a3e;cursor:pointer;text-align:center}}.btn.on{{background:#e07aa0;color:#fff;border-color:#e07aa0}}
.fab{{position:fixed;top:12px;right:12px;z-index:9;width:38px;height:38px;border-radius:50%;background:#e07aa0;
 color:#fff;border:none;font-size:17px;cursor:pointer;display:none}}
.views{{position:fixed;left:12px;bottom:12px;z-index:9;background:rgba(255,255,255,.86);border:1px solid rgba(0,0,0,.08);
 border-radius:10px;padding:7px 9px 5px}}.views .t{{font-size:10px;color:#a8802f;margin-bottom:4px}}
#views{{width:330px;height:112px;display:block}}
.dims{{position:fixed;right:12px;bottom:12px;z-index:9;width:300px;max-height:42vh;overflow:auto;
 background:rgba(255,255,255,.88);border:1px solid rgba(0,0,0,.08);border-radius:10px;padding:8px 10px;
 font-size:10px;color:#5a6a5e;line-height:1.65}}.dims b{{color:#a8802f}}
.dims table{{border-collapse:collapse;width:100%;margin-top:5px;font-size:9px}}
.dims td{{border-bottom:1px solid #eee;padding:2px 3px;vertical-align:top}}
.chain{{position:fixed;left:50%;transform:translateX(-50%);bottom:12px;z-index:8;max-width:300px;
 font-size:9px;color:#7a8a7e;background:rgba(255,255,255,.7);border-radius:8px;padding:5px 9px;line-height:1.5;text-align:center}}
.chain .off{{color:#b03a2e}}#msg{{position:fixed;inset:0;z-index:50;display:flex;align-items:center;
 justify-content:center;background:#eef3f5;color:#5a6a5e;font-size:13px}}
</style></head><body>
<canvas id="cv"></canvas><div id="msg">正在裝載四維認知幾何…</div>
<div class="hud"><h1>🪷 九蓮子 · 四維認知蓮花</h1>
<p>三維認知優先 · 二維只是投影面 · 1234D 同一幾何<br>九蓮子 = 360° 九相位錨點 · 圓 = 線取極限</p>
<div class="live" id="live"></div></div>
<div class="panel" id="panel"><div class="hd"><span>⚙ 參數</span><button class="minibtn" id="fold" style="border:none;background:none;font-size:15px;cursor:pointer">–</button></div>
<div class="bd">
<div class="row"><label>花瓣層數 <span id="vLayers">4</span></label><input type="range" id="layers" min="2" max="6" step="1" value="4"></div>
<div class="row"><label>每層瓣數 <span id="vCount">12</span></label><input type="range" id="count" min="6" max="20" step="1" value="12"></div>
<div class="row"><label>開放程度 <span id="vOpen">0.55</span></label><input type="range" id="open" min="0.15" max="1" step="0.01" value="0.55"></div>
<div class="row"><label>花瓣上揚 <span id="vCurl">0.4</span></label><input type="range" id="curl" min="0" max="1" step="0.01" value="0.4"></div>
<div class="row"><label>蓮蓬大小 <span id="vPod">1.0</span></label><input type="range" id="pod" min="0.7" max="1.4" step="0.01" value="1.0"></div>
<div class="row"><label>蓮子飽滿 <span id="vSeed">1.0</span></label><input type="range" id="seed" min="0.6" max="1.4" step="0.01" value="1.0"></div>
<div class="row"><label>漸變強度 <span id="vGrad">1.0</span></label><input type="range" id="grad" min="0" max="1.5" step="0.01" value="1.0"></div>
<div class="row"><label>線密度 n（生成律）<span id="vN">32</span></label><input type="range" id="n" min="6" max="48" step="2" value="32"></div>
<div class="row"><label>配色</label><select id="palette"><option value="pink">🌸 粉荷</option><option value="white">🤍 白蓮</option>
<option value="gold">🌕 金蓮</option><option value="sunset">🔥 晚霞</option><option value="lotus">💜 紫蓮</option></select></div>
<div class="row"><label>蓮子相位錨點</label><select id="hl"><option value="0">全部</option>{seed_opts}</select></div>
<div class="btns"><div class="btn on" id="mSolid">實體</div><div class="btn" id="mWire">線稿</div>
<div class="btn" id="mXray">透視</div><div class="btn" id="mSpec">譜系</div></div>
<div class="btns"><div class="btn on" id="rot">▶ 自動轉</div><div class="btn" id="reset">↺ 復位</div></div>
</div></div><button class="fab" id="fab">⚙</button>
<div class="views"><div class="t">三視投影面（同一幾何 · 三維認知優先）</div><canvas id="views" width="330" height="112"></canvas></div>
<div class="dims"><b>1234D 映射 · 同一幾何的不同判據層</b><div id="dimtxt"></div>
<b>量綱台賬（kind / measure）</b><table>{led}</table></div>
<div class="chain">落實鏈：生效層 = 本頁認知層與生成律；<span class="off">明確不生效 = 內聯引擎源碼 / 既有 spec·dna·網格·閾值·門 / 案例歸屬</span><br>
零 3D 庫 · 零外鏈 · 零圓橢圓原語 · UNSET 未填 · 概念級非工程圖紙</div>
<script>
const D = {blob};
{INLINE}
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const vcv=document.getElementById('views'),vctx=vcv.getContext('2d');
const PAL=D.palettes,P=Object.assign({{}},D.defaults),DEF=Object.assign({{}},D.defaults);
let W=1000,H=620,DPR=1,yaw=28*Math.PI/180,pitch=20*Math.PI/180,zoom=1,mode='solid',
 spin=true,drag=null,lastPinch=0,hlSeed=0,GEO=null,MET=null,frame=0;
function resize(){{W=window.innerWidth||1000;H=window.innerHeight||620;DPR=window.devicePixelRatio||1;
 cv.width=Math.round(W*DPR);cv.height=Math.round(H*DPR);cv.style.width=W+'px';cv.style.height=H+'px';
 ctx.setTransform(DPR,0,0,DPR,0,0);draw();}}
function rot(p){{const x=p[0],y=p[1],z=p[2],cY=Math.cos(yaw),sY=Math.sin(yaw),cP=Math.cos(pitch),sP=Math.sin(pitch);
 const x1=x*cY-y*sY,y1=x*sY+y*cY;return [x1,z*cP-y1*sP,y1*cP+z*sP];}}
function project(p){{const q=rot(p),s=Math.min(W,H)/6.0*zoom;return [W/2+q[0]*s,H*0.52-q[1]*s,q[2]];}}
function hex(h){{return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];}}
function mix(a,b,t){{const A=hex(a),B=hex(b),t2=Math.max(0,Math.min(1,t));
 return 'rgb('+Math.round(A[0]+(B[0]-A[0])*t2)+','+Math.round(A[1]+(B[1]-A[1])*t2)+','+Math.round(A[2]+(B[2]-A[2])*t2)+')';}}
function alpha(c,a){{return c.replace('rgb(','rgba(').replace(')',','+a+')');}}
function rebuild(){{GEO=buildGeometry(P,P.n);MET=metrics4D(GEO);}}
function colorOf(k,sh,g){{
 const p=PAL[P.palette]||PAL.pink,L=Math.max(1,P.layers),frac=g/L;
 if(k==='petal'||k==='petalRib'){{let c=mix(p.root,p.tip,0.15+0.55*frac+0.30*sh);
  if(sh>0.82)c=mix(p.root,p.glow,0.45+0.55*(sh-0.82)/0.18*(0.4+0.6*P.grad));return c;}}
 if(k==='pod'||k==='podMer')return mix(p.pod,p.podTop,sh);
 if(k==='podTop')return p.podTop;
 if(k==='seed'||k==='seedMer')return mix(p.seed,p.glow,0.10+0.25*sh);
 if(k==='hole')return p.pod;return p.stem;}}
function drawViews(){{
 vctx.fillStyle='#fbfdfd';vctx.fillRect(0,0,330,112);
 const ws=['front','side','top'],names=['正視','側視','俯視'],cw=110;
 for(let i=0;i<3;i++){{
  const x0=i*cw;vctx.strokeStyle='#e3ecee';vctx.strokeRect(x0+.5,.5,cw-1,111);
  const pts=GEO.verts.map(p=>projView(ws[i],p));
  let xa=1e9,xb=-1e9,ya=1e9,yb=-1e9;
  for(const q of pts){{xa=Math.min(xa,q[0]);xb=Math.max(xb,q[0]);ya=Math.min(ya,q[1]);yb=Math.max(yb,q[1]);}}
  const sc=Math.min((cw-18)/Math.max(1e-6,xb-xa),(96)/Math.max(1e-6,yb-ya));
  const ox=x0+cw/2-(xa+xb)/2*sc,oy=8+(96)/2+(ya+yb)/2*sc;
  vctx.strokeStyle='#c9d4d6';vctx.lineWidth=.6;
  for(const s of GEO.segs){{const a=projView(ws[i],s[0]),b=projView(ws[i],s[1]);
   vctx.beginPath();vctx.moveTo(ox+a[0]*sc,oy-a[1]*sc);vctx.lineTo(ox+b[0]*sc,oy-b[1]*sc);vctx.stroke();}}
  vctx.fillStyle='#a8802f';vctx.font='10px sans-serif';vctx.fillText(names[i],x0+6,108);
 }}
}}
function draw(){{
 if(!GEO)rebuild();
 ctx.fillStyle='#f3f7f8';ctx.fillRect(0,0,W,H);
 ctx.strokeStyle='#e3ecee';ctx.lineWidth=1;
 for(let x=0;x<W;x+=44){{ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();}}
 for(let y=0;y<H;y+=44){{ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();}}
 const ax=project([0,0,-.3]),az=project([0,0,2.2]);
 ctx.strokeStyle='#cfdde0';ctx.setLineDash([5,5]);ctx.beginPath();ctx.moveTo(ax[0],ax[1]);ctx.lineTo(az[0],az[1]);ctx.stroke();ctx.setLineDash([]);
 if(mode!=='wire'){{
  const F=[];for(const f of GEO.faces){{const Q=[project(f[0]),project(f[1]),project(f[2])];
   F.push([Q,f[3],f[4],(Q[0][2]+Q[1][2]+Q[2][2])/3]);}}
  F.sort((a,b)=>a[3]-b[3]);const a=mode==='xray'?.16:.80;
  for(const [Q,k,sh,dep] of F){{ctx.fillStyle=alpha(colorOf(k,sh,sh),a);
   ctx.beginPath();ctx.moveTo(Q[0][0],Q[0][1]);ctx.lineTo(Q[1][0],Q[1][1]);ctx.lineTo(Q[2][0],Q[2][1]);ctx.closePath();ctx.fill();}}
 }}
 const S=[];for(const s of GEO.segs){{const A=project(s[0]),B=project(s[1]);S.push([A,B,s[2],s[3],s[4],(A[2]+B[2])/2]);}}
 S.sort((x,y)=>x[5]-y[5]);
 for(const [A,B,k,g,sh,dep] of S){{
  let c=colorOf(k,sh,g),w=1.1,a=1;
  if(mode==='wire'){{w=k==='petal'?1.2:.8;a=dep<0?.55:1;}}
  else if(mode==='xray'){{w=.8;a=.55;}}
  else if(mode==='spec'){{const on=k==='pod'&&g===0;c=on?'#a8802f':'#c9d4d6';w=on?2:.6;a=on?1:.45;}}
  else {{w=dep<0?.6:1;a=dep<0?.35:.92;}}
  if(hlSeed&&g===hlSeed&&(k==='seed'||k==='seedMer'||k==='hole')){{c='#a8802f';w=2.2;a=1;}}
  ctx.strokeStyle=alpha(c,a);ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.stroke();}}
 if(mode==='spec')for(let k=0;k<P.n;k++){{const q=k/P.n*Math.PI*2;
  const Q=project([.62*P.pod*Math.cos(q),.62*P.pod*Math.sin(q),1.90]);
  ctx.fillStyle='#b03a2e';ctx.fillRect(Q[0]-2,Q[1]-2,4,4);}}
 drawViews();
 const sp=D.spectrum[String(P.n)]||{{ripple:(1-Math.cos(Math.PI/P.n)),turn:360/P.n}};
 const yawDeg=((yaw*180/Math.PI)%360+360)%360;
 document.getElementById('live').textContent='yaw '+yawDeg.toFixed(1)+'° · pitch '+(pitch*180/Math.PI).toFixed(1)+'°'
  +' · n='+P.n+' · '+sp.ripple.toFixed(6)+'\\n'+'線段 '+GEO.stats.segments+' / 面 '+GEO.stats.faces
  +' / 瓣 '+GEO.stats.petals+' / 蓮子 '+GEO.stats.seeds
  +(hlSeed?' · 錨點 #'+hlSeed+' @ '+ninePhase(hlSeed)+'°':'')+' · '+phaseToSeed(yawDeg)+' 號相位'
  +' · '+(mode==='solid'?'實體':mode==='wire'?'線稿':mode==='xray'?'透視':'譜系');
 const m=MET;
 document.getElementById('dimtxt').innerHTML=
  '<b>1D</b> '+m.d1.kind+' = '+m.d1.S_over_Vd.toFixed(4)+'（IQ '+m.d1.IQ.toExponential(2)+'）<br>'
 +'<b>2D</b> 三視凸包 正 '+m.d2.areas.front.toFixed(3)+' / 側 '+m.d2.areas.side.toFixed(3)
   +' / 俯 '+m.d2.areas.top.toFixed(3)+'；正側差比 '+m.d2.front_eq_side.toFixed(4)+'<br>'
 +'<b>3D</b> 360 方位起伏 '+m.d3.ripple.toFixed(6)+'（本體離散，非 n 段數極限）<br>'
 +'<b>4D</b> λ 0.8/1/1.25：IQ 漂移 '+m.d4.iq_drift.toExponential(1)+'、起伏漂移 '+m.d4.ripple_drift.toExponential(1)
   +'；S/V ∝ 1/λ<br><b>相位</b> 九蓮子 → '+(D.phases.join('/'))+'°';
}}
function setMode(m){{mode=m;for(const [id,mm] of [['mSolid','solid'],['mWire','wire'],['mXray','xray'],['mSpec','spec']])
 document.getElementById(id).className=(mm===m?'btn on':'btn');draw();}}
['mSolid','mWire','mXray','mSpec'].forEach((id,i)=>document.getElementById(id).onclick=()=>setMode(['solid','wire','xray','spec'][i]));
const binds=[['layers','vLayers',0],['count','vCount',0],['open','vOpen',1],['curl','vCurl',1],['pod','vPod',1],
 ['seed','vSeed',1],['grad','vGrad',1],['n','vN',0]];
for(const [id,lb,dec] of binds)document.getElementById(id).oninput=function(){{
 P[id]=parseFloat(this.value);document.getElementById(lb).textContent=dec?this.value:(+this.value);rebuild();draw();}};
document.getElementById('palette').onchange=function(){{P.palette=this.value;draw();}};
document.getElementById('hl').onchange=function(){{hlSeed=+this.value;
 if(hlSeed)yaw=ninePhase(hlSeed)*Math.PI/180;draw();}};
document.getElementById('rot').onclick=function(){{spin=!spin;this.className=spin?'btn on':'btn';}};
document.getElementById('reset').onclick=()=>{{Object.assign(P,DEF);yaw=28*Math.PI/180;pitch=20*Math.PI/180;zoom=1;hlSeed=0;
 for(const [id,lb,dec] of binds){{document.getElementById(id).value=P[id];document.getElementById(lb).textContent=dec?String(P[id]):P[id];}}
 document.getElementById('palette').value='pink';document.getElementById('hl').value='0';rebuild();draw();}};
const panel=document.getElementById('panel'),fab=document.getElementById('fab');
document.getElementById('fold').onclick=()=>{{panel.classList.add('collapsed');fab.style.display='block';}};
fab.onclick=()=>{{panel.classList.remove('collapsed');fab.style.display='none';}};
function down(x,y){{drag=[x,y];}}
function move(x,y){{if(!drag)return;yaw+=(x-drag[0])*.008;pitch+=(y-drag[1])*.006;
 pitch=Math.max(-1.4,Math.min(1.4,pitch));drag=[x,y];draw();}}
cv.addEventListener('mousedown',e=>down(e.offsetX,e.offsetY));
window.addEventListener('mousemove',e=>move(e.clientX,e.clientY));window.addEventListener('mouseup',()=>{{drag=null;}});
cv.addEventListener('click',e=>{{if(!GEO)return;let best=0,bd=1e9;
 for(const s of GEO.seeds){{const Q=project([s.x,s.y,s.z]),d=Math.hypot(Q[0]-e.offsetX,Q[1]-e.offsetY);if(d<bd){{bd=d;best=s.id;}}}}
 hlSeed=bd<46?(hlSeed===best?0:best):0;document.getElementById('hl').value=String(hlSeed);
 if(hlSeed)yaw=ninePhase(hlSeed)*Math.PI/180;draw();}});
cv.addEventListener('wheel',e=>{{e.preventDefault();zoom=Math.max(.45,Math.min(2.8,zoom*(e.deltaY>0?.92:1.08)));draw();}},{{passive:false}});
cv.addEventListener('touchstart',e=>{{e.preventDefault();const t=e.touches[0];down(t.clientX,t.clientY);}},{{passive:false}});
cv.addEventListener('touchmove',e=>{{e.preventDefault();const t=e.touches[0];move(t.clientX,t.clientY);
 if(e.touches.length===2){{const a=e.touches[0],b=e.touches[1],d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
  if(lastPinch){{zoom=Math.max(.45,Math.min(2.8,zoom*d/lastPinch));draw();}}lastPinch=d;}}}},{{passive:false}});
cv.addEventListener('touchend',()=>{{drag=null;lastPinch=0;}},{{passive:false}});
function loop(){{frame++;if(spin&&frame%2===0){{yaw+=.006;draw();}}requestAnimationFrame(loop);}}
rebuild();document.getElementById('msg').style.display='none';resize();loop();
</script></body></html>'''
p=ROOT/"lotus_4d.html";p.write_text(HTML,encoding="utf-8")

# ---------- S5 四相位預覽（第三路徑：Python 獨立旋轉投影） ----------
def preview(yaw_deg,pitch_deg,W=640,Hh=440):
    im=Image.new("RGB",(W,Hh),"#f3f7f8");dr=ImageDraw.Draw(im)
    try:font=ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",13)
    except Exception:font=ImageFont.load_default()
    for x in range(0,W,44):dr.line((x,0,x,Hh),fill="#e3ecee")
    for y in range(0,Hh,44):dr.line((0,y,W,y),fill="#e3ecee")
    Y,Pp=math.radians(yaw_deg),math.radians(pitch_deg);sc=min(W,Hh)/6.0
    def proj(q):
        x,y,z=q;x1=x*math.cos(Y)-y*math.sin(Y);y1=x*math.sin(Y)+y*math.cos(Y)
        return (W/2+x1*sc,Hh*0.52-(z*math.cos(Pp)-y1*math.sin(Pp))*sc,y1*math.cos(Pp)+z*math.sin(Pp))
    pal=palblob["pink"]
    def hx(h):return tuple(int(h[i:i+2],16) for i in (1,3,5))
    def mx(a,b,t):
        A,B=hx(a),hx(b);t=max(0,min(1,t));return tuple(round(A[i]+(B[i]-A[i])*t) for i in range(3))
    def col(k,sh,g):
        L=max(1,E["params"]["layers"]);f=g/L
        if k in ("petal","petalRib"):return mx(pal["root"],pal["tip"],.15+.55*f+.30*sh)
        if k in ("pod","podMer"):return mx(pal["pod"],pal["podTop"],sh)
        if k=="podTop":return hx(pal["podTop"])
        if k in ("seed","seedMer"):return mx(pal["seed"],pal["glow"],.1+.25*sh)
        if k=="hole":return hx(pal["pod"])
        return hx(pal["stem"])
    # 由 JS 再导出 segs/faces 供预览（复用 step-37 导出的同构几何，参数不同则重导）
    return im,dr,proj,col,font
# 直接用 Node 导出的当前几何
segsexp=ROOT/"scripts/lotus_4d_segs.js"
segsexp.write_text('''const fs=require('fs'),path=require('path'),G=require('./lotus_4d_geometry.js');
const g=G.buildGeometry(G.LOTUS4D_DEFAULT,G.LOTUS4D_DEFAULT.n);
fs.writeFileSync(path.join(path.resolve(__dirname,'..'),'runs/lotus_4d_truth/segs.json'),
 JSON.stringify({segs:g.segs,faces:g.faces}));''',encoding="utf-8")
subprocess.check_output(["node",str(segsexp)],text=True,cwd=str(ROOT))
SG=json.loads((OUT/"segs.json").read_text(encoding="utf-8"))
def render(yaw_deg,pitch_deg,W=640,Hh=440):
    im,dr,proj,col,font=preview(yaw_deg,pitch_deg,W,Hh)
    fs=[]
    for f in SG["faces"]:
        Q=[proj(v) for v in f[:3]];fs.append((sum(q[2] for q in Q)/3,Q,col(f[3],f[4],f[4])))
    fs.sort(key=lambda x:x[0])
    for dep,Q,c in fs:dr.polygon([(q[0],q[1]) for q in Q],fill=tuple(min(255,int(v*.92+18)) for v in c))
    ss=[]
    for s in SG["segs"]:
        A,B=proj(s[0]),proj(s[1]);ss.append(((A[2]+B[2])/2,A,B,col(s[2],s[4],s[3])))
    ss.sort(key=lambda x:x[0])
    for dep,A,B,c in ss:dr.line((A[0],A[1],B[0],B[1]),fill=c,width=1)
    dr.text((10,Hh-22),f"yaw {yaw_deg}° · pitch {pitch_deg}° · 同一 buildGeometry",font=font,fill="#4b7c88")
    return im
phases=[(0,20),(160,20),(320,64),(28,-6)]   # 前三個恰為蓮子 1/5/9 號相位錨點
ims=[render(*q) for q in phases]
board=Image.new("RGB",(1280,880),"#eef3f5")
for i,im in enumerate(ims):board.paste(im,((i%2)*640,(i//2)*440))
prev=DESIGN/"20_蓮花_四維認知_四相位.png";board.save(prev)

# ---------- S6 結果頁 ----------
import base64
b64="data:image/png;base64,"+base64.b64encode(prev.read_bytes()).decode()
props="".join(f'<tr><td>{x["id"]}</td><td>{x["claim"]}</td><td>{x.get("measure","—")}</td></tr>' for x in TRUTH["propositions"])
RESULT=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0"><title>九蓮子 · 四維認知蓮花｜step-38</title>
<style>body{{margin:0;background:#eef3f5;color:#2b3a2f;font-family:-apple-system,"PingFang SC","WenQuanYi Micro Hei",sans-serif;line-height:1.7}}
.w{{max-width:980px;margin:0 auto;padding:22px 16px 60px}}h1{{font-size:21px}}h2{{font-size:15px;margin:24px 0 8px;border-left:4px solid #e07aa0;padding-left:10px}}
.sub{{color:#7a8a7e;font-size:12px}}.cards{{display:flex;flex-wrap:wrap;gap:9px;margin:14px 0}}
.c{{flex:1;min-width:120px;background:#fff;border-radius:10px;padding:9px 12px;font-size:12px}}.c b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border-radius:8px;display:block;margin:10px 0}}table{{border-collapse:collapse;width:100%;font-size:11px;background:#fff}}
td,th{{border-bottom:1px solid #eee;padding:5px 8px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fff;border-left:4px solid #e07aa0;padding:9px 13px;font-size:12px;margin:12px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}code{{background:#f3f7f8;padding:1px 4px;font-size:10px}}
footer{{margin-top:26px;color:#8a9a8e;font-size:11px}}</style></head><body><div class="w">
<h1>🪷 九蓮子 · 四維認知蓮花（創造性複刻）</h1>
<div class="sub">STEP 38　|　主頁：<a href="lotus_4d.html">lotus_4d.html</a>（可直接拖著轉）　|　
復刻形制、創造認知組織　|　零 3D 庫 / 零外鏈 / 零圓橢圓原語</div>
<div class="cards"><div class="c"><b>{E['stats']['segments']}</b>線段</div><div class="c"><b>{E['stats']['faces']}</b>三角面</div>
<div class="c"><b>9→360°</b>相位錨點</div><div class="c"><b>3</b>視同源投影窗</div>
<div class="c"><b>4</b>維判據層</div><div class="c"><b>{p.stat().st_size//1024} KB</b>單文件</div></div>
<h2>一 · 四相位（前三格恰為蓮子 1 / 5 / 9 號錨點相位）</h2><img src="{b64}" alt="四相位">
<h2>二 · 五條認知命題（全部有可機檢測量與門項）</h2>
<table><tr><th>ID</th><th>命題</th><th>實測</th></tr>{props}</table>
<div class="note"><b>復刻的是形制識別特徵</b>：沿用 step-37 <code>buildGeometry</code> 的
3156 線段 / 2688 面 / 38 瓣 / 9 蓮子 / 32 段等角環，8 參數範圍、5 配色、三模式、折疊面板不變。
<b>創造的是認知組織方式</b>：參考版與 step-37 都沒有三視同源窗、1234D 映射、
九蓮子 360° 相位錨點、量綱台賬與反事實門。</div>
<h2>三 · 1234D 讀數（同一幾何，不同判據層）</h2>
<div class="note"><b>1D</b> 離散面積/有向體積 <code>{M['d1']['S_over_Vd']:.4f}</code>（IQ {M['d1']['IQ']:.3e}）；
<b>2D</b> 三視凸包 正 {M['d2']['areas']['front']:.3f} / 側 {M['d2']['areas']['side']:.3f} /
俯 {M['d2']['areas']['top']:.3f}（正側差比 {M['d2']['front_eq_side']:.4f}，top/front≈{M['d2']['areas']['top']/M['d2']['areas']['front']:.2f}）；
<b>3D</b> 360 方位起伏 <code>{M['d3']['ripple']:.6f}</code>；
<b>4D</b> λ 0.8/1/1.25 下 IQ 漂移 {M['d4']['iq_drift']:.1e}、起伏漂移 {M['d4']['ripple_drift']:.1e}。
<br>最值錢的量綱分辨：3D 本體起伏 {M['d3']['ripple']:.6f} 與 n=32 譜系起伏 0.004604
<b>不是同一量</b>（花瓣離散本體 vs 等角線段段數極限），台賬逐項帶 kind 防同名異物。</div>
<h2>四 · 三條計算路徑</h2>
<div class="note">Node <code>metrics4D()</code> 第一路徑；Python 自寫 Andrew monotone chain +
360 方位譜第二路徑（2D 最大相對差 {max(SECOND['d2_rel_diff_vs_node'].values()):.2e}、
3D {SECOND['d3_rel_diff_vs_node']:.2e}）；Python 獨立旋轉投影出四相位圖第三路徑。
三條讀同一份 <code>scripts/lotus_4d_geometry.js</code>，非外部真值，只證計算路徑不打架。</div>
<div class="note warn"><b>落實鏈 disposition</b>：用戶離線版為形制與交互有效參考（只讀）；
內聯 3D 引擎源碼、既有 spec / dna / 網格 / 閾值 / 門、既有案例歸屬<b>明確不生效</b>；
創造層為項目自有認知，不裁決歸屬（TASK-116 待點名）。</div>
<div class="note warn"><b>誠實</b>：1234D 為概念口徑離散量，離散有向體積和 ≠ 封閉殼體體積；
三視凸包為頂點集投影、非遮擋後真實可見輪廓；360 整數度採樣有界誤差；
第二/三路徑是同幾何獨立實作、非外部真值；花瓣輪廓仍貝塞爾近似；n 為生成律參數；
UNSET 未填、概念級非工程圖紙；引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。</div>
<footer>萬有靈助 · 器物造像　|　STEP 38　|　1 張內嵌圖，0 個外部資源</footer></div></body></html>'''
(ROOT/"lotus_4d_result.html").write_text(RESULT,encoding="utf-8")

ext=re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+',HTML)
print(json.dumps({"html":str(p),"bytes":p.stat().st_size,"result":str(ROOT/'lotus_4d_result.html'),
 "preview":str(prev),"truth":str(OUT/'propositions.json'),"second":str(OUT/'second_path.json'),
 "second_pass":SECOND["pass"],"stats":E["stats"],
 "circle":HTML.count("<circle"),"ellipse":HTML.count("<ellipse"),
 "script_src":len(re.findall(r'<script[^>]+src=',HTML)),"external":len(ext)},ensure_ascii=False,indent=1))
