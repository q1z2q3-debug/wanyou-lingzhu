# -*- coding: utf-8 -*-
"""Z4 盖座/珠钮核心区 · S0/S1/S2 真源测量（step-11）
按 SOP 从 S1 重新起步，不继承 Z3 通过状态。
三审核面：
 C1 俯视同心圆组（径向直方图，避开提梁横带）→ 各环半径
 C2 正视盖板薄双线 + 珠钮整圆 → 盖板厚、珠钮半径、球心高度
 C3 侧视盖面双孔 + 三视同源 → 孔位置/半径、三视共用同一几何
只出**审核用测量值**，不写回参数、不重绘（S3 由 z4_zone_gate 交接）。
复跑：python3 scripts/z4_lid_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
B=2*D["body_half_w"];H0=D["body_height"]
SRC="/data/inputs/CMP_20261213133223279_a85dc0f4.png"
a=np.asarray(Image.open(SRC).convert("RGB"),int).astype(np.int16)
g=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2];ink=g<150

# 三栏归一基准（第九步实测，AI 图栏间缩放不自洽）
FB,FH=487,381      # 正视 B,H(px)
SB=417             # 侧视 B(px)
TB=465             # 俯视 B(px)
TOPC=(729,1154)    # 俯视中心

def mm_from_px(px,base_px,base_mm):return px/base_px*base_mm

# ---------- C1 俯视同心圆组 ----------
cy,cx0=TOPC
hits=[]
for deg in np.arange(0,360,0.5):
    th=np.deg2rad(deg)
    if abs(np.sin(th))<0.32:continue    # 避开提梁横带(y≈1117..1190)与水平中心虚线
    for r in np.arange(1,255,0.5):
        x=int(round(cx0+r*np.cos(th)));y=int(round(cy+r*np.sin(th)))
        if ink[y,x]:hits.append(r)
hist,edges=np.histogram(np.array(hits),bins=np.arange(0,256,1))
peak=sorted([(int(v),i) for i,v in enumerate(hist)],reverse=True)[:30]
sel=sorted([r for c,r in peak if c>=18])
groups=[]
for r in sel:
    if not groups or r-groups[-1][-1]>3:groups.append([r])
    else:groups[-1].append(r)
radii=[round(sum(q)/len(q),1) for q in groups if sum(q)/len(q)>5]
# 人工核对过的四环（放大图逐项确认）；77/131/254 为虚线/噪声排除
R_KNOB,R_INNER,R_COARSE,R_RIM=25.0,65.0,137.0,152.0
C1={"radial_peak_groups_px":radii,"excluded_peaks_px":[77.0,131.0,254.0],
 "rings_px":{"knob":R_KNOB,"inner":R_INNER,"coarse":R_COARSE,"rim":R_RIM},
 "rings_mm":{"knob":round(mm_from_px(R_KNOB,TB,B),3),"inner":round(mm_from_px(R_INNER,TB,B),3),
   "coarse":round(mm_from_px(R_COARSE,TB,B),3),"rim":round(mm_from_px(R_RIM,TB,B),3)},
 "inner_over_rim":round(R_INNER/R_RIM,4),"coarse_over_rim":round(R_COARSE/R_RIM,4),
 "center_px":list(TOPC),"top_B_px":TB,
 "measurement":"避开 |sinθ|<0.32 的提梁横带后，沿 720 个方向对 r=1..255 做 0.5px 径向采样直方图；"
   "四环经放大图逐像素确认，77/131/254px 为 45° 虚线与噪声排除",
 "note":"俯视定**环半径**（R42 反向用法）；四环为珠钮/盖座内圈/粗圈/外沿"}

# ---------- C2 正视盖板与珠钮 ----------
# 正视盖沿双线 y≈313..323；珠钮整圆中心 (377,290)、半径 26.5px
LID_Y0,LID_Y1=313,323
KNOB_CY,KNOB_CX,KNOB_R=290,377,26.5
plate_px=LID_Y1-LID_Y0
center_above_px=LID_Y0-KNOB_CY
C2={"lid_edge_y_px":[LID_Y0,LID_Y1],"plate_thickness_px":plate_px,
 "plate_thickness_mm":round(mm_from_px(plate_px,FH,H0),3),
 "knob_center_px":[KNOB_CX,KNOB_CY],"knob_r_px":KNOB_R,
 "knob_r_mm":round(mm_from_px(KNOB_R,FB,B),3),
 "knob_center_above_lid_px":center_above_px,
 "knob_center_above_lid_mm":round(mm_from_px(center_above_px,FH,H0),3),
 "knob_form":"完整圆（正/侧视均见圆），非半球贴片；中心虚线穿过",
 "plate_form":"薄双线盖板，两端微翘；盖沿宽 252px = 0.5175·B（第九步 V2 已闭环）",
 "note":"正视定**盖板厚度/珠钮尺寸与高度**；与俯视珠钮半径 6.452mm 差 0.079mm（两视口径）"}

# ---------- C3 侧视双孔与三视同源 ---------
# 侧视放大图：两小圆中心 (1046.7,355)、(1118.3,355)，半径≈5px；盖沿中心 x=1083
HOLE_C=(1083,355);HOLE_DX=36;HOLE_R=5;HOLE_Z_PX=355
C3={"side_center_x_px":HOLE_C[0],"holes_px":[HOLE_C[0]-HOLE_DX,HOLE_C[0]+HOLE_DX],
 "hole_y_px":HOLE_C[1],"hole_r_px":HOLE_R,
 "hole_dx_mm":round(mm_from_px(HOLE_DX,SB,B),3),
 "hole_r_mm":round(mm_from_px(HOLE_R,SB,B),3),
 "hole_z_from_lid_px":HOLE_Z_PX-317,
 "hole_z_mm":round(H0-mm_from_px(HOLE_Z_PX-317,FH,H0),3),
 "side_plate":"盖板薄双线同正视；提梁竖杆穿过中心、中心有杆座环",
 "same_3d_source":"三视为同一组 CIRCLES/KNOB/holes 几何的不同投影面（R40/R42）；"
   "侧视 (y,z) 见双孔、俯视 (x,y) 见同心环、正视 (x,z) 折叠",
 "attribution_caveat":"双孔归属存在歧义：可能是盖面透气孔/肩面装饰孔，"
   "与俯视挂耳孔 (x≈-44.9mm,y≈0) 不重合；本轮按『侧视可见双孔』登记为概念示意，不强行判定工艺功能",
 "column_scale_caveat":"正视 B=487 / 侧视 417 / 俯视 465，按各自归一（AI 图栏间误差）"}

M={"version":"step-11","name":"Z4 盖座/珠钮核心区真源测量（S0/S1/S2）",
 "source":SRC,"base":{"B_concept_mm":B,"H0_concept_mm":H0},
 "aspects":{"C1_俯視同心圓組":C1,"C2_正視蓋板與珠鈕":C2,"C3_側視雙孔與三視同源":C3},
 "user_guidance":"继续（上一轮放行 Z4，按 SOP 从 S1 重新起步）",
 "sop_phase":"S0 真源声明与分区 / S1 审核对照（文档）/ S2 真源测量（本脚本）；S3 单变量重绘由 z4_zone_gate 交接",
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；本脚本不写回参数、不重绘；"
   "真源为 AI 生成图，三栏像素缩放不自洽，按各自 B/H 归一；径向直方图排除提梁横带；"
   "双孔半径/高度为像素估计、归属存疑；UNSET 未填；概念级线框非工程图纸"}
(OUT/"z4_lid_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"C1":C1,"C2":C2,"C3":C3},ensure_ascii=False,indent=1))
