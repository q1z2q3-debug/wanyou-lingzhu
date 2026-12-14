# -*- coding: utf-8 -*-
"""自在烧壶 第二步门：三视真源 → 适量三维图 的可证伪验收
复跑：python3 scripts/prajna_step02_gate.py
口径：三张 SVG 真矢量 + 四相机同源 + 提梁三态/手性/三视等高逐项命中；不新增数值。
"""
import json, sys, math, re
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import sobel, gaussian_filter
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"projects/prajna-handle-teapot/model/step02"
M=json.loads((ROOT/"runs/wireframe/prajna_step02.json").read_text(encoding="utf-8"))
RC=json.loads((ROOT/"runs/reverse_check.json").read_text(encoding="utf-8"))
D=G.D;C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

# 1 适量：恰好 3 张，不铺开渲染/材质/工程图
svgs=sorted(OUT.glob("*.svg"));pngs=sorted(OUT.glob("*.png"))
add("适量_恰好3张",len(svgs)==3 and len(pngs)==3,svg=len(svgs),png=len(pngs),
    note="3 视 → 3 相位：线描轴测 / 拓扑线框 / 互证收口；不铺开渲染、材质、工程图（防膨胀）")
# 2 真矢量：无位图标签、元素数、白名单配色、viewBox 一致
elems=[];pals=set();vbs=set();hasimg=False
for p in svgs:
    s=p.read_text(encoding="utf-8")
    hasimg|="<image" in s
    elems.append(s.count("<polyline")+s.count("<line")+s.count("<circle")+s.count("<rect")+s.count("<text"))
    pals|=set(re.findall(r'(?:stroke|fill)="(#[0-9a-fA-F]{6})"',s))
    vbs.add(re.findall(r'viewBox="([^"]+)"',s)[0])
allowed={G.INK,G.CYAN,G.SAND,G.RED,G.GOLD,G.PAPER}
add("SVG真矢量",not hasimg and min(elems)>=60 and len(vbs)==1,palette=sorted(pals),
    elements=elems,viewBox=list(vbs)[0],note="配色沿用两份二维真源 SVG 实测色值")
one=Image.open(svgs[0].with_suffix(".png")).size
add("PNG与SVG同源",all(Image.open(p).size==one for p in pngs),size=list(one),count=len(pngs))
# 3 四相机同源
add("四相机同源几何",set(M["camera"].keys())=={"front","side","top","iso"}
    and abs(np.linalg.norm(np.array(M["camera"]["iso"]))-1)<1e-3,
    cameras=M["camera"],note="同一 dna.json 几何 + 统一正交投影族")
# 4 三视等高 / 左右对齐 / 前后对齐（由投影点直接反算）
P=[]
for ring in G.RINGS:P.append(ring)
P=np.concatenate(P+[G.HANDLE,np.array([q["c"] for q in G.SPOUT]),G.CIRCLES[0],np.array(G.KNOB[0])])
def span(view,ax=0):
    q=G.proj(P,G.VIEWS[view]);return float(q[:,ax].max()-q[:,ax].min()),float(q[:,1].max()-q[:,1].min())
fw,fh=span("front");sw,sh=span("side");tw,th=span("top")
add("三视等高",abs(fh-sh)<1e-6,front_h=round(fh,4),side_h=round(sh,4))
add("正视俯视X对齐",abs(fw-tw)<1e-6,front_w=round(fw,4),top_w=round(tw,4))
add("侧视俯视Y对齐",abs(sw-th)<1e-6,side_w=round(sw,4),top_d=round(th,4))
# 5 提梁三态：同一根提梁在正视=拱环、侧视=竖杆、俯视=横带
H=G.HANDLE
def hs(view):
    q=G.proj(H,G.VIEWS[view]);return float(q[:,0].max()-q[:,0].min()),float(q[:,1].max()-q[:,1].min())
hf=hs("front")[0];hside=hs("side")[0];htop=hs("top")[0]
# 判据定义修正（R27 家族）：提梁中心线位于 Y0 平面，侧视（视线 +X）中心线投影恒为零宽；
# 但「竖杆」是**部件**而非中心线，真实可见宽度须计入管半径 2·handle_tube_r。几何层未改、阈值未降。
side_bar=hside+2*G.D["handle_tube_r"]
ratio=side_bar/hf
add("提梁三态",hf>2*G.D["handle_span_half"]*0.9 and htop>2*G.D["handle_span_half"]*0.9
    and 0.05<ratio<0.20,front_arc_w=round(hf,3),side_bar_w=round(side_bar,3),
    top_band_w=round(htop,3),side_front_ratio=round(ratio,4),
    side_centerline_w=round(hside,3),tube_diameter=2*G.D["handle_tube_r"],
    note="正视拱环 ≈2·span；侧视竖杆 = 中心线零宽 + 管径；俯视横带 ≈2·span（handle-projection 口径）")
