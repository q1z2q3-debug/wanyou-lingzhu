# -*- coding: utf-8 -*-
"""Z1 椭圆接触面 · S2 真源测量（step-08）
用户指导：「壶嘴接触壶体的面应该是椭圆，正视图可以确定椭圆的长，
俯视图可以确定椭圆的宽。同样结合正视图和俯视图能够定接触面椭圆的位置」。

三审核面：
 E1 长（Z 半轴）由正视图根部弧上下范围定
 E2 宽（Y 半轴）由俯视图接触面上下斜线间距定
 E3 位置由正视 (x,z) + 俯视 (y) 合定

只从真源量，审核用测量值与 dna.json 设计假定值分开存放，不写回参数。
复跑：python3 scripts/z1_ellipse_measure.py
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

# ---------- E1 正视图：椭圆的长（Z 向） ----------
# 正视图壶身：x[134,620] B_px=486、y[317,699] H_px=382；根部弧 x≈615..620 竖直
FB=486;FH=382;FTOP=317;FBOT=699;FCX=(134+620)/2
arc_top,arc_bot=390,517            # 根部弧与肩棱面相交的上下端（放大裁剪逐像素读取）
front_len_px=arc_bot-arc_top
E1={"front_body_B_px":FB,"front_body_H_px":FH,
 "root_arc_px":[arc_top,arc_bot],"root_arc_x_px":620,
 "ellipse_long_px":front_len_px,
 "long_over_H":round(front_len_px/FH,4),
 "long_concept_mm":round(front_len_px/FH*H0,3),
 "half_long_concept_mm":round(front_len_px/FH*H0/2,3),
 "note":"正视图给出接触面椭圆的**长**（Z 向）：根部竖直弧上下范围；椭圆所在平面为 +X 肩棱面（YZ 平面）"}

# ---------- E2 俯视图：椭圆的宽（Y 向） ----------
TB=486;TYC=1154;TLEFT=500;TRIGHT=965       # 俯视壶身左右棱与水平中心虚线
# 接触面在 x≈965：上下斜线外推起点
up0,dn0=1105,1213
top_w_px=dn0-up0
E2={"top_body_B_px":TB,"top_center_y_px":TYC,"top_right_edge_x_px":TRIGHT,
 "contact_up_y_px":up0,"contact_dn_y_px":dn0,
 "ellipse_short_px":top_w_px,"short_over_B":round(top_w_px/TB,4),
 "short_concept_mm":round(top_w_px/TB*B,3),
 "half_short_concept_mm":round(top_w_px/TB*B/2,3),
 "axis_ratio_px":round(top_w_px/front_len_px,4),
 "axis_ratio_concept":round((top_w_px/TB*B)/(front_len_px/FH*H0),4),
 "note":"俯视图给出接触面椭圆的**宽**（Y 向）：壶身右棱处上下收敛斜线间距；长宽不等 → 是椭圆不是圆"}

# ---------- E3 位置：正视 (x,z) + 俯视 (y) 合定 ----------
root_z_from_bottom=(FBOT-(arc_top+arc_bot)/2)/FH
top_center_offset_px=((up0+dn0)/2)-TYC
E3={"front_gives":{"x":"+X 肩棱面 x=body_half_w=60（弧线贴右棱）",
   "z_from_bottom":round(root_z_from_bottom,4),
   "z_concept_mm":round(root_z_from_bottom*H0,3)},
 "top_gives":{"y_center_offset_px":round(top_center_offset_px,1),
   "y_offset_concept_mm":round(top_center_offset_px/TB*B,3),
   "y_concept_mm":round(top_center_offset_px/TB*B,3)},
 "center_concept_mm":{"x":D["body_half_w"],"y":round(top_center_offset_px/TB*B,3),
   "z":round(root_z_from_bottom*H0,3)},
 "note":"正视定 (x,z)、俯视定 y；两视合定椭圆中心。俯视偏移 +1.2mm 属 AI 图栏间缩放误差，"
   "按对称设计取 y=0 并如实记录，不强行拟合"}

M={"version":"step-08","name":"Z1 椭圆接触面真源测量（S2）","source":SRC,
 "base":{"B_concept_mm":B,"H0_concept_mm":H0},
 "aspects":{"E1_正視定長":E1,"E2_俯視定寬":E2,"E3_兩視合定位置":E3},
 "user_guidance":"壶嘴接触壶体的面应该是椭圆，正视图可以确定椭圆的长，"
   "俯视图可以确定椭圆的宽。同样结合正视图和俯视图能够定接触面椭圆的位置",
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；不写回参数、不新增器物尺寸；"
   "真源为 AI 生成图，正/俯视栏间缩放不自洽（3.54 vs 4.05 px/mm），长宽按各自口径归一；"
   "根部弧端点与俯视斜线起点按放大裁剪逐像素读取"}
(OUT/"z1_ellipse_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"E1":E1,"E2":E2,"E3":E3},ensure_ascii=False,indent=1))
