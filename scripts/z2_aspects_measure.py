# -*- coding: utf-8 -*-
"""Z2 提梁核心区 · S2 区域测量（审核面 B1 拱型三态 / B2 藤编握段 / B3 挂耳）
只从真源量；测量值为审核用，与 dna.json 设计假定值分开存放，不写回参数。
复跑：python3 scripts/z2_aspects_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import sobel, gaussian_filter
ROOT=Path(__file__).resolve().parent.parent
P=ROOT/"projects/prajna-handle-teapot/refs/01-wire.png"
rgb=np.asarray(Image.open(P).convert("RGB"),int).astype(np.int16)
g=0.299*rgb[:,:,0]+0.587*rgb[:,:,1]+0.114*rgb[:,:,2];ink=g<165
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
B=2*D["body_half_w"];H0=D["body_height"]

def peaks(v,min_gap=3,thr=0.35):
    v=np.asarray(v,float);m=v.max();o=[]
    for i in np.argsort(v)[::-1]:
        if v[i]<m*thr:break
        if all(abs(int(i)-j)>min_gap for j in o):o.append(int(i))
    return sorted(o)
def period(v):
    v=np.asarray(v,float)-np.mean(v);n=len(v)
    ac=[float(np.dot(v[:n-k],v[k:])) for k in range(2,min(60,n//2))]
    return int(np.argmax(ac)+2)

# ---- B1 拱型与三态 ----
# 正视：提梁拱端点约 x=153 / 618（第一步实测身棱），拱顶 y≈100
front_span=618-153
# 拱顶 y：逐列取最上墨线，但要求该列有 >=3 连续墨线像素（排除 x≈386 的单列中心虚线）
col=[]
for x in range(300,480):   # 只取拱顶段，避开题头横线（y≈22）与中心虚线（x≈386）
    if abs(x-386)<6: continue
    c=np.where(ink[40:200,x])[0]
    if len(c):
        runs=np.split(c,np.where(np.diff(c)>1)[0]+1)
        if max(len(r) for r in runs)>=3:col.append(int(c.min()+40))
top_y=int(np.median(col)) if col else None
arc_rise=int(693-top_y) if top_y else None    # 693 为壶底/盖沿基准行
side_bar_px=None
# 侧视竖杆：在 x 1035..1100 找墨线水平跨度（去挂耳区）
sb=ink[200:700,1030:1110];yy,xx=np.where(sb)
side_bar_px=int(xx.max()-xx.min()) if len(xx) else None
# 俯视横带：y 1080..1180 的墨线水平跨度
tb=ink[1080:1200,450:1010];yy2,xx2=np.where(tb)
top_band_px=int(xx2.max()-xx2.min()) if len(xx2) else None
B1={"front_arch_span_px":front_span,"arch_crown_y":top_y,"arch_rise_px":arc_rise,
 "front_span_over_body":round(front_span/(618-153),4),
 "side_bar_px":side_bar_px,"top_band_px":top_band_px,
 "three_state_ratio":round(float(side_bar_px/front_span),4) if side_bar_px else None,
 "note":"正視拱環 / 側視豎桿 / 俯視橫帶；第二步已達 100/10/100，本項僅作基準不重改"}

# ---- B2 藤编握段：密集环纹数与覆盖弧段 ----
# 正视拱顶带 y≈55..135，沿 x 统计墨线列密度 → 周期 = 环间距
band=ink[50:140,200:580]
prof=band.sum(0).astype(float)
pk=peaks(prof,min_gap=4,thr=0.30)
per=period(prof)
ring_count=int(len(pk))
# 环纹覆盖的 x 范围（密度显著高于两端的连续段）
active=np.where(prof>prof.max()*0.30)[0]
x0,x1=(int(active.min()+200),int(active.max()+200)) if len(active) else (None,None)
cover=(x1-x0)/front_span if x0 else None
# 侧视叠环（顶部横向环纹）
sb2=ink[40:220,1035:1100]
profv=sb2.sum(1).astype(float);pkv=peaks(profv,min_gap=3,thr=0.30)
# 俯视横带环纹（沿 x）
tb2=ink[1085:1175,500:960]
proft=tb2.sum(0).astype(float);pkt=peaks(proft,min_gap=4,thr=0.30)
B2={"front_ring_peaks":ring_count,"front_ring_period_px":per,
 "front_grip_x_range_px":[x0,x1],"front_grip_cover_over_span":round(float(cover),3) if cover else None,
 "side_stack_peaks":len(pkv),"top_band_ring_peaks":len(pkt),
 "ours_3d_grip_rings":D["grip_rings"],"ours_vector_arc":[D["grip_arc_t0"],D["grip_arc_t1"]],
 "ours_vector_arc_fraction":round(D["grip_arc_t1"]-D["grip_arc_t0"],3),
 "gap":"真源為密集環紋覆蓋大段拱頂；3D 網格 grip_rings=8 受 Nyquist 採樣限制，"
       "矢量線描層不應被網路步長綁住（表現層與幾何層分工）",
 "note":"正視/側視/俯視三態中藤編均為密集環紋；非 8 圈、非僅中間 30% 弧段"}

# ---- B3 挂耳：水滴形 + 竖向柱脚 ----
# 左挂耳区（原图）：x 150..215, y 290..430
lug=ink[285:440,145:220];yy3,xx3=np.where(lug)
bbox=(int(xx3.min()+145),int(yy3.min()+285),int(xx3.max()+145),int(yy3.max()+285)) if len(xx3) else None
wh=round((bbox[2]-bbox[0])/(bbox[3]-bbox[1]),3) if bbox else None
# 尖端：取每列最上墨线，看是否随 x 先升后降（叶形尖头在中部）
toprow=[]
for x in range(bbox[0],bbox[2]+1) if bbox else []:
    c=np.where(ink[285:440,x])[0]
    if len(c):toprow.append(int(c.min()+285))
leaf=bool(toprow and min(toprow)<np.mean(toprow)-8)
# 柱脚：挂耳下部（y 365..439, x 165..200）的竖向线响应
stemzone=ink[365:439,165:200].astype(float)
stem_resp=float(np.abs(sobel(gaussian_filter(stemzone,0.6),1)).sum())
stem=bool(stem_resp>300)
# 俯视两端卷曲：x 470..530 / 920..980, y 1080..1200
curl=ink[1070:1210,460:540].sum()+ink[1070:1210,920:1000].sum()
B3={"left_lug_bbox":bbox,"lug_width_over_height":wh,"leaf_tip_present":leaf,
 "vertical_stem_present":stem,"stem_vertical_response":round(stem_resp,1),"top_view_curl_ink_px":int(curl),
 "ours_lug":"圓環 + 無柱腳（lug_lines）",
 "note":"真源為水滴/葉形環 + 豎向柱腳，正視可見、俯視呈兩端卷曲、側視重合為半圓"}

M={"version":"step-05","name":"Z2 提梁三审核面真源测量（S2）",
 "source":str(P.relative_to(ROOT)),"base":{"B":B,"H0":H0},
 "aspects":{"B1_拱型與三態":B1,"B2_藤編握段":B2,"B3_掛耳":B3},
 "verifier_fix":["B1 拱顶 y 初取 x380:392 区间，把中心虚线（x≈386，自 y=20 起）误判为提梁轮廓 → 改逐列要求 ≥3 连续墨线像素以排除单列虚线",
   "B3 柱脚初判取整区下半墨线总量 → 改测叶形下部 x165..200 的竖向线响应；均为测量对象定义错误，非图错"],
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；不写回参数、不新增器物尺寸；"
   "真源为 AI 生成线框图，环纹数按列密度峰检测，属估计值；"
   "B1 拱顶 y 二次修正：y≈22 为题头横线，改限定拱顶段 x300..480、y≥40 并取中位数"}
(OUT/"z2_aspects_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"B1":B1,"B2":{k:v for k,v in B2.items() if k!="gap"},"B3":B3},ensure_ascii=False,indent=1))
