# -*- coding: utf-8 -*-
"""step-17 整合审核第四轮 · 新有效真源（拱門方形鑄鐵壺 三視圖）测量（S2）
用户：「手把和壶耳朵参考这个，壶身也参考这个。注意，长宽以俯视图为准，高没问题」+
      「壶嘴也要参考，你画的要升级」。
按 R49：最近点名的两张新三视图为当前有效真源（标注版带尺寸线、纯净版带完整线框），
此前各版降历史旁证。青色线框掩膜测量，不写回参数、不重绘。
复跑：python3 scripts/step17_new_truth_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/integration";OUT.mkdir(parents=True,exist_ok=True)
P_CLEAN="/data/inputs/CMP_20261214235345563_7cd7ce25.png"
P_DIM="/data/inputs/CMP_20261214235741410_b272cb34.png"
def cyan(p):
    a=np.asarray(Image.open(p).convert("RGB"),int).astype(np.int16)
    # 青线：G/B 显著高于 R，且有一定亮度
    m=(a[:,:,1]>a[:,:,0]+18)&(a[:,:,2]>a[:,:,0]+28)&(a[:,:,2]>70)
    return m,a
C,A=cyan(P_CLEAN);DM,DA=cyan(P_DIM)
def bbox(m,x0,y0,x1,y1,minpix=3):
    s=m[y0:y1,x0:x1]
    ys,xs=np.where(s)
    if len(xs)<minpix:return None
    return [int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+x0),int(ys.max()+y0),int(len(xs))]
def colprof(m,x0,x1,y0,y1,axis=0):
    s=m[y0:y1,x0:x1].astype(float)
    return s.sum(axis=axis)

# ---------- T1 俯视：长宽唯一口径 ----------
# 壶身八棱外轮廓（俯视图整体约 x[960,1380] y[560,990]）
top_body=bbox(C,940,540,1390,1010)
# 同心盖圈（俯视中心圆）：在中心区找圆环
cx,cy=1170,770
ring=None
for rad in range(60,260,2):
    th=np.linspace(0,2*math.pi,360)
    xs=np.round(cx+rad*np.cos(th)).astype(int);ys=np.round(cy+rad*np.sin(th)).astype(int)
    hit=C[ys,xs].mean()
    if hit>0.55:ring=(rad,round(float(hit),3));break
# 提梁横带（俯视 y≈730..800 水平带）与两端卷曲
belt=bbox(C,940,700,1400,840)
T1={"body_bbox":top_body,
 "body_width_px":top_body[2]-top_body[0] if top_body else None,
 "body_depth_px":top_body[3]-top_body[1] if top_body else None,
 "width_over_depth":round((top_body[2]-top_body[0])/(top_body[3]-top_body[1]),4) if top_body else None,
 "lid_concentric_ring":ring,
 "handle_belt_bbox":belt,
 "rule":"长宽以俯视图为准（用户点名）；高度口径不变（『高没问题』）",
 "note":"俯视外八棱为削角方形：4 直边 + 4 斜棱面 + 顶点圆角；壶宽/壶深标注同量级"}

# ---------- T2 正视：壶身/提梁/壶耳/壶嘴 ----------
# 壶身：y[670,1070] 的青线主体
front_body=bbox(C,30,660,600,1080)
# 提梁拱：y[370,700] 上半圆
arch=bbox(C,30,360,600,700)
# 藤编覆盖：拱顶带 y[370,500] 内的横向密环，取列能量
gr=C[375:500,40:560].astype(float);e=gr.sum(0)
k=11;base=np.convolve(e,np.ones(k)/k,mode="same");hp=e-base
cols=np.where(hp>np.percentile(hp,80)+1)[0]+40
gspan=[int(cols.min()),int(cols.max())] if len(cols) else None
# 壶耳（正视左右叶形）：左 x[40,120] y[620,740]，右 x[460,540]
lug_L=bbox(C,35,610,125,750);lug_R=bbox(C,455,610,545,750)
# 壶嘴（正视右侧 +X 凸出）x[500,620] y[680,850]
spout_front=bbox(C,495,670,620,860)
T2={"body_bbox":front_body,"arch_bbox":arch,
 "arch_span_px":arch[2]-arch[0] if arch else None,
 "arch_height_px":(front_body[1]-arch[1]) if arch and front_body else None,
 "grip_span_px":gspan,
 "grip_cover_over_arch":round((gspan[1]-gspan[0])/(arch[2]-arch[0]),4) if gspan and arch else None,
 "lug_left_bbox":lug_L,"lug_right_bbox":lug_R,
 "spout_front_bbox":spout_front,
 "note":"正视：提梁为近圆拱 + 拱顶密环藤编 + 两端细杆；壶耳为叶形环 + 柱脚；壶嘴为短上翘楔形/圆断面，根部在肩棱面"}

# ---------- T3 侧视与标注口径 ----------
side_body=bbox(C,600,660,920,1080)
side_handle=bbox(C,700,360,790,700)
side_lug=bbox(C,690,620,810,950)
T3={"side_body_bbox":side_body,"side_handle_bbox":side_handle,"side_lug_bbox":side_lug,
 "side_handle_form":"豎桿 + 頂部粗藤管 + 中部 U 形環/葉形掛耳 + 下方葉形耳與圓口",
 "dimension_labels":["壺寬","壺深","通高","提梁高","口徑","耳厚"],
 "note":"侧视竖杆为提梁沿轴投影；藤编只在顶部一段；耳厚标注给出提梁/挂耳厚度口径"}

# ---------- T4 标注版尺寸线（长宽/高） ----------
# 横向「壶宽」线：俯视 y≈470；正视 y≈310
dim_front=bbox(DM,40,290,540,330)
dim_top=bbox(DM,950,450,1390,500)
dim_side_depth=bbox(DM,600,1120,900,1180)
T4={"front_width_line":dim_front,"top_width_line":dim_top,"side_depth_line":dim_side_depth,
 "height_policy":"高没问题 → handle_rise / body_height / 通高 口径全部不动",
 "width_policy":"长宽以俯视图为准 → 若与旧 B/D 口径冲突，仅平面尺度以俯视 bbox 归一，高度不动"}

# ---------- T5 精修：平面长宽唯一口径 / 壶嘴 / 侧视耳形 ----------
# 俯视八棱主体：竖直直边 x960..1367、水平直边 y568..987（列/行和 >100 的主段）
TW,TD=408.,419.
# 正视壶身 x50..516（宽 466）；嘴凸出至 619
FW=466.;SPOUT_PROT=(619-516)/FW
# 正视藤编环峰
gr2=C[375:500,40:560].astype(float);e2=gr2.sum(0)
hp2=e2-np.convolve(e2,np.ones(11)/11,mode="same")
cols2=np.where(hp2>np.percentile(hp2,82)+1)[0]+40
peaks=len(np.split(cols2,np.where(np.diff(cols2)>1)[0]+1)) if len(cols2) else 0
# 侧视 U 形环（提梁穿过）与叶形耳
side_U=bbox(C,710,610,790,800)
side_leaf=bbox(C,690,780,810,960)
side_mouth=bbox(C,720,800,780,880)
# 俯视藤编带是否直带：带内各列青线 y 重心变化
band=[]
for x in range(1000,1360,20):
    ys=np.where(C[700:840,x])[0]+700
    band.append((x,round(float(ys.mean()),1)) if len(ys)>3 else (x,None))
T5={"top_body_width_px":TW,"top_body_depth_px":TD,
 "top_width_over_depth":round(TW/TD,4),
 "plane_policy":"长宽以俯视图为准：X 向 half_w 保持 60（正视宽度已校准），Y 向 half_d 按俯视 419/408 归一",
 "suggested_body_half_d":round(60*TD/TW,4),
 "height_policy":"高没问题：body_height=108、handle_rise=86、shoulder_z 等高度量全部冻结",
 "front_body_width_px":FW,"spout_protrude_px":619-516,
 "spout_protrude_over_body":round(SPOUT_PROT,4),
 "grip_ring_peaks":peaks,"grip_span":gspan,
 "side_U_ring_bbox":side_U,"side_leaf_ear_bbox":side_leaf,"side_round_mouth_bbox":side_mouth,
 "top_band_centroids":band,
 "top_band_straightness":"以各列青线 y 重心变化判断直带/弧带（新真源为直带）",
 "note":"T5 为 S3 升级的数值输入；改的是平面尺度/表现层/壶嘴安装，不动高度口径"}

M={"version":"step-17","name":"新有效真源（拱門方形鑄鐵壺三視圖）三视/四审核面测量（S2）",
 "sources":{"authoritative":[P_DIM,P_CLEAN],
   "historical":["/data/inputs/CMP_20261213133223279_a85dc0f4.png","projects/prajna-handle-teapot/refs/01-wire.png"]},
 "arbitration":"R49：用户最近点名的两张新三视图为当前有效真源；标注版管尺寸线口径、纯净版管线框形制",
 "aspects":{"T1_俯視長寬口徑":T1,"T2_正視手把壺耳壺嘴":T2,"T3_側視與標註":T3,"T4_尺寸線口徑":T4,"T5_精修升級輸入":T5},
 "user_guidance":"手把和壶耳朵参考这个，壶身也参考这个。长宽以俯视图为准，高没问题；壶嘴也要参考，你画的要升级",
 "honesty":"青色线框掩膜测量，审核用不写回参数；AI 生成图三栏缩放可能不自洽，按各自归一；"
   "环数为列能量峰估计；UNSET 未填；概念级非工程图纸"}
def conv(o):
    if isinstance(o,(np.bool_,)):return bool(o)
    if isinstance(o,(np.integer,)):return int(o)
    if isinstance(o,(np.floating,)):return float(o)
    raise TypeError(str(type(o)))
(OUT/"step17_new_truth_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2,default=conv),encoding="utf-8")
print(json.dumps(M["aspects"],ensure_ascii=False,indent=1,default=conv))