# 6 手性：+X 楔嘴在正视/俯视屏幕右侧，且轴测镜像版结构相关更低
spx=G.proj([G.SPOUT[-1]["c"]],G.VIEWS["front"])[0][0]
body=P[:,0].max(),P[:,0].min()
add("嘴在+X手性",spx>0 and G.D["handedness"].startswith("spout = +X"),
    spout_screen_x=round(float(spx),2),handedness=G.D["handedness"])
iso=OUT/"01_三維軸測_線描矢量.png"
g=gaussian_filter(np.asarray(Image.open(iso).convert("L"),float),0.8)
grad=np.hypot(sobel(g,0),sobel(g,1));grad/=grad.max()+1e-9
r=float(np.corrcoef(grad.ravel(),np.fliplr(grad).ravel())[0,1])
add("轴测无镜像自对称",r<0.45,mirror_self_corr=round(r,4),note="轴测图与水平镜像版相关低 → 手性可辨")
# 7 拓扑层密度与放射线
add("拓扑层密度达标",M["geometry"]["spout_fan_lines"]>=G.D["radial_fan_count"]+len(G.SPOUT)
    and M["geometry"]["body_sections"]>=20 and M["geometry"]["grip_rings"]==G.D["grip_rings"],
    geometry=M["geometry"],note="24 经线 + 8 断面纬线 + 72×26 壶身经纬 + 8 圈藤编（Nyquist 纪律）")
# 8 数值同源、不新增
add("数值仅来自dna",M["honesty"].find("未新增")>=0 and G.A["shrink_ratio"] is None,
    source=["dna.json","assumptions.json"],UNSET_shrink=G.A["shrink_ratio"],
    note="脚本不硬编码器物尺寸；视图参数（相机/比例）不算器物数值")
# 9 与既有网格反算门不冲突（同为 spout_handle 类）
rc=RC["cases"]["prajna_spout_handle"]
add("与反算门同类一致",rc["all_pass"] and "spout_handle"==rc["symmetry"]
    and rc["checks"]["three_view_equal_height"]["pass"],
    reverse_gate=f"{rc['passed']}/{rc['total']}",symmetry=rc["symmetry"],
    note="第二步图与 v2.2.0 网格反算门同属 spout_handle 对称类，三视等高口径一致")
# 10 第一步门仍全绿（升维不改真源）
F=json.loads((ROOT/"runs/wireframe/prajna_fit_100.json").read_text(encoding="utf-8"))
add("第一步真源未动",F["all_pass"] and F["fit_percent"]==100,
    step01=f"{F['passed']}/{F['total']}",fit_percent=F["fit_percent"])
N=sum(1 for v in C.values() if v["pass"]);T=len(C)
R={"version":"step-02","name":"自在烧壶 三视→三维 适配门",
 "truth":M["truth"],"outputs":[p.name for p in svgs],"count":len(svgs),
 "checks":C,"passed":N,"total":T,"all_pass":N==T,"pass_percent":round(100*N/T,2),
 "metrics":{"front_w":round(fw,2),"side_w":round(sw,2),"top_w":round(tw,2),
   "three_view_h":[round(fh,2),round(sh,2)],"handle_states":{"front":round(hf,2),
   "side":round(side_bar,2),"top":round(htop,2)},"mirror_self_corr":round(r,4)},
 "verifier_fix":"提梁三态侧视项初测中心线零宽 → 判据定义错误（部件含管径）；改计入 2·handle_tube_r，几何层与阈值均未改",
 "honesty":"概念级线框非工程图纸；3 张为适量不铺开；数值全部同源未新增；UNSET 未填；不宣称与任一网格逐面相同"}
(ROOT/"runs/wireframe/prajna_step02_gate.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{N}/{T}","percent":R["pass_percent"],
 "failed":[k for k,v in C.items() if not v["pass"]],"metrics":R["metrics"]},ensure_ascii=False,indent=1))
