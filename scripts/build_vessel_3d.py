# -*- coding: utf-8 -*-
"""step-36 · 新真源组（鼓腹陶罐）三维立体旋转 HTML

用户「做成三维立体旋转发我」。把上一轮只读测量的 4 张真源真正做成可交互产物。

纪律（落实链 step-35）：
  · 有效真源 = 墨线三视（正投影，可出复刻数值）；
  · 两张实物图含侧光/俯角/接地阴影，只作形制旁证、不出复刻数值、不取平均；
  · 明确不生效层 = 既有 spec / dna / 网格 / 阈值 / 门、既有案例归屬（不裁決、不新建案例目錄）；
  · 新页零圆/椭圆原语、零外链、零 3D 库；旋转矩阵 / 正交投影 / 深度排序全手写；
  · 与项目同一口径：Canvas 2D、拖拽 yaw/pitch、滚轮/双指缩放、自动旋转、重置、
    线密度 n 滑块（显示层等角重采样示意）、線框/譜系/實體三模式。

复跑：python3 scripts/build_vessel_3d.py
"""
import json, math, re
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/vessel_truth"; OUT.mkdir(parents=True, exist_ok=True)
DESIGN = ROOT / "design"; DESIGN.mkdir(exist_ok=True)
A = "/data/inputs/CMP_20261218083522852_dc1210d7.png"   # 墨線三視（有效正投影）
B = "/data/inputs/CMP_20261218083523297_5d68ec65.png"   # 拓撲線框三視
C = "/data/inputs/CMP_20261218083522076_7f3e8243.png"   # 側光實物（旁證）
E = "/data/inputs/CMP_20261218083525756_dd26f601.png"   # 俯視實物（旁證）
LD = json.loads((ROOT/"runs/line_density_design/experiments.json").read_text(encoding="utf-8"))
SPECTRUM = LD["spectrum"]

