# -*- coding: utf-8 -*-
"""step-21 · 回到设计本身：几何实测反算 → 校正过期文字层 → 真出图 → 落盘可导入设计数据
不裁决 TASK-093（A/B 形制并列）、不填 UNSET、不改安装参数（避免复合量反噬）。
复跑：python3 scripts/design_step21.py
"""
import base64, csv, json, math, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
import numpy as np
import cairosvg
D=G.D;S=G.SPOUT;V=G.VIEWS
OUT=ROOT/"design";OUT.mkdir(exist_ok=True)
W,H=G.W,G.H
INK,CYAN,SAND,RED,GOLD,PAPER=G.INK,G.CYAN,G.SAND,G.RED,G.GOLD,G.PAPER

# ---------- 1. 几何实测反算（唯一真源） ----------
tops=[s["z_top"] for s in S];bots=[s["z_bot"] for s in S];xs=[s["c"][0] for s in S]
TA=math.degrees(math.atan2(tops[-1]-tops[0],xs[-1]-xs[0]))
BA=math.degrees(math.atan2(bots[-1]-bots[0],xs[-1]-xs[0]))
AXIS=(TA+BA)/2
RATIO=D["spout_tip_half_y"]/D["spout_root_half_y"]
allr=np.concatenate([s["ring"] for s in S]);body=np.concatenate(G.RINGS)
PROT=(allr[:,0].max()-body[:,0].max())/(2*D["body_half_w"])
TRUTH={
 "version":"step-21","source":"prajna_3d_views.py / SPOUT / HANDLE / CIRCLES / KNOB 几何实测",
 "basis":"概念推定 · 非工程尺寸","spout_form_3d":D["spout_form_3d"],
 "measurements":{
  "top_edge_deg":round(TA,2),"bottom_edge_deg":round(BA,2),"axis_deg":round(AXIS,2),
  "truth_top_deg":31.8,"truth_bottom_deg":58.1,"bottom_edge_gap":round(BA-58.1,2),
  "top_edge_gap":round(TA-31.8,2),
  "top_view_converge_ratio":round(float(RATIO),4),"truth_ratio":0.221,
  "protrude_over_B":round(float(PROT),4),
  "root_ellipse_y":D["spout_root_half_y"],"root_ellipse_z":D["spout_root_half_h"],
  "tip_circle_r":D["spout_tip_half_h"],"tip_is_circle":abs(D["spout_tip_half_y"]-D["spout_tip_half_h"])<1e-9,
  "mouth_ellipse_y":D["spout_mouth_r_y"],"mouth_ellipse_z":D["spout_mouth_r_h"],
  "section_count":len(S),"fan_count":D["radial_fan_count"],
  "mouth_grid_lines":len(G.MOUTH_GRID),"junction_fold_lines":len(G.JUNCTION_LINES),
  "handle_apex_z":round(float(G.HANDLE[:,2].max()),3),
  "knob_top_z":round(float(np.concatenate(G.KNOB)[:,2].max()),3)},
 "stale_declarations_found":[
  {"where":"vector_sop_gate.py Z1-3 note / docs / progress","claim":"本版下缘角 38.1°","measured":round(BA,2),
   "verdict":"过期快照；几何层已由 step-17 联合变量组闭合到 60.49（真源 58.1，差 +2.39）"},
  {"where":"vector_sop_gate.py Z1-18 note / docs","claim":"我方俯视收敛比 0.714","measured":round(float(RATIO),4),
   "verdict":"过期快照；实测 0.600，真源 0.221 差距仍在"}],
 "not_touched":{
  "TASK-093":"A 圆断面扫掠 / B 楔形方口未裁决",
  "UNSET":"止口间隙/收缩率/烧成公差未填",
  "install_params":"spout_len/tip_z_bias/elev 未动（防凸出 0.221 与轴倾角 46 反噬）",
  "why_ratio_cannot_close":"step-22 量纲澄清后修正：0.221 是俯视投影墨线跨度比、0.600 是本体半轴比，非同一量；B 楔形分支已精确达 0.221，A 圆断面保持 0.600，不需裁决 TASK-093（见 design/perfect_design.json）"}}
