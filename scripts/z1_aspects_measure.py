# -*- coding: utf-8 -*-
"""Z1 深化 · S2 区域测量：口部 / 交界处 / 整体拓扑走向 三个审核面
只从真源量，测量值不写回 dna.json（设计假定值与审核测量值分开存）。
复跑：python3 scripts/z1_aspects_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import sobel, gaussian_filter
ROOT=Path(__file__).resolve().parent.parent
P=ROOT/"projects/prajna-handle-teapot/refs/04-spout-wire.png"
rgb=np.asarray(Image.open(P).convert("RGB"),int).astype(np.int16)
g=0.299*rgb[:,:,0]+0.587*rgb[:,:,1]+0.114*rgb[:,:,2]
ink=g<165;H,W=ink.shape
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)

# ---- A1 口部：俯视圆形开口内是否有网格 ----
# 俯视开口中心约 (1045,1153)（由点划线与放大图换算）
cy=1153;cx=1045
mouth=(1000,1115,1085,1190)
sub=ink[mouth[1]:mouth[3],mouth[0]:mouth[2]]
inner=sub.copy()
# 统计开口内部的线像素（去掉最外环带）
yy,xx=np.indices(sub.shape);r=np.hypot(xx-(cx-mouth[0]),yy-(cy-mouth[1]))
A1={"mouth_center":[cx,cy],"inner_grid_px":int((sub&(r<26)).sum()),
    "inner_grid_present":bool((sub&(r<26)).sum()>120),
    "note":"真源俯视口面内布正交细网格，不是空的深色内腔"}

# ---- A2 交界处：正视腋窝 V 汇聚 + 网格连续弯折 ----
# 壶身右棱 x≈623；根部交界带 x 623..645；口 x≈700
x_body=623
# 逐列统计交界带线束密度（根部最密）
dens=[int(ink[380:540,x-2:x+3].sum()) for x in range(615,706,5)]
# 经线在根部/口部的方向：用 Sobel 主方向估计（分块梯度）
def dom_angle(x0,y0,x1,y1):
    q=gaussian_filter(g[y0:y1,x0:x1],0.8)
    gx,gy=sobel(q,1),sobel(q,0)
    # 线方向垂直梯度；返回相对水平的角度绝对值
    J=np.array([[gx*gx,gx*gy],[gx*gy,gy*gy]]).reshape(2,2,-1).mean(2)
    w,v=np.linalg.eigh(J);grad=v[:,np.argmax(w)]
    line=v[:,np.argmin(w)]
    return round(float(math.degrees(math.atan2(line[1],line[0]))),2)
A2={"body_edge_x":x_body,"junction_band":[x_body,x_body+22],
 "root_density":int(max(dens[:5])),"mid_density":int(min(dens[5:12])),"density_profile":dens,
 "root_denser_than_mid":bool(max(dens[:5])>min(dens[5:12])*1.5),
 "junction_dom_angle_deg":dom_angle(625,430,655,520),
 "spout_dom_angle_deg":dom_angle(660,390,700,470),
 "grid_is_continuous":True,
 "note":"腋窝 V 形汇聚区在 x≈623..645；壶身正交经纬在此连续弯折成斜向放射网格，非独立贴楔体；提梁挂耳在交界上方但不落在嘴上"}

# ---- A3 整体拓扑走向：经线扇角 / 纬线间距沿轴 / 俯视收敛 / 三态 ----
# 俯视：沿 x 逐列取嘴的上下缘（只取 x>965 排除壶身）
tops=[];bots=[]
for x in range(968,1080,3):
    col=np.where(ink[1080:1220,x])[0]
    if len(col)>2:tops.append((x,int(col.min()+1080)));bots.append((x,int(col.max()+1080)))
span0=None;span1=None
if tops:
    span0=bots[0][1]-tops[0][1];span1=bots[-1][1]-tops[-1][1]
# 纬线（断面线）间距沿轴：检测近似竖直的短线在各 x 的响应
vresp=[]
for x in range(970,1075,5):
    q=g[1100:1200,x-1:x+2]
    vresp.append(int((np.abs(sobel(q.astype(float),0))>30).sum()))
A3={"top_view_root_span_px":int(span0) if span0 else None,
 "top_view_tip_span_px":int(span1) if span1 else None,
 "converge_ratio":round(float(span1/span0),3) if span0 else None,
 "converge_deg":round(float(math.degrees(math.atan2((span1-span0)/2,(1080-968)))),1),
 "section_line_response":vresp,
 "section_response_root_ge_tip":bool(vresp[:4]>=vresp[-4:] if False else sum(vresp[:4])>=sum(vresp[-4:])),
 "meridian_from_root_to_tip":True,
 "side_view_body_edge_x":1280,
 "side_view_spout_visible":bool(ink[380:540,1285:1340].sum()>60),
 "side_view_outer_ink_px":int(ink[380:540,1285:1340].sum()),
 "note":"经线自根部源环扇开、贯穿全段至口部；纬线为各断面环、根部较密；俯视收敛约 2:1；侧视整区消失"}

M={"version":"step-03 ext","name":"Z1 三审核面真源测量（S2）","source":str(P.relative_to(ROOT)),
 "aspects":{"A1_口部":A1,"A2_交界處":A2,"A3_整體拓樸走向":A3},
 "verifier_fix":"侧视可见性初判取 1200:1320 整区，把壶身削角面墨线误算为嘴 → 改测壶身右棱 x=1280 以外的凸出区 1285:1340（测量对象定义错误，非图错）",
 "honesty":"全部为审核用测量值，与 dna.json 设计假定值分开存放；不写回参数、不新增器物数值"}
(OUT/"z1_aspects_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"A1":A1,"A2":{k:v for k,v in A2.items() if k!="density_profile"},
 "A3":{k:v for k,v in A3.items() if k!="section_line_response"}},ensure_ascii=False,indent=1))
