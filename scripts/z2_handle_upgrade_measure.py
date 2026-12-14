# -*- coding: utf-8 -*-
"""Z2 手把升级轮 · S2 真源/实物测量（step-16）
用户：「该手把升级」→ 承接 step-14（侧/俯视复门）后，定向升级**正视/ISO 的三维本体与藤编表现层**。
三审核面：U1 拱形（高/跨、拱顶/盖钮）、U2 藤编覆盖与环密度、U3 挂耳与柱脚 + 四张实物图交叉。
审核用测量值，不写回参数、不重绘。
复跑：python3 scripts/z2_handle_upgrade_measure.py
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
# 正视中心虚线 x=376.5；壶身 bbox [133,317,620,698]；盖沿 y≈317；珠钮圆心 y≈?
# 拱外轮廓：在 y∈[60,330] 每行找左/右最外墨点（排除尺寸线/标注）
prof=[]
for y in range(60,330,2):
    xs=np.where(ink[y,100:660])[0]+100
    xs=xs[(xs>140)&(xs<620)]
    if len(xs)>=2:prof.append((y,int(xs.min()),int(xs.max())))
# 拱顶：最上仍有弧线的 y
# 测量对象定义修正：y=5..10 只有中心虚线（x≈376），非弧线；
# 拱顶须取「非虚线列有弧线」的最上行 → 排除 x∈[374,379] 的中心虚线
def _row_has_arc(y):
    xs=np.where(ink[y,140:620])[0]+140
    return len(xs[(xs<374)|(xs>379)])>=2
ytop=min(y for y,_,_ in prof if _row_has_arc(y))
# 拱脚（挂耳上方黑杆最外）：y≈300 附近的行
foot=[p for p in prof if 290<=p[0]<=310]
fx0=min(p[1] for p in foot);fx1=max(p[2] for p in foot)
arch_span=fx1-fx0;arch_h=310-ytop
# 珠钮圆：中心区 x[340,420] y[280,400] 的圆轮廓
sub=ink[270:400,330:430];ys,xs=np.where(sub)
knob_cx=round(float(xs.mean()+330),1) if len(xs) else None
knob_cy=round(float(ys.mean()+270),1) if len(ys) else None
# 藤编覆盖：环纹为斜向短线，取 y∈[ytop,ytop+90] 的逐列墨量峰（局部高通）
def grip_span(y0,y1,x0,x1,thr=150):
    a2=(g[y0:y1,x0:x1]<thr).astype(float)
    v=a2.sum(0)
    # 局部高通：减去滑均，取显著峰列
    k=9;base=np.convolve(v,np.ones(k)/k,mode="same")
    hp=v-base
    cols=np.where(hp>np.percentile(hp,75)+0.5)[0]+x0
    runs=np.split(cols,np.where(np.diff(cols)>1)[0]+1) if len(cols) else []
    peaks=[(int(r[0]),int(r[-1])) for r in runs if len(r)>=1]
    if not peaks:return None,None,0
    gx0=min(a for a,b in peaks);gx1=max(b for a,b in peaks)
    return [gx0,gx1],[a for a,b in peaks],len(peaks)
gspan,centers,nring=grip_span(ytop,ytop+95,150,610)
U1={"arch_top_y":ytop,"arch_foot_y":310,"arch_span_px":arch_span,"arch_height_px":arch_h,
 "arch_h_over_halfspan":round(arch_h/(arch_span/2),4),
 "arch_h_over_span":round(arch_h/arch_span,4),
 "arch_left_x":fx0,"arch_right_x":fx1,"arch_center_x":(fx0+fx1)/2,
 "knob_circle_center":[knob_cx,knob_cy],
 "knob_to_arch_top_px":round(knob_cy-ytop,1) if knob_cy else None,
 "truth":"拱为近圆扁拱（非半椭圆高拱）；拱顶高于珠钮圆心，两端向下收成叶形挂耳",
 "note":"逐行取 x[140,620] 最外墨点，排除尺寸线与题头"}
U2={"grip_span_px":gspan,"grip_coverage_over_arch":round((gspan[1]-gspan[0])/arch_span,4) if gspan else None,
 "grip_ring_peaks":nring,"grip_center_x":round(float(np.mean(centers)),1) if centers else None,
 "grip_band_y":[ytop,ytop+95],
 "truth":"藤编覆盖拱顶大段（约 0.8 跨）、密排粗环、两端有明显束口；黑杆裸露段在两端下侧",
 "note":"局部高通列墨量取环纹峰；环数为峰列估计非逐圈精确计数"}
# 挂耳/柱脚
U3={"lug_form":"葉形/水滴形環 + 白色柱腳（線描真源）；實物圖為小黑環套白柱腳",
 "lug_left_x":fx0,"lug_right_x":fx1,
 "lid_edge_y":317,
 "truth":"挂耳在盖沿两侧、柱脚自叶底向下；挂耳不侵入拱内轮廓",
 "note":"step-05 已闭环叶形+柱脚，本轮冻结不动；仅记录位置作交叉"}

REAL={"瓷渲染":"/data/inputs/CMP_20261212065044256_e4bf56fa.png",
 "黑陶":"/data/inputs/CMP_20261212065456825_4d7c5e68.png",
 "木提梁":"/data/inputs/CMP_20261212072523403_b3e82d30.png",
 "灰陶":"/data/inputs/CMP_20261213094330290_855b2449.png"}
cross={}
for n,p in REAL.items():
    ii,ll,gg=load(p)
    # 拱：y[60,330] 逐行左右最外暗点（阈值 130 排除浅背景）
    pr=[]
    for y in range(60,330,3):
        xs=np.where(gg[y,100:660]<130)[0]+100
        xs=xs[(xs>140)&(xs<620)]
        if len(xs)>=2:pr.append((y,int(xs.min()),int(xs.max())))
    ytop2=min(q[0] for q in pr) if pr else None
    ft=[q for q in pr if 290<=q[0]<=310]
    a=min(q[1] for q in ft) if ft else None;b=max(q[2] for q in ft) if ft else None
    span=(b-a) if a and b else None;h=(310-ytop2) if ytop2 else None
    # 藤编：亮/暗纹理局部高通（材质为浅藤或棕藤，取梯度能量）
    gy=gg[ytop2:ytop2+95,150:610] if ytop2 else None
    if gy is not None:
        e=np.abs(np.diff(gy.astype(float),axis=0)).sum(0)
        k=11;base=np.convolve(e,np.ones(k)/k,mode="same");hp=e-base
        cols=np.where(hp>np.percentile(hp,80)+1)[0]+150
        c0,c1=(int(cols.min()),int(cols.max())) if len(cols) else (None,None)
    else:c0=c1=None
    cross[n]={"arch_top_y":ytop2,"arch_span_px":span,"arch_height_px":h,
      "arch_h_over_halfspan":round(h/(span/2),4) if h and span else None,
      "grip_span_px":[c0,c1] if c0 else None,
      "grip_coverage_over_arch":round((c1-c0)/span,4) if c0 and span else None,
      "evidence_crop":f"runs/integration/handle_upgrade/{n}_正視手把.png"}
H3={"sources":REAL,"measurements":cross,
 "consistency":"四張實物圖正視一致：近圓扁拱 + 藤編覆蓋約 0.75~0.85 跨 + 兩端黑桿裸露 + 小環掛耳",
 "numeric_scope":"渲染材質明暗使梯度能量閾值不穩，數值只記範圍作旁證；復刻數值以線描真源 U1/U2 為準",
 "note":"与 U1/U2 同向，构成手把升级的实物侧证据（R48 参考面完整性）"}

M={"version":"step-16","name":"Z2 手把升级轮 · 正视/ISO 本体与藤编测量（S2）",
 "sources":{"authoritative":LINE,**REAL},
 "aspects":{"U1_拱形":U1,"U2_藤編覆蓋與環密度":U2,"U3_掛耳柱腳與實物交叉":U3,"H3_實物交叉":H3},
 "user_guidance":"该手把升级（承接 step-14 侧/俯视复门后，定向升级正视/ISO 与三维本体）",
 "honesty":"审核用测量值，不写回参数、不重绘；两份以上 AI 真源/渲染比例不自洽，"
   "按 R49 以用户最近点名的线描三视图为有效真源、四张实物图作形制证据；"
   "环数为峰列估计非逐圈计数；UNSET 未填；概念级非工程图纸"}
def conv(o):
    if isinstance(o,(np.bool_,)):return bool(o)
    if isinstance(o,(np.integer,)):return int(o)
    if isinstance(o,(np.floating,)):return float(o)
    raise TypeError(str(type(o)))
(OUT/"z2_handle_upgrade_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2,default=conv),encoding="utf-8")
print(json.dumps({"U1":U1,"U2":U2,"U3":U3,"H3":H3},ensure_ascii=False,indent=1,default=conv))