(OUT/"design_truth.json").write_text(json.dumps(TRUTH,ensure_ascii=False,indent=2),encoding="utf-8")

# ---------- 2. 可导入设计数据（实测点列，A/B 并列不裁决） ----------
rows=[]
def rec(group,name,idx,p):
    rows.append([group,name,idx,round(float(p[0]),4),round(float(p[1]),4),round(float(p[2]),4)])
for i,s in enumerate(S):
    for j,q in enumerate(s["ring"]):rec("A_spout_section",f"sec{i:02d}",j,q)
for i,L in enumerate(G.FAN[:D["radial_fan_count"]]):
    for j,p in enumerate(L):rec("A_spout_fan",f"fan{i:02d}",j,p)
for i,L in enumerate(G.JUNCTION_LINES):
    for j,p in enumerate(L):rec("A_junction_fold",f"fold{i:02d}",j,p)
for i,L in enumerate(G.MOUTH_GRID):
    for j,p in enumerate(L):rec("A_mouth_grid",f"grid{i:02d}",j,p)
for i,p in enumerate(G.HANDLE):rec("handle_arch","arch",i,p)
for i,c in enumerate(G.CIRCLES):
    for j,p in enumerate(c):rec("lid_ring",f"ring{i}",j,p)
for i,L in enumerate(G.KNOB):
    for j,p in enumerate(L):rec("knob",f"knob{i:02d}",j,p)
# B 分支：4 角点楔形断面（由 A 的椭圆四极值派生，不新增器物尺寸）
for i,s in enumerate(S):
    for j,p in enumerate(s["corners"]):rec("B_wedge_section",f"sec{i:02d}",j,p)
