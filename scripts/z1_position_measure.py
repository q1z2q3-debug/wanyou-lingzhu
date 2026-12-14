# -*- coding: utf-8 -*-
"""Z1 位置/尺度 · S2 真源对照测量（step-07）
用户指导：「你看看正视图，壶嘴的位置在哪里你的位置偏下另外偏小」。
同一套像素口径分别量：用户新真源三视图正视图 / 当前 03 互证板正视图单元。
输出归一到各自壶身 (B,H) 的比例，审核用，不写回参数。
复跑：python3 scripts/z1_position_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)

def measure(img,box,thr,body_edges=None):
    a=np.asarray(Image.open(img).convert("RGB"),int).astype(np.int16)
    g=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]
    x0,y0,x1,y1=box;ink=g[y0:y1,x0:x1]<thr
    rows=ink.sum(1);cols=ink.sum(0)
    # 长水平线：盖沿与壶底（取壶身宽度一半以上的行）
    horiz=[(i+y0,int(v)) for i,v in enumerate(rows) if v>0.42*(x1-x0)*0.35]
    # 长竖线：壶身左右棱
    vert=[(i+x0,int(v)) for i,v in enumerate(cols) if v>0.35*(y1-y0)]
    return a,g,ink,rows,cols,horiz,vert

def peaks(vals,min_gap=6):
    vals=sorted(vals,key=lambda t:-t[1]);out=[]
    for p,v in vals:
        if all(abs(p-q)>min_gap for q,_ in out):out.append((p,v))
    return sorted(out)

# ---------- 真源（用户新图）----------
SRC="/data/inputs/CMP_20261213133223279_a85dc0f4.png"
a,g,ink,rows,cols,horiz,vert=measure(SRC,(100,250,760,780),150)
hp=peaks(horiz,8);vp=peaks(vert,8)
# 已知（由行/列统计核对）：盖沿 y≈317、壶底 y≈699、左棱 x≈134、右棱 x≈620
T_B=620-134;T_H=699-317;T_L=134;T_R=620;T_TOP=317;T_BOT=699
# 壶嘴凸出区：x>620, y 250..699
aT=np.asarray(Image.open(SRC).convert("RGB"),int).astype(np.int16)
gT=0.299*aT[:,:,0]+0.587*aT[:,:,1]+0.114*aT[:,:,2]
sp=(gT[300:699,621:705]<150)
ys,xs=np.where(sp)
T={
 "body_B_px":T_B,"body_H_px":T_H,"lid_edge_y":T_TOP,"body_bottom_y":T_BOT,
 "spout_bbox_px":[int(xs.min()+621),int(ys.min()+300),int(xs.max()+621),int(ys.max()+300)],
 "spout_root_center_from_bottom":round((T_BOT-453.5)/T_H,4),   # 根部弧两端 390/517 中点
 "spout_root_span_over_H":round((517-390)/T_H,4),
 "spout_mouth_center_from_bottom":round((T_BOT-374)/T_H,4),
 "spout_protrude_over_B":round((700-620)/T_B,4),
 "spout_mouth_width_over_B":round(35/T_B,4),
 "spout_bbox_area_over_body":round(((xs.max()-xs.min())*(ys.max()-ys.min()))/(T_B*T_H),4),
 "upper_edge_deg":round(math.degrees(math.atan(27/45)),1),
 "lower_edge_deg":round(math.degrees(math.atan(152/80)),1),
 "axis_elev_deg_est":round((math.degrees(math.atan(27/45))+math.degrees(math.atan(152/80)))/2,1),
 "row_peaks":hp[:8],"col_peaks":vp[:8],
 "note":"口部在盖沿之下约 (374-317)=57px；根部弧自 390 延伸至 517，为环形交界与棱面相交的椭圆弧"}

# ---------- 当前成图（03 互证板正视图单元）----------
CUR=str(ROOT/"projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.png")
a,g,ink,rows,cols,horiz,vert=measure(CUR,(40,125,640,595),150)
hp2=peaks(horiz,8);vp2=peaks(vert,8)
# 03 板正视图：cell(340,360), sc=1.55, off=(340,400), flip=True
# 解析给出壶身 bbox（避免把标注/相邻单元算进来）
import sys;sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
C=G.VIEWS["front"];sc=1.55;off=(340,400);fl=True
q=G.proj(np.concatenate(G.RINGS),C,sc,off,fl)
bx0,bx1,by0,by1=q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()
B=bx1-bx0;H=by1-by0  # y 向下：by1=底
spq=G.proj(np.concatenate([s["ring"] for s in G.SPOUT]),C,sc,off,fl)
rt=G.proj(G.SPOUT[0]["ring"],C,sc,off,fl);mo=G.proj(G.SPOUT[-1]["ring"],C,sc,off,fl)
C_ours={
 "body_B_px":round(float(B),2),"body_H_px":round(float(H),2),
 "spout_root_center_from_bottom":round(float((by1-(rt[:,1].min()+rt[:,1].max())/2)/H),4),
 "spout_root_span_over_H":round(float((rt[:,1].max()-rt[:,1].min())/H),4),
 "spout_mouth_center_from_bottom":round(float((by1-(mo[:,1].min()+mo[:,1].max())/2)/H),4),
 "spout_protrude_over_B":round(float((spq[:,0].max()-bx1)/B),4),
 "spout_mouth_width_over_B":round(float((mo[:,0].max()-mo[:,0].min())/B),4),
 "spout_bbox_area_over_body":round(float(((spq[:,0].max()-spq[:,0].min())*(spq[:,1].max()-spq[:,1].min()))/(B*H)),4),
 "declared_elev_deg":G.D["spout_elev_deg"],
 "row_peaks":hp2[:8],"col_peaks":vp2[:8]}

KEYS=["spout_root_center_from_bottom","spout_root_span_over_H","spout_mouth_center_from_bottom",
      "spout_protrude_over_B","spout_mouth_width_over_B","spout_bbox_area_over_body"]
CMP={k:{"truth":T[k],"ours":C_ours[k],"delta":round(C_ours[k]-T[k],4)} for k in KEYS}
M={"version":"step-07","name":"Z1 位置/尺度真源对照测量（S2）",
 "sources":{"truth":SRC,"ours":"projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.png"},
 "truth":T,"ours":C_ours,"comparison":CMP,
 "verdict":"用户『偏下偏小』对应：根部中心/口部中心从底算偏低（数值小于真源）即图上偏下；"
   "根部跨度与嘴体 bbox 面积占比小于真源即偏小；凸出过长说明细长化",
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；不写回参数；"
   "真源为 AI 生成图，根部弧端点按放大裁剪逐像素读取；当前成图用解析投影 bbox（同一 proj 函数）"}
(OUT/"z1_position_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"truth":{k:T[k] for k in KEYS},"ours":{k:C_ours[k] for k in KEYS},
 "comparison":CMP,"axis_elev_est":T["axis_elev_deg_est"]},ensure_ascii=False,indent=1))
