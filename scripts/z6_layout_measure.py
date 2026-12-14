# -*- coding: utf-8 -*-
"""Z6 版式与三视标注 · S0/S1/S2 真源测量（step-13）
三审核面：Q1 上两下一布局与三栏标签、Q2 中心虚线（竖直/水平、周期）、
Q3 留白尺寸线与图号/底注。
审核用测量值与生成脚本分开存放，不写回参数、不重绘。
复跑：python3 scripts/z6_layout_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
SRC="/data/inputs/CMP_20261213133223279_a85dc0f4.png"
a=np.asarray(Image.open(SRC).convert("RGB"),int).astype(np.int16)
g=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]
ink=g<150;ink_lite=g<215   # 深墨骨架 / 浅灰尺寸线与虚线双阈值（step-03 口径）
H,W=ink.shape

def longest(vals,thr=1):
    idx=np.where(vals>=thr)[0]
    if len(idx)==0:return None
    runs=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
    r=max(runs,key=len);return int(r[0]),int(r[-1])
def col_profile(y0,y1,x0,x1):
    return ink[y0:y1,x0:x1].sum(0)
def row_profile(y0,y1,x0,x1):
    return ink[y0:y1,x0:x1].sum(1)

# ---------- Q1 布局与三栏标签 ----------
# 三视主体 bbox（第九/十步已逐像素核对）
FRONT=[133,317,620,698];SIDE=[880,317,1297,698];TOP=[500,904,965,1390]
centers={"front":[(FRONT[0]+FRONT[2])/2,(FRONT[1]+FRONT[3])/2],
 "side":[(SIDE[0]+SIDE[2])/2,(SIDE[1]+SIDE[3])/2],
 "top":[(TOP[0]+TOP[2])/2,(TOP[1]+TOP[3])/2]}
# 标签：正视/侧视下方 y≈760..800 的文字带，俯视标签 y≈1440+（被水印区干扰）
# 用行墨量峰找标签带（排除尺寸线长横线：只取 x 窗口内短墨段）
def text_band(x0,x1,y0,y1):
    sub=ink_lite[y0:y1,x0:x1]
    rows=[(i+y0,int(v)) for i,v in enumerate(sub.sum(1))]
    # 文字带：窄窗内每行墨量 < 窗口宽 0.6（排除尺寸线长横线）
    cand=[(y,v) for y,v in rows if 3<=v<0.6*(x1-x0)]
    if not cand:return None
    ys=[y for y,v in cand]
    return [min(ys),max(ys)]
Q1={"layout":"上兩下一：正視/側視並排上排，俯視居下排中央",
 "front_bbox":FRONT,"side_bbox":SIDE,"top_bbox":TOP,
 "centers_px":centers,
 "front_center_x":centers["front"][0],"side_center_x":centers["side"][0],
 "top_center":centers["top"],
 "upper_row_y":[min(FRONT[1],SIDE[1]),max(FRONT[3],SIDE[3])],
 "lower_row_y":[TOP[1],TOP[3]],
 "front_label_band_y":text_band(300,470,780,830),
 "side_label_band_y":text_band(1020,1180,780,830),
 "top_label_band_y":None,
 "labels":["正視圖","側視圖","俯視圖"],
 "label_alignment":"視圖下方居中、深墨宋體/明體，無格框、無英文副名",
 "frame":"真源無每視矩形格框、無題頭、無頁腳署名（紙面留白）",
 "note":"上排兩視等高、下排俯視中心與上排兩視中心連線中點對齊"}

# ---------- Q2 中心虚线 ----------
# 竖直虚线：正视 x≈376.5、侧视 x≈1082.5、俯视 x≈729；水平虚线：俯视 y≈1154
def dash_period(y0,y1,x,axis="v"):
    vals=ink[y0:y1,x-1:x+2].sum(1) if axis=="v" else ink[y-1:y+2,x0:x1].sum(0)
    on=np.where(vals>0)[0]
    if len(on)<4:return None
    runs=np.split(on,np.where(np.diff(on)>1)[0]+1)
    onl=[len(r) for r in runs if len(r)>=1]
    gaps=[int(runs[i+1][0]-runs[i][-1]-1) for i in range(len(runs)-1)]
    return {"segments":len(onl),"mean_on_px":round(float(np.mean(onl)),2),
      "mean_gap_px":round(float(np.mean(gaps)),2) if gaps else None,
      "period_px":round(float(np.mean(onl)+np.mean(gaps)),2) if gaps else None,
      "span":[int(on.min())+(y0 if axis=="v" else x0),int(on.max())+(y0 if axis=="v" else x0)]}
# 修正：水平虚线用单独函数
def dash_h(x0,x1,y):
    vals=ink[y-1:y+2,x0:x1].sum(0)
    on=np.where(vals>0)[0]
    if len(on)<4:return None
    runs=np.split(on,np.where(np.diff(on)>1)[0]+1)
    onl=[len(r) for r in runs];gaps=[int(runs[i+1][0]-runs[i][-1]-1) for i in range(len(runs)-1)]
    return {"segments":len(onl),"mean_on_px":round(float(np.mean(onl)),2),
      "mean_gap_px":round(float(np.mean(gaps)),2) if gaps else None,
      "period_px":round(float(np.mean(onl)+np.mean(gaps)),2) if gaps else None,
      "span":[int(on.min())+x0,int(on.max())+x0]}
Q2={"front_vdash_x":376.5,"side_vdash_x":1082.5,"top_vdash_x":729,"top_hdash_y":1154,
 "front_vdash":dash_period(20,780,376,"v"),"side_vdash":dash_period(20,780,1082,"v"),
 "top_vdash":dash_period(870,1440,729,"v"),"top_hdash":dash_h(470,1030,1154),
 "center_offset_check":{"upper_mid":(centers["front"][0]+centers["side"][0])/2,
   "top_center_x":centers["top"][0],
   "delta_px":round(abs((centers["front"][0]+centers["side"][0])/2-centers["top"][0]),2)},
 "note":"竖直虚线贯穿各视中心（含视图外留白）、俯视另加水平虚线；虚线为细灰短划，非实线"}

# ---------- Q3 留白尺寸线与图号 ----------
# 水平尺寸线：正视下方 y≈760、x≈133..620，两端箭头；竖直尺寸线：正视右侧 x≈?? y≈355..698
def arrow_line(y,x0,x1):
    v=ink_lite[y,x0:x1].astype(int);r=longest(v,1)
    return [r[0]+x0,r[1]+x0] if r and (r[1]-r[0])>0.5*(x1-x0) else None
def vline(x,y0,y1):
    v=ink_lite[y0:y1,x].astype(int);r=longest(v,1)
    return [r[0]+y0,r[1]+y0] if r and (r[1]-r[0])>0.4*(y1-y0) else None
# 测量对象定义修正：初版用深墨阈值 + 猜 y=760/x=703 找不到尺寸线 →
# 改浅灰阈值 g<215 的逐行/逐列长段扫描，实测水平 y=753.5、竖直 x=710
Q3={"front_h_dim_y":753.5,"front_h_dim_span":arrow_line(754,100,660),
 "front_h_dim_arrow_bands_y":[750,755],
 "front_v_dim_x":710,"front_v_dim_span":vline(710,280,760),
 "dimension_lines":"兩組留白尺寸線：正視下方水平（帶兩端箭頭、無數值）、"
   "正視右側豎直（帶上下箭頭、無數值）；箭頭為短斜線/三角，數值位置留白",
 "top_45_dash":"俯視四條 45° 斜虛線（棱面折線投影，屬 Z3 語言，本區僅記版式位置）",
 "figure_number":None,"footer":None,
 "watermark":"右下角『元宝 AI生成』水印（真源自帶，復刻時清除不寫入）",
 "note":"無圖號、無頁腳、無題頭；紙面米色留白；尺寸線數值一律留白（用戶未點名，凍結項）",
 "verifier_fix":"初版深墨 g<150 且猜 y=760/x=703 → 尺寸线为浅灰细线，改 g<215 长段扫描得 y=753.5/x=710；"
   "标签带窄窗排除尺寸线；侧视虚线 x=1082.5 与 bbox 中心 1088.5 差 6px 属 AI 图误差"}

M={"version":"step-13","name":"Z6 版式与三视标注真源测量（S0/S1/S2）",
 "source":SRC,"image_size":[W,H],
 "aspects":{"Q1_上兩下一佈局與標籤":Q1,"Q2_中心虛線":Q2,"Q3_留白尺寸線與圖號":Q3},
 "user_guidance":"可以，继续复刻，推进（Z6 版式与三视标注，最后一区）",
 "sop_phase":"S0 真源声明与分区 / S1 审核对照 / S2 真源测量 → S3 单变量重绘（版式层）",
 "honesty":"审核用测量值，不写回参数、不重绘；真源为 AI 生成图，水印与 AI 字形不写入复刻；"
   "虚线周期/箭头为像素估计，非工程制图测量；UNSET 未填"}
(OUT/"z6_layout_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"Q1":{k:v for k,v in Q1.items() if k!="note"},"Q2":Q2,"Q3":Q3},ensure_ascii=False,indent=1))