# ---------- S1 真源重测（可复跑，落盘为证据） ----------
a = np.array(Image.open(A).convert("L")).astype(int)
bw = np.where(a < 210, 255, 0).astype("uint8")
bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, np.ones((2,2),np.uint8))
cs,_ = cv2.findContours(bw, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
front = max((q for q in cs if 190<cv2.boundingRect(q)[0]<220 and 340<cv2.boundingRect(q)[1]<370),
            key=cv2.contourArea)
side  = max((q for q in cs if 810<cv2.boundingRect(q)[0]<840 and 340<cv2.boundingRect(q)[1]<370),
            key=cv2.contourArea)
def bbox(c): return [int(v) for v in cv2.boundingRect(c)]
def half_profile(step=25):
    """逐行左右极值口径（非 contour 点集）：底线 y813 因接头断开只有 78px，
    不能当足宽；故采样到 y805（足宽稳定 245px），末端延至 y814 保持足半徑。
    检测对象定义修正，与上一轮只读测量口径一致。"""
    d=a<200; rows=[]
    for y in range(330,840):
        xs=np.where(d[y,190:730])[0]+190
        if len(xs)>1:rows.append((y,int(xs.min()),int(xs.max())))
    out=[]
    for Y in range(rows[0][0]+1,806,step):   # 跳過 y354 口沿上緣不完整首行（248px 局部線段），自 y355 起
        q=min(rows,key=lambda t:abs(t[0]-Y))
        out.append([q[0],round((q[2]-q[1])/2,2),round((q[1]+q[2])/2,2)])
    out.append([814,out[-1][1],out[-1][2]])
    x0=min(q[1] for q in rows);x1=max(q[2] for q in rows)+1
    y0=rows[0][0];y1=814
    return out,[x0,y0,x1-x0,y1-y0]
PFRONT,fb = half_profile()
sb = bbox(side)
# 俯视三同心圆：中心列交点段
d39 = a < 210
seg=[];on=False
for y in range(880,1340):
    if d39[y,452]:
        if not on:st=y;on=True
    else:
        if on:seg.append((st,y-1));on=False
if on:seg.append((st,1339))
rings_px = [round(((seg[-1][1]-seg[0][0])/2),1),
            round(((seg[-2][1]-seg[1][0])/2),1),
            round(((seg[-3][1]-seg[2][0])/2),1)]  # 215,147,123.5
# 线框三视经纬数
b = np.array(Image.open(B).convert("L")).astype(float)
g = cv2.GaussianBlur(b,(3,3),0.7)
gy=np.abs(cv2.Sobel(g,cv2.CV_64F,0,1,ksize=3)); gx=np.abs(cv2.Sobel(g,cv2.CV_64F,1,0,ksize=3))
def peaks(v,th,minsep=8):
    r=[i for i,x in enumerate(v) if x>th];out=[]
    for i in r:
        if not out or i-out[-1][-1]>minsep:out.append([i])
        else:out[-1].append(i)
    return len(out)
lat=peaks(gy[340:830,190:730].sum(1),np.percentile(gy[340:830,190:730].sum(1),88))
lon=peaks(gx[340:830,190:730].sum(0),np.percentile(gx[340:830,190:730].sum(0),88))

H_over_D = fb[3]/fb[2]
mouth = 2*PFRONT[0][1]; belly = 2*max(q[1] for q in PFRONT); foot = 2*PFRONT[-1][1]
eq_y = max(PFRONT,key=lambda q:q[1])[0]
eq_frac_top = (eq_y-fb[1])/fb[3]
TRUTH = {
 "version":"step-36","name":"新真源組（鼓腹陶罐）真源測量",
 "arbitration":{"rule":"R49：墨線三視為有效正投影真源可出複刻數值；兩張實物圖含側光/俯角/接地陰影，"
   "只作形制旁證不出數值；線框三視供經緯分布律；不取平均、不靜默混用",
   "effective":Path(A).name,"form_evidence":[Path(C).name,Path(E).name],"topology":Path(B).name},
 "front_view":{"bbox":fb,"H_over_D":round(H_over_D,4),"mouth_over_belly":round(mouth/belly,4),
   "foot_over_belly":round(foot/belly,4),"neck_over_belly":round(2*min(q[1] for q in PFRONT[:3])/belly,4),
   "equator_y":eq_y,"equator_frac_from_top":round(eq_frac_top,4),
   "equator_frac_from_bottom":round(1-eq_frac_top,4),
   "profile":"外翻口沿→頸內收→肩外擴→最大腹→下腹斜收→矮圈足；外凸鼓腹曲線，非雙錐直線",
   "half_profile_px":PFRONT},
 "side_view":{"bbox":sb,"H_over_D":round(sb[3]/sb[2],4),
   "note":"與正視同形等寬（回轉體 O(2) 軸對稱）；口沿 270 vs 290 屬 AI 圖欄間差異，按各自歸一"},
 "top_view":{"ring_diameters_px":[2*q for q in rings_px],
   "ratios":[1.0,round(rings_px[1]/rings_px[0],4),round(rings_px[2]/rings_px[0],4)],
   "radial_fan":False,"center_cross":True,
   "note":"三同心圓由等角線段構成（零圓原語）；無放射經線；與水洗 v2 的 16 放射 / 11.04° 不同族"},
 "wireframe":{"latitude_lines":lat,"longitude_lines":lon,"radial_in_top":False,
   "note":"經線畫在正/側視，俯視只留三同心環 + 十字"},
 "comparison_with_washer_v2":{"H_over_D":[round(H_over_D,4),0.6049],
   "mouth_ratio":[round(mouth/belly,4),0.6279],"foot_ratio":[round(foot/belly,4),0.5393],
   "equator_from_bottom":[round(1-eq_frac_top,4),0.523],
   "profile":["外凸鼓腹曲線","雙錐直線"],"top_view":["3 環無放射","4 環+16 放射"]},
 "disposition":[
  {"claim":"墨線三視為有效真源","kind":"active","active_layer":"本輪 3D 幾何 / 內嵌讀數",
   "inert_layer":"既有 spec / dna / 網格 / 閾值 / 門（明確不生效，未動）",
   "evidence":"runs/vessel_truth/measurements.json · front_view.half_profile_px","gate_item":"vessel_3d_gate V-3"},
  {"claim":"實物圖只作形制旁證","kind":"inert","active_layer":"",
   "inert_layer":"正投影複刻數值層（不出數值、不取平均）",
   "evidence":"arbitration.form_evidence","gate_item":"step-14 紀律 / vessel_3d_gate V-4"},
  {"claim":"與既有水洗形制不同","kind":"inert","active_layer":"",
   "inert_layer":"既有案例歸屬（不自行假設、不替換、不改名、不新建案例目錄）",
   "evidence":"comparison_with_washer_v2","gate_item":"TASK-112 待裁決"}],
 "self_audit":{"items":[
  {"where":"half_profile","type":"检测对象定义",
   "detail":"初版用 cv2 轮廓点集逐行 min/max，底线 y813 因足边与底线接头断开，半宽误取 43.5（真实足半宽 122.5）",
   "fix":"改逐行左右极值 (g<200, x190..730)，采样到 y805 稳定读数后延至 y814；bbox 由极值算出"},
  {"where":"vessel_3d_gate V-13","type":"判据语义",
   "detail":"用字符串排除『明確不生效』来判断 active 节点，而 active 节点本就允许 inert_layer 含该措辞",
   "fix":"改结构化检查：active 须有 active_layer、inert 须有 inert_layer，不做字符串排除"},
  {"where":"vessel_3d_gate V-18","type":"恒真占位",
   "detail":"初版尾部 or True 使诚实边界判据恒真",
   "fix":"收紧为台账 6 项措辞 + HTML 层『誠實』『不取平均』双载体检查"}],
  "conclusion":"均为判据/检测对象定义修正（R63 同族）；几何、读数、阈值、判据数未动"},
 "honesty":"正/側欄口寬 290/270、俯視外圓 430 與正視腹寬 500 縮放不自洽，按各自歸一；"
   "實物圖含側光、投影與接地陰影，只作形制旁證；像素檢測有閾值與視窗設定；"
   "3D 頁 32 段等角環為顯示層等角重採樣示意，非真源 17 經線逐線複刻；"
   "UNSET 未填；概念級非工程圖紙；引擎 7、技能不增、增長形態 15",
}
(OUT/"measurements.json").write_text(json.dumps(TRUTH,ensure_ascii=False,indent=2),encoding="utf-8")

# ---------- S2 几何：母线回转出 32 段等角线段网格 ----------
D_CONCEPT = 120.0; R_MAX = 60.0; H = round(H_over_D*D_CONCEPT,4)
sc = R_MAX/max(q[1] for q in PFRONT)
y_top, y_bot = PFRONT[0][0], PFRONT[-1][0]
def to_z(y): return round((y_bot-y)/(y_bot-y_top)*H,4)
# 14 个纬线层（对应线框 14 纬），在实测半轮廓上按 z 等距重采样
NLEV, NSEG = 14, 32
zs = [H*i/(NLEV-1) for i in range(NLEV)]
def r_at(z):
    y = y_bot - z/H*(y_bot-y_top)
    # 线性插值实测半轮廓
    PP = sorted([(to_z(q[0]), q[1]*sc) for q in PFRONT])
    return float(np.interp(z,[p[0] for p in PP],[p[1] for p in PP]))
rs = [round(r_at(z),4) for z in zs]
WALL = 2.4   # 概念壁厚（表現層，非工程尺寸）
verts=[];idx={};rings=[];faces=[]
def vid(p):
    k=tuple(round(float(v),4) for v in p)
    if k not in idx: idx[k]=len(verts);verts.append([round(float(v),4) for v in p])
    return idx[k]
def ring(z,r):
    pts=[[round(r*math.cos(2*math.pi*k/NSEG),4),round(r*math.sin(2*math.pi*k/NSEG),4),round(z,4)]
         for k in range(NSEG)]
    rings.append({"z":round(z,4),"r":round(r,4),"pts":pts})
    return [vid(p) for p in pts]
def quad(a,b,c,d):return [(a,b,c),(a,c,d)]
outer=[];inner=[]
for i,z in enumerate(zs):
    outer.append(ring(z,rs[i])); inner.append(ring(z,max(rs[i]-WALL,0.6)))
# 排序 rings 与 v2 页 levels() 口径一致（同 z 半径升序）
rings.sort(key=lambda x:(x["z"],x["r"]))
fo=[];fi=[]
for i in range(NLEV-1):
    for k in range(NSEG):
        k2=(k+1)%NSEG
        fo+=quad(outer[i][k],outer[i][k2],outer[i+1][k2],outer[i+1][k])
        fi+=quad(inner[i][k2],inner[i][k],inner[i+1][k],inner[i+1][k2])
ft=[];fb2=[]
for k in range(NSEG):
    k2=(k+1)%NSEG
    ft+=quad(outer[-1][k2],outer[-1][k],inner[-1][k],inner[-1][k2])
    fb2+=quad(outer[0][k],outer[0][k2],inner[0][k2],inner[0][k])
faces=fo+fi+ft+fb2
# vertices 顺序化（idx 已按生成顺序）
DATA={
 "name":"新真源組 · 鼓腹陶罐 3D 可旋轉","step":"step-36（承接 step-35 落實鏈 / step-27 圓=線取極限 / R49 真源仲裁）",
 "truth":TRUTH,
 "claim":"圓是線排到極致的視覺效果；本頁所有環皆由等角線段構成，零圓/橢圓原語",
 "mesh":{"vertices":len(verts),"faces":len(faces),"rings":len(rings),
   "segments_per_ring":NSEG,"z_levels":NLEV,"angles_deg":360/NSEG,
   "form":"convex_belly_rotational","D":D_CONCEPT,"height":H,
   "H_over_D":round(H_over_D,4),"max_radius":R_MAX,
   "equator_z":round((1-eq_frac_top)*H,4),"wall":WALL,
   "source":"runs/vessel_truth/measurements.json · front_view.half_profile_px → 14 緯層 × 32 等角線段"},
 "spectrum":{n:{"ripple":SPECTRUM[str(n)]["azimuth_ripple"],
   "analytic":SPECTRUM[str(n)]["analytic_1_minus_cos"],"turn":SPECTRUM[str(n)]["turn_angle_deg"]}
   for n in [6,8,12,16,24,32,48]},
 "profile":{"azimuth_ripple":SPECTRUM["32"]["azimuth_ripple"],
   "analytic_upper_bound":SPECTRUM["32"]["analytic_1_minus_cos"],
   "turn_angle_deg":11.25,"note":"n=32 譜系座標；顯示層等角重採樣示意，非真源 17 經線逐線複刻"},
 "line_density":NSEG,"vertices":verts,"rings":rings,"faces":faces,
}
(ROOT/"runs/vessel_3d_data.json").write_text(json.dumps(DATA,ensure_ascii=False,indent=2),encoding="utf-8")

# ---------- S3 可旋转 HTML（单文件零外链） ----------
blob=json.dumps(DATA,ensure_ascii=False,separators=(",",":"))
NODES=[
 ("T01",round(H_over_D,4),"projection_px_ratio","墨線三視 460/500 px","front_view.H_over_D"),
 ("T02",round(mouth/belly,4),"body_half_axis_ratio","口 290 / 最大腹 499 px","front_view.mouth_over_belly"),
 ("T03",round(foot/belly,4),"body_half_axis_ratio","足 246 / 最大腹 499 px","front_view.foot_over_belly"),
 ("T04",round(1-eq_frac_top,4),"dimensionless","赤道自底 0.5087·H","front_view.equator_frac_from_bottom"),
 ("T05",round(rings_px[1]/rings_px[0],4),"dimensionless","俯視中環/外環 294/430 px","top_view.ratios[1]"),
 ("T06",round(rings_px[2]/rings_px[0],4),"dimensionless","俯視內環/外環 247/430 px","top_view.ratios[2]"),
 ("T07",lat,"count","線框三視緯線條數","wireframe.latitude_lines"),
 ("T08",lon,"count","線框三視經線條數","wireframe.longitude_lines"),
 ("T09",H,"length_mm","概念總高 H（D=120 口徑）","mesh.height"),
 ("T10",len(faces),"count","3D 三角面數","mesh.faces"),
]
rnodes=json.dumps([{"id":i,"value":v,"kind":k,"measure":m,"field":f,
                    "source":"runs/vessel_truth/measurements.json 或 runs/vessel_3d_data.json"}
                   for i,v,k,m,f in NODES],ensure_ascii=False)
node_rows="".join(f'<tr><td>{i}</td><td><b>{v}</b></td><td>{k}</td><td>{m}</td></tr>' for i,v,k,m,f in NODES)
HTML=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>新真源組 · 鼓腹陶罐 3D 可旋轉｜step-36</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif}}
.wrap{{max-width:1000px;margin:0 auto;padding:18px 14px 48px}}h1{{font-size:20px;margin:0 0 4px}}
.sub{{color:#7a6f5c;font-size:12px;margin-bottom:12px}}
.cvwrap{{position:relative;border:1px solid #ded3bf;background:#fffdf8;line-height:0}}
canvas{{width:100%;height:auto;display:block;touch-action:none}}
#hud{{position:absolute;left:8px;top:8px;font-size:11px;color:#4b7c88;background:rgba(255,253,248,.8);padding:3px 6px;line-height:1.4}}
#badge{{position:absolute;right:8px;top:8px;font-size:11px;color:#a8802f;background:rgba(255,253,248,.8);padding:3px 6px;line-height:1.4}}
.bar{{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0;align-items:center}}
button{{font-family:inherit;font-size:12px;padding:5px 10px;border:1px solid #ded3bf;background:#fffdf8;color:#2a2622;cursor:pointer}}
button.on{{background:#4b7c88;color:#fff;border-color:#4b7c88}}
.bar label{{font-size:12px;color:#7a6f5c}}input[type=range]{{flex:1;min-width:130px}}
#nval{{font-size:11px;color:#a8802f;min-width:110px}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:9px 12px;font-size:12px;margin:10px 0;line-height:1.7}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
.rp{{background:#fffdf8;border:1px solid #ded3bf;padding:10px 12px;margin:12px 0}}
.rp h2{{font-size:13px;margin:0 0 8px;color:#a8802f}}
table{{border-collapse:collapse;width:100%;font-size:11px}}
td,th{{border-bottom:1px solid #efe8d8;padding:4px 6px;text-align:left}}th{{color:#a8802f}}
code{{background:#efe8d8;padding:1px 4px;font-size:10px}}
footer{{margin-top:24px;color:#7a6f5c;font-size:11px}}</style></head><body><div class="wrap">
<h1>新真源組 · 鼓腹陶罐 3D 可旋轉</h1>
<div class="sub">STEP 36　|　有效真源：墨線三視（正投影）　|　H/D <b>{H_over_D:.4f}</b>　|　外凸鼓腹曲線母線 · 14 緯 × 32 等角線段　|　單文件零外鏈、零 3D 庫、零圓/橢圓原語</div>
<div class="cvwrap"><canvas id="cv" width="1000" height="620"></canvas>
<div id="hud"></div><div id="badge"></div></div>
<div class="bar"><button id="bWire" class="on">線框</button><button id="bSpec">譜系高亮</button>
<button id="bSolid">實體</button><button id="bSpin">自動旋轉</button><button id="bReset">重置</button></div>
<div class="bar"><label>線密度 n</label><input id="rng" type="range" min="6" max="48" step="2" value="32"><span id="nval"></span></div>
<div class="note"><b>怎麼玩</b>：在圖上拖拽（手機直接手指拖）改 yaw / pitch，滾輪或雙指縮放；
按「自動旋轉」看 360° 相位；把 pitch 拖到接近俯視，會看見<b>三同心環</b>（無放射經線）；
拖「線密度 n」由 6 到 48，親眼看見<b>線排到極致時被讀成「圓」</b>。</div>
<div class="rp"><h2>真源讀數台賬（10 節點 · 逐項帶 kind / measure / field）</h2>
<table><tr><th>ID</th><th>值</th><th>kind</th><th>measure</th></tr>{node_rows}</table></div>
<div class="note"><b>形制</b>：外翻口沿 → 頸內收 → 肩外擴 → 最大腹 → 下腹斜收 → 矮圈足。
母線是<b>外凸鼓腹曲線</b>，不是水洗 v2 的雙錐直線；正/側同形等寬（回轉體 O(2)）。
俯視三環比 <b>1 / {rings_px[1]/rings_px[0]:.4f} / {rings_px[2]/rings_px[0]:.4f}</b>，無放射經線；
線框三視 <b>{lat} 緯 × {lon} 經</b>，經線在正/側視、俯視只留三環 + 十字。</div>
<div class="note warn"><b>落實鏈 disposition</b>：墨線三視生效於本頁 3D 幾何與讀數；
側光實物 / 俯視實物含光影與俯角，<b>只作形制旁證、不出複刻數值、不取平均</b>；
既有 spec / dna / 網格 / 閾值 / 門、既有案例歸屬<b>明確不生效</b>（未動、不裁決、不改名）。</div>
<div class="note warn"><b>誠實</b>：32 段等角環為<b>顯示層等角重採樣示意</b>，非真源 17 經線逐線複刻；
正/側欄口寬 290/270、俯視外圓 430 與正視腹寬 500 縮放不自洽，按各自歸一；
實物圖含側光、投影與接地陰影；像素檢測有閾值與視窗設定；解析值為連續方位上界，
360 整數度採樣誤差有界；UNSET 未填、概念級非工程圖紙；引擎仍 7、技能不增、增長形態 15。</div>
<footer>萬有靈助 · 器物造像　|　STEP 36　|　新真源組 3D 可旋轉（舊頁與既有產物一字未改）　|　本頁 0 個外部資源</footer>
</div>
<script>
const D = {blob};
const RNODES = {rnodes};
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const hud=document.getElementById('hud'),badge=document.getElementById('badge');
const rng=document.getElementById('rng'),nval=document.getElementById('nval');
let yaw=28*Math.PI/180,pitch=18*Math.PI/180,zoom=1,mode='wire',spin=false,n=32,drag=null,lastPinch=0;
const INK='#2a2622',CYAN='#4b7c88',SAND='#ded3bf',GOLD='#a8802f',RED='#b03a2e',PAPER='#fffdf8';
function rot(p){{const x=p[0],y=p[1],z=p[2],cY=Math.cos(yaw),sY=Math.sin(yaw),cP=Math.cos(pitch),sP=Math.sin(pitch);
 const x1=x*cY-y*sY,y1=x*sY+y*cY;return [x1,z*cP-y1*sP,y1*cP+z*sP];}}
function project(p){{const q=rot(p),s=3.4*zoom;return [500+q[0]*s,480-q[1]*s,q[2]];}}
function ringPts(rg,N){{const out=[];for(let k=0;k<N;k++){{const t=2*Math.PI*k/N;out.push([rg.r*Math.cos(t),rg.r*Math.sin(t),rg.z]);}}return out;}}
function levels(){{const m=new Map();
 for(const rg of D.rings){{if(!m.has(rg.z))m.set(rg.z,[]);m.get(rg.z).push(rg.r);}}
 return [...m.entries()].sort((a,b)=>a[0]-b[0]).map(([z,rs])=>[z,rs.sort((a,b)=>a-b)]);}}
function polar(r,z,k,N){{const t=2*Math.PI*k/N;return [r*Math.cos(t),r*Math.sin(t),z];}}
function segments(N){{const S=[],LV=levels();
 for(let ri=0;ri<D.rings.length;ri++){{const P=ringPts(D.rings[ri],N);
  for(let k=0;k<N;k++)S.push([P[k],P[(k+1)%N],0,ri]);}}
 for(let i=0;i<LV.length-1;i++){{const [za,ra]=LV[i],[zb,rb]=LV[i+1],m=Math.max(ra.length,rb.length);
  for(let t=0;t<m;t++){{const A=ra[Math.min(t,ra.length-1)],B=rb[Math.min(t,rb.length-1)];
   for(let k=0;k<N;k+=2)S.push([polar(A,za,k,N),polar(B,zb,k,N),1,i]);}}}}
 for(const [z,rs] of LV)if(rs.length>1){{for(let k=0;k<N;k+=4)
  S.push([polar(rs[0],z,k,N),polar(rs[rs.length-1],z,k,N),1,0]);}}
 return S;}}
function draw(){{
 ctx.fillStyle=PAPER;ctx.fillRect(0,0,1000,620);
 ctx.strokeStyle='#efe8d8';ctx.lineWidth=1;
 for(let x=0;x<1000;x+=40){{ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,620);ctx.stroke();}}
 for(let y=0;y<620;y+=40){{ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(1000,y);ctx.stroke();}}
 const ax=project([0,0,0]),az=project([0,0,D.mesh.height]);
 ctx.strokeStyle=SAND;ctx.setLineDash([5,5]);ctx.beginPath();ctx.moveTo(ax[0],ax[1]);ctx.lineTo(az[0],az[1]);ctx.stroke();ctx.setLineDash([]);
 if(mode==='solid'){{
  const F=[];for(const f of D.faces){{const P=[project(D.vertices[f[0]]),project(D.vertices[f[1]]),project(D.vertices[f[2]])];
   F.push([P,(P[0][2]+P[1][2]+P[2][2])/3]);}}
  F.sort((a,b)=>a[1]-b[1]);
  for(const [P,dep] of F){{const u=[P[1][0]-P[0][0],P[1][1]-P[0][1]],v=[P[2][0]-P[0][0],P[2][1]-P[0][1]];
   const cr=u[0]*v[1]-u[1]*v[0];if(cr<=0)continue;const sh=Math.min(1,Math.abs(cr)/2500);
   ctx.fillStyle='rgba(122,111,92,'+(0.10+0.42*sh).toFixed(3)+')';
   ctx.beginPath();ctx.moveTo(P[0][0],P[0][1]);ctx.lineTo(P[1][0],P[1][1]);ctx.lineTo(P[2][0],P[2][1]);ctx.closePath();ctx.fill();}}
 }}
 const S=segments(n),pp=[];
 for(const [a,b,k,ri] of S){{const A=project(a),B=project(b);pp.push([A,B,k,ri,(A[2]+B[2])/2]);}}
 pp.sort((x,y)=>x[4]-y[4]);
 const hiIdx=Math.floor(D.rings.length/2),hi=D.rings[hiIdx];
 for(const [A,B,k,ri,dep] of pp){{
  let c=dep<0?'#a79e8e':(k===0?INK:CYAN),w=dep<0?0.8:1.2;
  if(mode==='spec'){{if(k===0&&ri===hiIdx){{c=GOLD;w=2.4;}}else{{c=dep<0?'#d8cfbe':'#c9bfae';w=0.7;}}}}
  if(mode==='solid'){{c=dep<0?'rgba(160,150,135,.25)':'rgba(42,38,34,.55)';w=0.7;}}
  ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.stroke();}}
 if(mode==='spec'){{const P=ringPts(hi,n);for(const q of P){{const Q=project(q);
  ctx.fillStyle=RED;ctx.fillRect(Q[0]-1.5,Q[1]-1.5,3,3);}}}}
 hud.textContent='yaw '+(yaw*180/Math.PI).toFixed(1)+'° · pitch '+(pitch*180/Math.PI).toFixed(1)+'° · zoom '+zoom.toFixed(2);
 badge.textContent=(mode==='wire'?'線框模式':mode==='spec'?'譜系高亮':'實體模式')+' · n='+n;
}}
function setMode(m){{mode=m;for(const [id,mm] of [['bWire','wire'],['bSpec','spec'],['bSolid','solid']])
 document.getElementById(id).className=(mm===m?'on':'');draw();}}
document.getElementById('bWire').onclick=()=>setMode('wire');
document.getElementById('bSpec').onclick=()=>setMode('spec');
document.getElementById('bSolid').onclick=()=>setMode('solid');
document.getElementById('bSpin').onclick=e=>{{spin=!spin;e.target.className=spin?'on':'';}};
document.getElementById('bReset').onclick=()=>{{yaw=28*Math.PI/180;pitch=18*Math.PI/180;zoom=1;draw();}};
rng.oninput=e=>{{n=+e.target.value;const s=D.spectrum[n]||{{ripple:(1-Math.cos(Math.PI/n)),turn:360/n}};
 nval.textContent='n='+n+' · '+(s.ripple||0).toFixed(6);draw();}};
function down(x,y){{drag=[x,y];}}
function move(x,y){{if(!drag)return;yaw+=(x-drag[0])*0.008;pitch+=(y-drag[1])*0.006;
 pitch=Math.max(-1.4,Math.min(1.4,pitch));drag=[x,y];draw();}}
cv.addEventListener('mousedown',e=>down(e.offsetX,e.offsetY));
window.addEventListener('mousemove',e=>move(e.clientX,e.clientY));
window.addEventListener('mouseup',()=>{{drag=null;}});
cv.addEventListener('wheel',e=>{{e.preventDefault();zoom=Math.max(.45,Math.min(2.6,zoom*(e.deltaY>0?.92:1.08)));draw();}},{{passive:false}});
cv.addEventListener('touchstart',e=>{{e.preventDefault();const t=e.touches[0];down(t.clientX,t.clientY);}},{{passive:false}});
cv.addEventListener('touchmove',e=>{{e.preventDefault();const t=e.touches[0];move(t.clientX,t.clientY);
 if(e.touches.length===2){{const a=e.touches[0],b=e.touches[1],d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
  if(lastPinch){{zoom=Math.max(.45,Math.min(2.6,zoom*d/lastPinch));draw();}}lastPinch=d;}}}},{{passive:false}});
cv.addEventListener('touchend',()=>{{drag=null;lastPinch=0;}},{{passive:false}});
function loop(){{if(spin){{yaw+=0.006;draw();}}requestAnimationFrame(loop);}}
draw();loop();
</script></body></html>'''
p=ROOT/"vessel_3d.html";p.write_text(HTML,encoding="utf-8")

# ---------- S4 静态预览（同一旋转投影口径，四相位） ----------
def preview(path,yaw_deg,pitch_deg,W=1000,Hh=620):
    im=Image.new("RGB",(W,Hh),"#fffdf8");dr=ImageDraw.Draw(im)
    try:f=ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",15)
    except Exception:f=ImageFont.load_default()
    for x in range(0,W,40):dr.line((x,0,x,Hh),fill="#efe8d8")
    for y in range(0,Hh,40):dr.line((0,y,W,y),fill="#efe8d8")
    Y,P=math.radians(yaw_deg),math.radians(pitch_deg)
    def proj(q):
        x,y,z=q;x1=x*math.cos(Y)-y*math.sin(Y);y1=x*math.sin(Y)+y*math.cos(Y)
        s=3.4;return (500+(x1)*s,480-(z*math.cos(P)-y1*math.sin(P))*s,(y1*math.cos(P)+z*math.sin(P)))
    def rp(rg,N=32):return [[rg["r"]*math.cos(2*math.pi*k/N),rg["r"]*math.sin(2*math.pi*k/N),rg["z"]] for k in range(N)]
    segs=[]
    for ri,rg in enumerate(rings):
        P0=rp(rg)
        for k in range(32):segs.append((proj(P0[k]),proj(P0[(k+1)%32]),0,ri))
    for i in range(NLEV-1):
        for k in range(0,32,2):
            A=rings[2*i];B=rings[2*(i+1)]
            segs.append((proj([A["r"]*math.cos(2*math.pi*k/32),A["r"]*math.sin(2*math.pi*k/32),A["z"]]),
                         proj([B["r"]*math.cos(2*math.pi*k/32),B["r"]*math.sin(2*math.pi*k/32),B["z"]]),1,i))
    segs.sort(key=lambda q:(q[0][2]+q[1][2])/2)
    for A,B,k,ri in segs:
        c="#a79e8e" if (A[2]+B[2])/2<0 else ("#2a2622" if k==0 else "#4b7c88")
        dr.line((A[0],A[1],B[0],B[1]),fill=c,width=1)
    dr.text((14,Hh-28),f"yaw {yaw_deg}° · pitch {pitch_deg}° · 同一 D.mesh 幾何",font=f,fill="#4b7c88")
    im.save(path)
prev=DESIGN/"18_鼓腹陶罐_3D四相位.png"
phases=[(28,18),(100,18),(180,58),(255,-8)]
ims=[]
for i,(ya,pi) in enumerate(phases):
    q=DESIGN/f"_vphase{i}.png";preview(q,ya,pi);ims.append(Image.open(q))
board=Image.new("RGB",(1000,620),"#f6f1e7")
for i,im in enumerate(ims):board.paste(im.resize((500,310),Image.LANCZOS),((i%2)*500,(i//2)*310))
board.save(prev)
for i in range(4):(DESIGN/f"_vphase{i}.png").unlink()

ext=re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+',HTML)
print(json.dumps({"html":str(p),"bytes":p.stat().st_size,
 "data":str(ROOT/'runs/vessel_3d_data.json'),"truth":str(OUT/'measurements.json'),
 "preview":str(prev),"H_over_D":round(H_over_D,4),"H":H,"D":D_CONCEPT,
 "vertices":len(verts),"faces":len(faces),"rings":len(rings),
 "lat":lat,"lon":lon,"top_ratios":TRUTH["top_view"]["ratios"],
 "circle":HTML.count("<circle"),"ellipse":HTML.count("<ellipse"),"external":len(ext),
 "nodes":len(NODES)},ensure_ascii=False,indent=1))
