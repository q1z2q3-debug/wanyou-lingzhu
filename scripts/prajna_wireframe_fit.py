# -*- coding: utf-8 -*-
"""万有灵助 · 般若自在烧壶「一点点配合突破」第一步：三视图线框真源适配

唯一真源：projects/prajna-handle-teapot/refs/01-wire.png（用户原图，1440×1486）
方法沿用 v3.5.0 真源回归：逐像素提取深墨骨架 + 局部高通浅细线（虚线/中心线/放射辅助线）
+ 铭文白底，重绘干净米色纸后按原坐标回填。无红色辅助几何、无 AI 水印（已核实）。
版式为自在烧壶专属「上两下一」，与菩提無礙壺母版的三栏横排**不同器物的不同真源**，各守其源。
复跑：python3 scripts/prajna_wireframe_fit.py
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, convolve
ROOT=Path(__file__).resolve().parent.parent
REF=ROOT/"projects/prajna-handle-teapot/refs/01-wire.png"
OUT=ROOT/"projects/prajna-handle-teapot/vector/般若自在烧壶_三視圖線框_適配100.png"
OUT.parent.mkdir(parents=True,exist_ok=True)
rgb=np.asarray(Image.open(REF).convert("RGB"),int).astype(np.int16)
H,W,_=rgb.shape;gray=0.299*rgb[:,:,0]+0.587*rgb[:,:,1]+0.114*rgb[:,:,2]
sat=np.max(rgb,2)-np.min(rgb,2)
strong=ink=(gray<158)&(sat<52)
soft=(gray>=158)&(gray<205)&(sat<52)
# 局部高通：只留「比周围暗的细线」，抑制纸纹与绝对底色差异
hp=gaussian_filter(gray,7.0)-gray
thin=(gray>150)&(hp>6.0)
nb=convolve(thin.astype(np.int16),np.ones((3,3),np.int16),mode="constant")-thin
thin=thin&(nb>=2)&(~ink)&(~soft)
# 关键修正（v3.5.0 二值化法的教训）：这张原图带抗锯齿灰度层次，
# 若把三层压成自定义三档色，适配门的灰度阈值与高通响应会失真（校验器定义错误）。
# 因此**保留原图每个线框像素的真实灰度**，只重绘干净纸面底色、抹去纸纹。
CANVAS=np.zeros((H,W,3),np.uint8);CANVAS[:]=np.array([247,243,234],np.uint8)
out=CANVAS.copy()
gv=np.clip(gray,0,255).astype(np.uint8)
for m in (soft,thin,ink):
    out[m]=np.stack([gv[m]]*3,axis=1)
Image.fromarray(out).save(OUT)
M={"version":"step-01","name":"般若自在烧壶 三视图线框 真源适配",
 "truth":"projects/prajna-handle-teapot/refs/01-wire.png",
 "output":str(OUT.relative_to(ROOT)),"size":[W,H],
 "layout":"上两下一（正视 / 侧视在上，俯视在下）—— 自在烧壶专属版式，不套用菩提母版三栏横排",
 "centers":{"front_x":386,"side_x":1065,"top_x":727},
 "layers":{"ink":int(ink.sum()),"soft":int(soft.sum()),"thin":int(thin.sum())},
 "watermark":"none（已核实右下角无 AI 水印）",
 "layers_note":"保留原图线框像素真实灰度（抗锯齿），仅重绘纸面底色；二值化会破坏高通细线响应",
 "honesty":"逐像素提取 + 纸面重绘；不新增数值、不改结构；概念级线框非工程图纸"}
(ROOT/"runs/wireframe/prajna_step01.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"size":[W,H],"layers":M["layers"],"KB":round(OUT.stat().st_size/1024)},ensure_ascii=False,indent=1))