with open(OUT/"curve_points.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f);w.writerow(["group","curve","index","x","y","z"]);w.writerows(rows)

RHINO='''# -*- coding: utf-8 -*-
"""step-21 可导入 Rhino 的设计曲线（rhinoscriptsyntax，Rhino 8 PythonScript 执行）
数据全部来自 design/curve_points.csv 实测点列，不新增器物尺寸、不填 UNSET。
A = 圆形断面扫掠（R40）；B = 4 角点楔形（step-17 新真源）。**两分支并列，不裁决 TASK-093**。
用法：Rhino → 工具 > PythonScript > 编辑/运行本文件；或 `_RunPythonScript`。
需试错验证：Rhino 版本对 rhinoscriptsyntax 的 AddInterpCurve / AddPolyline 参数差异。
"""
import csv, os, rhinoscriptsyntax as rs
HERE=os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else rs.WorkingFolder()
CSV=os.path.join(HERE,"curve_points.csv")
groups={}
with open(CSV,encoding="utf-8") as f:
    for r in csv.DictReader(f):
        key=(r["group"],r["curve"])
        groups.setdefault(key,[]).append((float(r["x"]),float(r["y"]),float(r["z"])))
def layer(g):
    n="STEP21_"+g
    if not rs.IsLayer(n):rs.AddLayer(n)
    return n
made=0
for (g,name),pts in sorted(groups.items()):
    if len(pts)<2:continue
    rs.CurrentLayer(layer(g))
    if g.startswith("B_"):rs.AddPolyline(pts)          # 4 角点楔形：直边，保硬棱
    else:rs.AddInterpCurve(pts,degree=5)               # 5 阶，与全库阶数口径一致
    made+=1
rs.CurrentLayer("Default")
print("step-21 imported curves:",made,"| A/B 双分支并列 | 概念推定，非工程尺寸")
'''
(OUT/"rhino_import.py").write_text(RHINO,encoding="utf-8")
(OUT/"README.md").write_text("""# step-21 设计数据（可导入 Rhino）

- `design_truth.json`：由 `SPOUT / HANDLE / CIRCLES / KNOB` 几何**实测反算**的设计读数，
  含两处过期声明的核对结论。概念推定，非工程尺寸。
- `curve_points.csv`：实测点列（A 圆断面 8 断面/24 经线/8 交界弯折/12 口面网格、
  提梁 64 点、盖座四环、珠钮 15 线，B 楔形 8×4 角点）。
- `rhino_import.py`：Rhino 8 PythonScript 导入脚本，按 group 分层建曲线；
  **A/B 双分支并列，不裁决 TASK-093**。
- `04_壺嘴設計細部圖.svg / .png`：从同一几何源真出的设计细部图（四窗口 + 实测读数标注）。

口径：未填 UNSET；未改 `spout_len` / `tip_z_bias` / `spout_elev_deg`（防凸出 0.221
与轴倾角 46 的复合量反噬）；引擎仍 7。
""",encoding="utf-8")

# ---------- 3. 真出图：壶嘴设计细部图（四窗口共用同一几何源） ----------
def head(t,s):return G.head(t,s)
def poly(q,c=INK,w=1.0,dash=None):return G.poly(q,c,w,dash)
def label(x,y,t,size=14,c=INK):return G.label(x,y,t,size,c)
def dot(x,y,c=RED):return G.dot(x,y,c)
def box(x,y,w,h,title,tag):
    return [f'<defs><clipPath id="clip{tag}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>',
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fffdf8" stroke="{SAND}" stroke-width="1"/>',
            f'<g clip-path="url(#clip{tag})">',
            label(x+14,y+26,title,15,CYAN)]
def fit(x,y,w,h,C,pts,pad=34):
    """按窗口自适配缩放/偏移：几何中心→窗口中心，bbox 留 pad 边。"""
    q=G.proj(np.asarray(pts,float),C,1.0,(0,0),True)
    x0,x1=float(q[:,0].min()),float(q[:,0].max());y0,y1=float(q[:,1].min()),float(q[:,1].max())
    sc=min((w-2*pad)/max(x1-x0,1e-6),(h-2*pad)/max(y1-y0,1e-6))
    off=(x+w/2-sc*(x0+x1)/2, y+h/2-sc*(y0+y1)/2)
    return sc,off
GEOM=np.vstack([np.asarray([q for s in S for q in s["ring"]],float),
                np.asarray([q for L in G.FAN for q in L],float),
                np.asarray([q for L in G.JUNCTION_LINES for q in L],float),
                np.asarray([q for L in G.MOUTH_GRID for q in L],float)])
def lines2(buf,L,C,sc,off,color,w=0.6,dash=None):
    for q in L:buf.append(poly(G.proj(q,C,sc,off,True),color,w,dash))

s=head("般若自在燒壺 · 壺嘴設計細部圖",
 "STEP 21 / 04　|　幾何實測反算 · 交界橢圓 → 8 斷面 → 斜切橢圓口　|　四窗口共用同一三維源 · 概念推定")

# 窗口定义（投影参数不同，几何源相同）
WINS=[("主視 · 放射拓撲",V["front"],(430,640),5.1,40,140,620,520),
      ("俯視 · 收斂與口面",V["top"],(1060,360),5.6,700,140,620,420),
      ("軸測 · 三維認知",V["iso"],(1100,830),3.4,700,600,620,390)]
# 主视单独放大画
# 主视
X,Y,BW,BH,PAD=40,140,620,520,34
s+=box(X,Y,BW,BH,"主視 · 放射拓撲（放大）","A")
scA,offA=fit(X,Y,BW,BH,V["front"],GEOM,PAD)
lines2(s,G.FAN[:D["radial_fan_count"]],V["front"],scA,offA,INK,0.75)
lines2(s,G.JUNCTION_LINES,V["front"],scA,offA,CYAN,0.8,"3 3")
lines2(s,G.MOUTH_GRID,V["front"],scA,offA,CYAN,0.55)
for sec in S:lines2(s,[sec["ring"]+[sec["ring"][0]]],V["front"],scA,offA,GOLD,0.55)
s.append(poly(G.proj(np.array([[xs[i],0,tops[i]] for i in range(len(xs))],float),V["front"],scA,offA,True),RED,1.4))
s.append(poly(G.proj(np.array([[xs[i],0,bots[i]] for i in range(len(xs))],float),V["front"],scA,offA,True),RED,1.4))
s.append('</g>')

# 俯视
X,Y,BW,BH=700,140,620,420
s+=box(X,Y,BW,BH,"俯視 · 收斂與斜切橢圓口","B")
scB,offB=fit(X,Y,BW,BH,V["top"],GEOM,PAD)
lines2(s,G.FAN[:D["radial_fan_count"]],V["top"],scB,offB,INK,0.65)
lines2(s,G.MOUTH_GRID,V["top"],scB,offB,CYAN,0.5)
for sec in S:lines2(s,[sec["ring"]+[sec["ring"][0]]],V["top"],scB,offB,GOLD,0.55)
s.append('</g>')

# 轴测
X,Y,BW,BH=700,600,620,390
s+=box(X,Y,BW,BH,"軸測 · 三維認知（同一幾何源）","C")
scC,offC=fit(X,Y,BW,BH,V["iso"],GEOM,PAD)
lines2(s,G.FAN[:D["radial_fan_count"]],V["iso"],scC,offC,INK,0.6)
lines2(s,G.JUNCTION_LINES,V["iso"],scC,offC,CYAN,0.7,"3 3")
for sec in S:lines2(s,[sec["ring"]+[sec["ring"][0]]],V["iso"],scC,offC,GOLD,0.5)
s.append('</g>')

# 左栏实测读数（真数字）
m=TRUTH["measurements"]
NOTES=[("實測讀數（非假設）",GOLD,17),
 (f'上緣 {m["top_edge_deg"]}°  /  下緣 {m["bottom_edge_deg"]}°',INK,15),
 (f'軸傾角 {m["axis_deg"]}°　真源上/下 31.8° / 58.1°',CYAN,13),
 (f'下緣差 {m["bottom_edge_gap"]:+.2f}°（舊聲明 38.1° 已過期）',RED,13),
 (f'凸出 / 身寬 {m["protrude_over_B"]}　軸傾角保持 46.0',INK,14),
 (f'根部橢圓 Y {m["root_ellipse_y"]} / Z {m["root_ellipse_z"]}',INK,14),
 (f'末端斷面 r={m["tip_circle_r"]}（圓）· {len(S)} 斷面',INK,14),
 (f'斜切橢圓口 {m["mouth_ellipse_y"]}/{m["mouth_ellipse_z"]} · 偏置 {D["spout_tip_z_bias"]}',INK,13),
 (f'俯視收斂 {m["top_view_converge_ratio"]}　真源 0.221',RED,14),
 (f'{m["fan_count"]} 主經線 · {m["junction_fold_lines"]} 交界彎折 · {m["mouth_grid_lines"]} 口面網格',CYAN,13),
 ("",INK,12),
 ("A 圓斷面掃掠 / B 楔形方口",GOLD,15),
 ("TASK-093 待點名，本圖不裁決",RED,13),
 ("量綱澄清見 step-22：0.221 為投影跨度比",CYAN,12),
 ("UNSET 未填 · 概念級非工程圖紙",GOLD,12)]
y=690
for t,c,sz in NOTES:
    if t:s.append(label(56,y,t,sz,c))
    y+=24
s+=G.tail("STEP 21　|　幾何實測反算 · 未改安裝參數 · A/B 雙分支並列")
p=OUT/"04_壺嘴設計細部圖.svg";p.write_text("\n".join(s),encoding="utf-8")
cairosvg.svg2png(bytestring="\n".join(s).encode("utf-8"),write_to=str(p.with_suffix(".png")),output_width=W,output_height=H)

print(json.dumps({"truth":str(OUT/"design_truth.json"),"csv":str(OUT/"curve_points.csv"),
 "rhino":str(OUT/"rhino_import.py"),"figure":str(p.with_suffix(".png")),
 "csv_rows":len(rows),"curves":len(groups) if False else None,
 "measured":{"bottom_edge_deg":round(BA,2),"ratio":round(float(RATIO),4),"protrude":round(float(PROT),4)}},
 ensure_ascii=False,indent=2))
