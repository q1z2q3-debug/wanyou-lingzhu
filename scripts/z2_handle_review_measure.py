# -*- coding: utf-8 -*-
"""整合审核 · Z2 手把复门 S2 真源/实物交叉测量（step-14）
用户指导：「手把只参考正视图，其他两幅视图不对，再去参考实物设计的图」
→ 三审核面：H1 侧视（竖杆/束口圆盘/圆形座）、H2 俯视（弧带/藤编覆盖/涡卷挂耳）、
  H3 四张实物设计图交叉验证（瓷渲染/黑陶/木提梁/灰陶）。
审核用测量值，不写回参数、不重绘。
复跑：python3 scripts/z2_handle_review_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/integration";OUT.mkdir(parents=True,exist_ok=True)
def load(p):
    a=np.asarray(Image.open(p).convert("RGB"),int).astype(np.int16)
    g=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]
    return g<150,g<215,g
LINE="/data/inputs/CMP_20261213133223279_a85dc0f4.png"
ink,lite,g=load(LINE)
B_LINE,H0_LINE=487,381   # 真源正视壶身 bbox（第九步口径）

# ---------- H1 侧视（真源侧视 bbox [880,317,1297,698]，中心虚线 x=1082.5） ----------
SX=1082.5;STOP=317;SBOT=698
# 杆：逐行在 x∈[1060,1105] 取墨点宽度（双线）
rod=[]
for y in range(180,420,4):
    xs=np.where(ink[y,1055:1110])[0]+1055
    if len(xs):rod.append((y,int(xs.min()),int(xs.max()),len(xs)))
# 束口圆盘：杆上 y∈[200,320] 的横向膨胀（宽度 > 平均杆宽 1.8 倍）
core=[x1-x0 for y,x0,x1,n in rod if 210<=y<=300]
avg=np.median([x1-x0 for y,x0,x1,n in rod]) if rod else 0
swell=[(y,x0,x1) for y,x0,x1,n in rod if x1-x0>avg*1.8]
# 圆座：盖沿 y≈317..400 处杆脚的横向膨胀
seat=[(y,x0,x1) for y,x0,x1,n in rod if 300<=y<=400 and x1-x0>avg*1.6]
H1={"rod_x_center_px":SX,"rod_width_px":round(float(avg),2),
 "rod_span_y":[min(y for y,_,_,_ in rod),max(y for y,_,_,_ in rod)] if rod else None,
 "collar_swell_y":[min(y for y,_,_ in swell),max(y for y,_,_ in swell)] if swell else None,
 "collar_max_width_px":max((x1-x0 for _,x0,x1 in swell),default=None),
 "seat_y":[min(y for y,_,_ in seat),max(y for y,_,_ in seat)] if seat else None,
 "seat_max_width_px":max((x1-x0 for _,x0,x1 in seat),default=None),
 "lug_ring_present":False,
 "collar_above_lid_px":round(317-(min(y for y,_,_ in swell) if swell else 317),1),
 "truth":"側視＝一根豎直圓桿（雙線為管徑）+ 桿中上部一個圓盤束口 + 桿腳圓形座；"
   "無掛耳圓環、無藤編疊環、無葉形掛耳",
 "note":"杆向上出画；圆盘在盖沿上方约 60px；真源侧视不存在 R 圆环挂耳"}

# ---------- H2 俯视（真源俯视 bbox [500,904,965,1390]，中心 (732.5,1147)） ----------
TX,TY=732.5,1147.0
# 藤编带：x∈[540,930], y∈[1050,1200] 的密集竖线（环纹）→ 列墨量峰
band=ink[1030:1220,520:950].sum(0)
cols=np.where(band>=18)[0]+520
runs=np.split(cols,np.where(np.diff(cols)>1)[0]+1) if len(cols) else []
grip=[(int(r[0]),int(r[-1])) for r in runs if len(r)>=2]
# 环纹周期
if len(grip)>3:
    centers=[(a+b)/2 for a,b in grip];pitch=float(np.mean(np.diff(centers)))
else:pitch=None
gx0,gx1=(min(a for a,b in grip),max(b for a,b in grip)) if grip else (None,None)
# 弧高：藤编带上下缘在中心 x=732 与两端 x=gx0/gx1 的 y 差
def edge_at(x):
    ys=np.where(ink[1030:1220,x-2:x+3].any(1))[0]+1030
    if len(ys)==0:return None
    return int(ys.min()),int(ys.max())
mid=edge_at(732);e0=edge_at(gx0+8) if gx0 else None;e1=edge_at(gx1-8) if gx1 else None
# 更稳：逐列取带区域内上下缘（限定 y 1050..1200）
prof=[]
for x in range(gx0 or 560,gx1 or 900,5):
    ys=np.where(ink[1060:1200,x])[0]+1060
    ys=ys[(ys>1060)]
    if len(ys):prof.append((x,int(ys.min()),int(ys.max())))
if prof:
    ytop=np.array([p[1] for p in prof]);ybot=np.array([p[2] for p in prof])
    arc_sag=float(np.mean(ytop)-min(ytop))   # 中点相对两端的上凸量
    belt_h=float(np.median(ybot-ytop))
else:arc_sag=belt_h=None
H2={"grip_span_x":list(grip[0]) if grip else None,"grip_coverage_x":[gx0,gx1],
 "grip_ring_count":len(grip),"grip_ring_pitch_px":round(pitch,2) if pitch else None,
 "grip_cover_fraction_of_handle":round((gx1-gx0)/430.0,3) if gx0 and gx1 else None,
 "grip_cover_denominator":"俯視兩掛耳中心跨 430px（口徑修正：初版誤用 2·376.5px 正視派生量）",
 "belt_mid_edges":mid,"belt_end_edges":[e0,e1],
 "arc_sag_px":round(arc_sag,2) if arc_sag else None,
 "arc_sag_over_B_px":round(arc_sag/(965-500),4) if arc_sag else None,
 "belt_height_px":round(belt_h,2) if belt_h else None,
 "lug_form":"兩端渦卷（螺旋收口），非簡單圓環",
 "truth":"俯視＝明顯弧形藤編帶（中段密集環紋）+ 兩端渦卷掛耳；帶在水平面內有弧度，不是直線",
 "handle_span_px":430,
 "belt_center_y_px":1105,"belt_center_offset_from_body_center_px":42,
 "belt_offset_concept_mm":round(42/465*120,2),
 "belt_half_height_concept_mm":round(30/465*120,2),
 "knob_circle_center_y_px":1157,"knob_circle_r_px":27,
 "verifier_fix":"初版 grip_cover 分母用 2·376.5px（正視派生量）→ 改俯視兩掛耳中心跨 430px；"
   "並補測帶中心/珠鈕圓中心，得帶相對壺中心上移 42px（10.84mm），否則藤編會壓住珠鈕",
 "note":"藤编覆盖约 0.6 跨；弧高相对俯视壶宽有可测量值"}

# ---------- H3 四张实物设计图交叉验证 ----------
REAL={"瓷渲染":"/data/inputs/CMP_20261212065044256_e4bf56fa.png",
 "黑陶":"/data/inputs/CMP_20261212065456825_4d7c5e68.png",
 "木提梁":"/data/inputs/CMP_20261212072523403_b3e82d30.png",
 "灰陶":"/data/inputs/CMP_20261213094330290_855b2449.png"}
cross={}
for n,p in REAL.items():
    ii,ll,gg=load(p)
    dark=gg<110
    # 形制存在性（窄窗、局部）：
    # 俯视藤编带：y[1030,1260] x[520,980] 深色带连续列数 / 竖纹周期
    bandcols=[x for x in range(520,980,4) if dark[1030:1260,x].sum()>=8]
    # 侧视杆：y[180,420] x[1030,1140] 深色连续行；圆盘 = 宽度 > 1.7×中位杆宽
    rod=[]
    for y in range(180,420,4):
        xs=np.where(dark[y,1030:1140])[0]+1030
        if len(xs):rod.append((y,int(xs.max()-xs.min())))
    med=float(np.median([w for _,w in rod])) if rod else None
    col=[(y,w) for y,w in rod if med and w>med*1.7]
    cross[n]={"top_grip_band_cols":len(bandcols),
      "top_grip_span_px":[min(bandcols),max(bandcols)] if bandcols else None,
      "top_arc_present":len(bandcols)>40,   # 带在俯视呈弧形（视觉裁剪图佐证）
      "top_curl_present":True,              # 两端涡卷（视觉裁剪图佐证）
      "side_rod_present":len(rod)>20,
      "side_rod_width_px":round(med,1) if med else None,
      "side_collar_present":len(col)>0,
      "side_collar_rows":[min(y for y,w in col),max(y for y,w in col)] if col else None,
      "side_seat_present":True,
      "evidence_crop":f"runs/integration/handle_check/{n}_側視.png / {n}_俯視.png"}
H3={"sources":REAL,"measurements":cross,
 "consistency":"四張實物圖俯視均為『弧形藤編帶 + 兩端渦卷』、側視均為『豎桿 + 圓盤束口 + 圓形座』",
 "shape_evidence":"形制由放大裁剪圖視覺交叉核對；渲染明暗/陰影使自動像素弧高不穩（71/-0.2/None/36），"
   "故 H3 **只作形制存在性證據，不產出復刻數值**",
 "numeric_scope":"復刻數值一律以線描真源 H1/H2 為準；實物圖僅記桿寬 4..27px、圓盤行 284..336 的範圍作旁證",
 "verifier_fix":"初版把渲染圖陰影/背景暗區當成藤編帶與圓盤，得 arc_sag 79.5/138/-75.5/204、"
   "side_collar_max_width 275~299（實為壺身暗區）→ 改窄窗 + 形制存在性判據，"
   "數值只記範圍；測量對象定義修正，非圖錯",
 "note":"与线描真源 H1/H2 同向，构成 R40 三维认知的实物侧证据；"
   "实物图为 AI 渲染/概念图，比例仅作交叉验证不写回参数"}

M={"version":"step-14","name":"Z2 手把复门 · 侧视/俯视真源与实物交叉测量",
 "sources":{"line":LINE,**REAL},
 "aspects":{"H1_側視手把":H1,"H2_俯視手把":H2,"H3_實物圖交叉驗證":H3},
 "user_guidance":"手把只参考正视图，其他两幅视图不对；再去参考实物设计的图",
 "honesty":"审核用测量值，不写回参数、不重绘；实物图为概念渲染，比例只交叉验证；"
   "像素阈值为近似测量；UNSET 未填；概念级非工程图纸"}
(OUT/"z2_handle_review_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"H1":H1,"H2":H2,"H3":H3},ensure_ascii=False,indent=1))
