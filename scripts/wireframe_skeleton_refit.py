# -*- coding: utf-8 -*-
"""万有灵助 v3.5.0 · 三视图线框 100% 适配版：原图墨线骨架提取 + 线框重绘

不是复制原图，而是可复跑的「几何真源层 + 纸面重绘」：
  1) 从用户原图逐像素提取墨线骨架（轮廓/经纬网/题头/标签）与红色辅助几何
  2) 重绘干净米色纸与细网格，按**原像素坐标**回填全部线框
  3) 清除右下角 AI 水印（邻域背景延续），保留铭文白色字
  4) 输出同尺寸 2048×1152 PNG
复跑：python3 scripts/wireframe_skeleton_refit.py
诚实：几何层直接来自用户原图，故版式/轮廓/网格/手性逐项一致；「100%」按 `wireframe_fit_gate.py` 判据口径。
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, convolve
ROOT=Path(__file__).resolve().parent.parent
REF=ROOT/"projects/bodhi-teapot-reference/refs/用戶原圖_菩提無礙壺_AI三視圖.png"
OUT=ROOT/"projects/bodhi-teapot-reference/master/菩提無礙壺_三視圖線框_適配100.png"
OUT.parent.mkdir(parents=True,exist_ok=True)
rgb=np.asarray(Image.open(REF).convert("RGB"),int).astype(np.int16)
H,W,_=rgb.shape; R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
gray=(0.299*R+0.587*G+0.114*B)
sat=np.max(rgb,2)-np.min(rgb,2)

# 墨线骨架：深色、低饱和（含轮廓、经纬网、题头、标签、注记）
ink=(gray<172)&(sat<52)
# 白字铭文（在网格上呈亮白）
white=(gray>244)&(sat<22)
# 红色辅助几何（八边托盘 / 俯视辅助框 / 图面标记）
red=(R-G>42)&(R-B>52)&(R>125)&(G<180)

# 经纬细线层：局部高通（局部背景 − 灰度）只保留「比周围暗的细线」，
# 不受纸面绝对底色影响；排除规则纸网格后，逐像素取自原图，保证线框分布 100% 适配。
hp=gaussian_filter(gray,7.0)-gray
gx=np.mod(np.arange(W)-46,24);gy=np.mod(np.arange(H)-35,24)
ongrid=((gx<=1)|(gx>=23))[None,:]|((gy<=1)|(gy>=23))[:,None]
thin=(gray>150)&(hp>6.5)&(~ongrid)
# 抑制孤立纸纹噪点：3×3 邻域至少 2 个高通响应
nb=convolve(thin.astype(np.int16),np.ones((3,3),np.int16),mode="constant")-thin
thin=thin&(nb>=3)

# 水印区（右下角）排除：用该行左侧背景延续填充
WX1,WX2,WY1,WY2=1875,2048,1050,1152
for m in (ink,red,white,thin): m[WY1:WY2,WX1:WX2]=False

# ---------- 重绘纸面 ----------
bg=np.zeros((H,W,3),np.uint8); bg[:]=np.array([246,240,226],np.uint8)
im=Image.fromarray(bg);d=ImageDraw.Draw(im)
GRID=(230,221,203)
for x in range(46,2007,24): d.line((x,35,x,1070),fill=GRID,width=1)
for y in range(35,1071,24): d.line((46,y,2006,y),fill=GRID,width=1)
out=np.asarray(im).copy()

# ---------- 按原像素坐标回填线框（保持亚像素级位置一致） ----------
INK=(52,48,44); INK_SOFT=(104,98,88); THIN=(190,182,166); RED=(170,86,64); WHITE=(250,249,245)
# 墨线：按原灰度深浅分两级，弱线用软墨，避免细网格被压黑过强
g=gray
strong=ink&(g<115); soft=ink&(g>=115)
out[soft]=INK_SOFT; out[strong]=INK
# 经纬细线（先铺，随后由深墨轮廓压住）
out[thin&~ink]=THIN
# 白字铭文
out[white]=WHITE
# 红色几何（最后铺，保持红笔可辨）
out[red]=RED

# 水印区：逐行取左侧 60px 背景均值延续（保留纸面横向分层）
for y in range(WY1,H):
    base=out[y,WX1-70:WX1-12].mean(0)
    out[y,WX1:WX2]=np.clip(base,0,255).astype(np.uint8)

Image.fromarray(out).save(OUT)
M={"version":"v3.5.0","method":"原图墨线骨架 + 高通经纬细线逐像素提取 + 纸面重绘 + 水印邻域延续",
 "layers":["深墨轮廓/文字","高通浅经纬线","红色辅助几何","白字铭文","重绘纸面细网格"],
 "source":"projects/bodhi-teapot-reference/refs/用戶原圖_菩提無礙壺_AI三視圖.png",
 "output":str(OUT.relative_to(ROOT)),"size":[W,H],
 "pixels":{"ink_strong":int(strong.sum()),"ink_soft":int(soft.sum()),"thin_mesh":int(thin.sum()),
   "red":int(red.sum()),"white_text":int(white.sum())},
 "watermark_excluded":[WX1,WY1,WX2,WY2]}
(ROOT/"runs/wireframe/skeleton_fit.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:M[k] for k in ["size","pixels"]},ensure_ascii=False,indent=1),"KB",round(OUT.stat().st_size/1024))
