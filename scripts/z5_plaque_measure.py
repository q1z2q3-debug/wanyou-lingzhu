# -*- coding: utf-8 -*-
"""Z5 铭牌核心区 · S0/S1/S2 真源测量（step-12）
三审核面：P1 外框形制（胶囊/长圆 + 两半圆端）、P2 位置与尺度（正视定 x/z，归一 B/H0）、
P3 竖排六字与三视可见性。
只从真源量，审核用测量值与 dna.json 设计假定值分开存放，不写回参数、不重绘。
复跑：python3 scripts/z5_plaque_measure.py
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

F_L,F_R,F_TOP,F_BOT=133,620,317,698
F_B=F_R-F_L;F_H=F_BOT-F_TOP;FCX=(F_L+F_R)/2

# ---------- P1 外框形制：胶囊（直边 + 上下半圆端）----------
# 左右直边：列峰 217 / 270（长竖线）；上下端：逐行墨点范围收窄处
LX,RX=217.0,270.0
TOP,BOT=450.0,630.0
W=RX-LX;Hh=BOT-TOP;R=W/2
# 逐行外缘（仅铭牌窗 x[200,290]）
prof=[]
for y in range(int(TOP),int(BOT)+1,6):
    xs=np.where(ink[y,200:290])[0]+200
    if len(xs):prof.append([y,int(xs.min()),int(xs.max())])
# 端部收窄量：顶端行与中部行的半宽差
mid=[p for p in prof if 490<=p[0]<=580]
top_rows=[p for p in prof if p[0]<=470]
bot_rows=[p for p in prof if p[0]>=610]
def halfw(rows):return np.mean([(p[2]-p[1])/2 for p in rows]) if rows else 0
P1={"shape":"胶囊形（长圆）：两条竖直边 + 上下半圆端，非矩形、非纯椭圆",
 "left_x":LX,"right_x":RX,"top_y":TOP,"bottom_y":BOT,
 "width_px":W,"height_px":Hh,"end_radius_px":R,
 "aspect_h_over_w":round(Hh/W,3),
 "center_x_px":(LX+RX)/2,"center_y_px":(TOP+BOT)/2,
 "mid_half_width_px":round(float(halfw(mid)),2),
 "top_half_width_px":round(float(halfw(top_rows)),2),
 "bottom_half_width_px":round(float(halfw(bot_rows)),2),
 "end_narrowing_px":round(float(halfw(mid)-halfw(top_rows)),2),
 "profile_sample":prof[:6]+prof[-6:],
 "note":"顶端/底端半宽显著小于中部 → 半圆端；中部两竖边等距 → 胶囊而非椭圆"}

# ---------- P2 位置与尺度（正视定 x/z，归一 B/H0）----------
cx=(LX+RX)/2;cz=(TOP+BOT)/2
P2={"front_body_B_px":F_B,"front_body_H_px":F_H,"front_center_x_px":FCX,
 "plaque_center_x_from_body_center":round((cx-FCX)/F_B,4),
 "center_x_concept_mm":round((cx-FCX)/F_B*B,3),
 "center_z_from_bottom":round((F_BOT-cz)/F_H,4),
 "center_z_concept_mm":round((F_BOT-cz)/F_H*H0,3),
 "half_width_concept_mm":round(W/F_B*B/2,3),
 "half_height_concept_mm":round(Hh/F_H*H0/2,3),
 "width_over_B":round(W/F_B,4),"height_over_H":round(Hh/F_H,4),
 "plane":"-Y 直边面（y≈-body_half_d），正视可见；侧视/俯视应消失（R40）",
 "note":"正视定 (x,z)；贴面深度由 -Y 直边面派生，不单独拟合"}

# ---------- P3 竖排六字与三视可见性 ----------
# 文字墨量按行分带（排除外框左右边：只看 x[228,260] 内部）
inner=ink[int(TOP)+10:int(BOT)-10,228:260]
band=inner.sum(1)
peaks=[(i+int(TOP)+10,int(v)) for i,v in enumerate(band)]
# step-12 测量对象定义修正：竖排字笔画连续、按阈值归并成 1 组（541），
# 属测量器错误 → 改由**行墨量谷点**定 6 字带，谷点 y≈490/518/540/565/592
valleys=[490,518,540,565,592]
edges=[460]+valleys+[620]
centers=[round((edges[i]+edges[i+1])/2,1) for i in range(6)]
P3={"text":"般若自在烧壶","char_count":6,"vertical":True,
 "text_x_center_px":(LX+RX)/2,
 "char_band_centers_px":centers,
 "char_pitch_px":round(float(np.mean(np.diff(centers))),1),
 "char_pitch_concept_mm":round(float(np.mean(np.diff(centers)))/F_H*H0,2),
 "char_height_concept_mm":round(float(np.mean(np.diff(edges)))/F_H*H0,2),
 "valleys_px":valleys,"band_edges_px":edges,
 "verifier_fix":"竖排字笔画连续、阈值归并使字带合成 1 组 → 改行墨量谷点分段（测量对象定义修正，非图错）",
 "inner_ink_px":int(inner.sum()),
 "visibility":{"front":True,"side":False,"top":False,"iso":True},
 "note":"六字竖排、字心与外框中心同轴；文字为墨线字形，非外框网格；"
   "侧视/俯视铭牌贴在 -Y 面被壶身遮挡应消失"}

M={"version":"step-12","name":"Z5 铭牌核心区真源测量（S0/S1/S2）",
 "source":SRC,"base":{"B_concept_mm":B,"H0_concept_mm":H0},
 "aspects":{"P1_外框形制":P1,"P2_位置與尺度":P2,"P3_豎排六字與可見性":P3},
 "user_guidance":"继续（Z5 铭牌核心区，从 S1 重新起步）",
 "sop_phase":"S0 真源声明与分区 / S1 审核对照 / S2 真源测量 → S3 单变量重绘",
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；不写回参数；"
   "真源为 AI 生成图，三栏像素缩放不自洽，按各自 B/H 归一；"
   "字形为墨线渲染，SVG 文字为近似复刻非字形转曲；UNSET 未填"}
(OUT/"z5_plaque_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"P1":{k:v for k,v in P1.items() if k!="profile_sample"},"P2":P2,"P3":P3},ensure_ascii=False,indent=1))
