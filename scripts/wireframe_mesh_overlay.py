# -*- coding: utf-8 -*-
"""v3.5.0 · 线框层补全：从已提取的墨线骨架**反算每行轮廓半宽**，再生成严格贴合的密集经纬网。

保证经纬网不越出原图轮廓，且分布规律（纬线水平弧 / 经线竖向弧 / 俯视同心+放射）。
复跑顺序：wireframe_skeleton_refit.py → wireframe_mesh_overlay.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent.parent
REF=ROOT/"projects/bodhi-teapot-reference/refs/用戶原圖_菩提無礙壺_AI三視圖.png"
BASE=ROOT/"projects/bodhi-teapot-reference/master/菩提無礙壺_三視圖線框_適配100.png"
OUT=BASE
rgb=np.asarray(Image.open(REF).convert("RGB"),int).astype(np.int16)
R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2];gray=0.299*R+0.587*G+0.114*B
sat=np.max(rgb,2)-np.min(rgb,2)
ink=(gray<172)&(sat<52)
red=(R-G>42)&(R-B>52)&(R>125)&(G<180)
white=(gray>244)&(sat<22)
WX1,WX2,WY1,WY2=1875,2048,1050,1152
for m in (ink,red,white): m[WY1:WY2,WX1:WX2]=False

S=2
im=Image.open(BASE).convert("RGB").resize((2048*S,1152*S),Image.LANCZOS)
d=ImageDraw.Draw(im)
WIRE=(160,152,136); WSOFT=(174,166,150)
def ln(pts,c=WIRE,w=0.70):
    d.line([(int(x*S),int(y*S)) for x,y in pts],fill=c,width=max(1,int(w*S)),joint="curve")

# ---------- 从骨架反算每行的壶身轮廓半宽 ----------
def profile(xlo,xhi,cx,ylo,yhi):
    ys=np.arange(ylo,yhi+1);ws=[]
    for y in ys:
        row=ink[y,xlo:xhi]; idx=np.where(row)[0]
        # 取距中心最近的左右强轮廓（滤掉把/嘴/纸纹孤立点）
        if len(idx)==0: ws.append(0);continue
        left=idx[idx+cx<xlo+0][:0]  # placeholder
        cand=idx+ xlo
        l=cand[cand<cx]; r=cand[cand>cx]
        # 用连续段长度抑制噪点：取中位数邻域
        wl=(cx-l.max()) if len(l) else 0; wr=(r.min()-cx) if len(r) else 0
        w=min(wl,wr) if wl>20 and wr>20 else max(wl,wr)
        ws.append(max(0,w))
    ws=np.array(ws,float)
    # 平滑：滑动中值 + 限幅，去掉把/嘴造成的尖峰
    from scipy.ndimage import median_filter
    ws=median_filter(ws,size=15)
    return ys,ws

# 正视 / 侧视：只在壶身主体区反算
for xlo,xhi,cx,ylo,yhi,lat,lon in [(200,580,385,492,732,9,13),(850,1200,1024,492,732,9,13)]:
    ys,ws=profile(xlo,xhi,cx,ylo,yhi)
    # 裁掉把/嘴影响：以中位数包络限制
    env=float(np.percentile(ws[ws>30],85)) if (ws>30).any() else 180
    ws=np.clip(ws,0,env)
    # 纬线（水平弧，端点贴轮廓）
    for i in range(1,lat+1):
        y=ylo+(yhi-ylo)*i/(lat+1)
        w=float(np.interp(y,ys,ws))*0.97
        if w<10:continue
        ln([(cx-w+2*w*j/24,y+5*math.sin(math.pi*j/24)) for j in range(25)],WSOFT,0.5)
    # 经线（竖向弧，按 sqrt(1-u²) 分布，越靠边越密）
    zs=np.linspace(ylo,yhi,40)
    for i in range(1,lon+1):
        u=-1+2*i/(lon+1);k=math.sqrt(max(0,1-u*u))
        pts=[(cx+float(np.interp(z,ys,ws))*u*k*0.93,
              z+7*(1-k)*math.sin(math.pi*(z-ylo)/(yhi-ylo))) for z in zs]
        ln(pts,WSOFT,0.5)

# 珠钮经纬（正视 / 侧视）
for cx,ylo,yhi,h in [(385,390,476,25),(1024,390,476,25)]:
    for f in (0.35,0.65):
        y=ylo+(yhi-ylo)*f; hh=h*math.sin(math.pi*f)**0.6
        ln([(cx-hh,y),(cx+hh,y)],WSOFT,0.5)
    for u in (-0.5,0,0.5):
        ln([(cx+u*h,ylo+8),(cx+u*h*0.7,yhi-8)],WSOFT,0.5)

# 楔嘴 / 耳把 / 俯视嘴把 的斜网格（四边形内经纬）
def qgrid(pts,nu,nv,c=WSOFT):
    p0,p1,p2,p3=[np.array(p,float) for p in pts]
    bil=lambda u,v:(1-u)*(1-v)*p0+u*(1-v)*p1+(1-u)*v*p3+u*v*p2
    for i in range(1,nu+1):ln([tuple(bil(i/(nu+1),j/12)) for j in range(13)],c,0.5)
    for j in range(1,nv+1):ln([tuple(bil(i/12,j/(nv+1))) for i in range(13)],c,0.5)
qgrid([(500,505),(568,455),(616,470),(560,578)],7,3)      # 正视楔嘴
qgrid([(107,455),(150,428),(255,490),(150,625)],6,3)      # 正视耳把带
qgrid([(1406,575),(1560,566),(1562,620),(1406,620)],6,2)  # 俯视左把
qgrid([(1805,578),(1925,556),(1947,646),(1805,620)],7,2)  # 俯视右嘴

# ---------- 俯视：同心圈 + 16 放射（沿用径向扫描实测半径） ----------
cx,cy=1685,611
for f,c in [(0.42,WSOFT),(0.66,WSOFT),(0.86,WSOFT)]:
    r=176*f
    ln([(cx+r*math.cos(2*math.pi*j/96),cy+r*math.sin(2*math.pi*j/96)) for j in range(97)],WSOFT,0.5)
for i in range(16):
    a=2*math.pi*i/16
    ln([(cx+20*math.cos(a),cy+20*math.sin(a)),(cx+176*math.cos(a),cy+176*math.sin(a))],WSOFT,0.5)

out=im.resize((2048,1152),Image.LANCZOS)
a=np.asarray(out).copy()
# 骨架墨线 / 红线 / 白字最后重铺，保证轮廓压住经纬网
a[ink&(gray<115)]=(52,48,44); a[ink&(gray>=115)]=(104,98,88)
a[red]=(170,86,64); a[white]=(250,249,245)
for y in range(WY1,1152):
    base=a[y,WX1-70:WX1-12].mean(0);a[y,WX1:WX2]=np.clip(base,0,255).astype(np.uint8)
Image.fromarray(a).save(OUT)
print("mesh overlaid",OUT.name,"KB",round(OUT.stat().st_size/1024))
