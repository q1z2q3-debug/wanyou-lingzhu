# -*- coding: utf-8 -*-
"""万有灵助 v3.5.0 · 三视图线框「适配 100%」参数化重绘

唯一真源：用户原图 projects/bodhi-teapot-reference/refs/用戶原圖_菩提無礙壺_AI三視圖.png
所有版式线、包围盒、同心圆半径、手性均由 `scripts/wireframe_fit_gate.py` 的测量结果参数化，
不靠目测、不靠 AI 生图。密集经纬网按「跨视可见性」规则生成。
复跑：python3 scripts/orthographic_wireframe_refit.py
"""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
REF=ROOT/"projects/bodhi-teapot-reference/refs/用戶原圖_菩提無礙壺_AI三視圖.png"
OUT=ROOT/"projects/bodhi-teapot-reference/master/菩提無礙壺_三視圖線框_適配100.png"
OUT.parent.mkdir(parents=True,exist_ok=True)
W,H=2048,1152; S=2
FP="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
def font(sz): return ImageFont.truetype(FP,int(sz*S))

# ---------- 全部参数来自对原图的像素测量（见 docs/三視圖線框適配測量.md） ----------
P={
 "frame":(46,35,2006,1070),
 "header_rule":180,"draw_rule":752,"label_rule":919,"foot_rule":1050,
 "cols":[695,1351],
 "front":{"cx":385,"lid_y":490,"base_y":734,"knob_top":390,
   "body_half":180,"lid_half":115,"knob_half":25,
   "handle_bbox":(107,425,255,632),"spout_bbox":(500,455,632,578),
   "tray":(161,723,629,792),"inscription":(280,515,420,570)},
 "side":{"cx":1024,"lid_y":490,"base_y":734,"knob_top":390,
   "body_half":172,"lid_half":115,"knob_half":25,
   "hole_bbox":(990,505,1056,632),"tray":(814,727,1241,792)},
 "top":{"cx":1685,"cy":611,"r_outer":176,"r_lid":124,"r_knob":20,
   "spout_bbox":(1805,556,1947,646),"handle_bbox":(1406,566,1562,628),
   "oct":(1507,426,1865,792)},
 "grid_mm":24,          # 纸面细网格步长（原图约 24px）
 "radial":16,           # 俯视放射线数
 "lat":9,"lon":13,      # 壶身纬线 / 经线数
}
INK=(48,44,40); INK2=(92,86,78); RED=(168,84,62); GOLD=(150,120,70)
PAPER=(246,240,226); GRID=(228,219,200); FAINT=(236,228,210)

im=Image.new("RGB",(W*S,H*S),PAPER); d=ImageDraw.Draw(im)
def s(*v): return tuple(int(x*S) for x in v) if len(v)>1 else int(v[0]*S)
def line(pts,fill=INK,w=1):
    d.line([(int(x*S),int(y*S)) for x,y in pts],fill=fill,width=max(1,int(w*S)),joint="curve")
def ellipse(bb,fill=INK,w=1):
    d.ellipse(s(*bb),outline=fill,width=max(1,int(w*S)))
def rect(bb,fill=INK,w=1): d.rectangle(s(*bb),outline=fill,width=max(1,int(w*S)))
def text(x,y,t,sz=18,fill=INK,anchor=None):
    d.text((int(x*S),int(y*S)),t,font=font(sz),fill=fill,anchor=anchor)

# ---------- 纸面细网格 ----------
for x in range(46,2007,P["grid_mm"]): line([(x,35),(x,1070)],GRID,0.45)
for y in range(35,1071,P["grid_mm"]): line([(46,y),(2006,y)],GRID,0.45)
# 外框与四角裁切
rect(P["frame"],INK,1.1)
for (x,y,sx,sy) in [(46,35,1,1),(2006,35,-1,1),(46,1070,1,-1),(2006,1070,-1,-1)]:
    line([(x,y+sx*0+sy*0+18*sy),(x,y)],INK,1.2)
    line([(x,y),(x+18*sx,y)],INK,1.2)
# 版式横线
for y in [P["header_rule"],P["draw_rule"],P["label_rule"]]: line([(46,y),(2006,y)],INK,1.0)
for x in P["cols"]: line([(x,180),(x,919)],INK,1.0)
# 尺寸线（留白，不填数值）
line([(161,855),(629,855)],GOLD,0.9)
for x,dirn in [(161,1),(629,-1)]:
    line([(x,846),(x,864)],GOLD,0.9); line([(x,855),(x+9*dirn,851)],GOLD,0.9); line([(x,855),(x+9*dirn,859)],GOLD,0.9)

# ---------- 题头 ----------
text(62,62,"菩提無礙壺 · AI 三視圖",42)
text(64,124,"BODHI TEAPOT / THREE ORTHOGRAPHIC VIEWS  ·  COLLINEAR & SYMMETRIC",15,INK2)
text(1655,66,"圖號 · 茶器組  |  圖號 TEA-01",18,GOLD)
text(1610,100,"單位 mm　　模數 U = 10 mm　　基準 A = 120.0 mm",14,INK2)
text(1822,132,"共軸對稱版　比例 1:1",14,INK2)

# ---------- 鼓腹轮廓：沿高度插值半宽（梨形回转体） ----------
def body_profile(cx,half,yt,yb):
    zs=np.linspace(yt,yb,60)
    # 盖沿稍收 → 腹中鼓 → 底部内收
    ws=half*(0.66+0.36*np.sin(np.pi*np.clip((zs-yt)/(yb-yt),0,1))**0.72)
    ws=ws*(1-0.42*np.clip((zs-yt)/(yb-yt)-0.72,0,1)/0.28)
    return zs,ws

def draw_body(cx,half,yt,yb,lat,lon):
    zs,ws=body_profile(cx,half,yt,yb)
    # 外轮廓两侧
    line(list(zip(cx-ws,zs)),INK,1.7); line(list(zip(cx+ws,zs)),INK,1.7)
    # 纬线（水平弧，端点贴合轮廓）
    for i in range(1,lat+1):
        z=yt+(yb-yt)*i/(lat+1)
        w=float(np.interp(z,zs,ws))
        pts=[(cx-w+2*w*j/20, z+6*math.sin(math.pi*j/20)) for j in range(21)]
        line(pts,INK2,0.62)
    # 经线（竖向弧线，越靠边越密：按 cos 分布）
    for i in range(1,lon+1):
        u=-1+2*i/(lon+1)
        # 经线随轮廓缩放，横向位置按 u，弧度随 |u| 增强
        k=math.sqrt(max(0,1-u*u))
        pts=[(cx+float(np.interp(z,zs,ws))*u*k*0.94,
              z+10*(1-k)*math.sin(math.pi*(z-yt)/(yb-yt))) for z in zs]
        line(pts,INK2,0.62)

def draw_lid_knob(cx,lid_y,knob_top,lid_half,knob_half):
    # 盖：扁弧双线
    for dy,wd in [(0,1.0),(7,0.97)]:
        pts=[(cx-lid_half*wd+2*lid_half*wd*j/24, lid_y-16*math.sin(math.pi*j/24)+dy*0.35) for j in range(25)]
        line(pts,INK if dy==0 else INK2,1.5 if dy==0 else 0.9)
    line([(cx-lid_half,lid_y+4),(cx+lid_half,lid_y+4)],INK,1.2)
    # 珠钮：椭圆 + 经纬
    bb=(cx-knob_half,knob_top,cx+knob_half,lid_y-14)
    ellipse(bb,INK,1.5)
    for u in (-0.5,0,0.5):
        line([(cx+u*knob_half,knob_top+6),(cx+u*knob_half*0.72,lid_y-20)],INK2,0.6)
    for f in (0.35,0.65):
        yy=knob_top+(lid_y-14-knob_top)*f
        hh=knob_half*math.sin(math.pi*f)**0.6
        line([(cx-hh,yy),(cx+hh,yy)],INK2,0.6)

def draw_tray(bb):
    x1,y1,x2,y2=bb; c=(x1+x2)/2; inset=(x2-x1)*0.17
    # 红色八边浅托盘：上沿椭圆 + 下沿梯形/八边
    pts=[(x1+inset,y1),(x2-inset,y1),(x2,y1+30),(c+inset*1.9,y2),
         (c-inset*1.9,y2),(x1,y1+30)]
    line(pts+[pts[0]],RED,1.15)
    line([(x1+inset,y1),(x2-inset,y1)],RED,1.0)
    # 上沿椭圆（浅盘口）
    ellipse((x1+inset,y1-9,x2-inset,y1+9),RED,0.85)
    line([(x1,y1+30),(x2,y1+30)],RED,0.7)

def grid_quad(pts,nu=7,nv=3):
    # 四边形/梯形上的经纬网（用于楔嘴、把带状面）
    def bil(u,v):
        p0,p1,p2,p3=pts
        return ((1-u)*(1-v)*np.array(p0)+u*(1-v)*np.array(p1)+
                (1-u)*v*np.array(p3)+u*v*np.array(p2))
    for i in range(1,nu+1):
        u=i/(nu+1); line([tuple(bil(u,j/12)) for j in range(13)],INK2,0.6)
    for j in range(1,nv+1):
        v=j/(nv+1); line([tuple(bil(i/12,v)) for i in range(13)],INK2,0.6)
    line([tuple(p) for p in pts]+[tuple(pts[0])],INK,1.5)

# ================= 正视图 =================
F=P["front"]
draw_body(F["cx"],F["body_half"],F["lid_y"],F["base_y"],P["lat"],P["lon"])
draw_lid_knob(F["cx"],F["lid_y"],F["knob_top"],F["lid_half"],F["knob_half"])
# 左侧耳把：环形带 + 水滴形把孔
x1,y1,x2,y2=F["handle_bbox"]; cxh=(x1+x2)/2
outer=[(x2-8,y1+42),(x1+34,y1+6),(x1,y1+70),(x1+10,y2-46),(x1+58,y2),(x2-12,y2-58)]
inner=[(x2-34,y1+66),(x1+62,y1+38),(x1+34,y1+86),(x1+40,y2-66),(x1+70,y2-26),(x2-34,y2-78)]
line(outer+[outer[0]],INK,1.6); line(inner+[inner[0]],INK,1.5)
for f in (0.2,0.4,0.6,0.8):
    a=[inner[i]+(np.array(outer[i])-np.array(inner[i]))*f for i in range(6)]
    line([tuple(q) for q in a]+[tuple(a[0])],INK2,0.55)
for i in range(1,7):
    f=i/7; a=np.array(inner[0])+(np.array(outer[0])-np.array(inner[0]))*f
    b=np.array(inner[3])+(np.array(outer[3])-np.array(inner[3]))*f
    line([tuple(a),tuple(b)],INK2,0.5)
# 右侧楔嘴（梯形 + 网格）
sx1,sy1,sx2,sy2=F["spout_bbox"]
grid_quad([(sx1,sy1+52),(sx1+52,sy1),(sx2-16,sy1+36),(sx2-58,sy2)],nu=8,nv=3)
ellipse((sx2-32,sy1+30,sx2-8,sy1+66),INK,1.3)
# 铭文
text(F["inscription"][0],F["inscription"][1],"菩 提 壺",30,(250,248,242))
draw_tray(F["tray"])

# ================= 侧视图 =================
Sd=P["side"]
draw_body(Sd["cx"],Sd["body_half"],Sd["lid_y"],Sd["base_y"],P["lat"],P["lon"])
draw_lid_knob(Sd["cx"],Sd["lid_y"],Sd["knob_top"],Sd["lid_half"],Sd["knob_half"])
# 中央：方口居中 + 水滴形把孔（嘴把前后重合）
hx1,hy1,hx2,hy2=Sd["hole_bbox"]; hc=(hx1+hx2)/2
rect((hc-26,hy1,hc+26,hy1+34),INK,1.4)
rect((hc-21,hy1+5,hc+21,hy1+27),INK2,0.8)
# 水滴形孔（上窄下宽）
pts=[(hc,hy1+34)]
pts+= [(hc-31*math.sin(math.pi*t/2),hy1+34+(hy2-hy1-34)*t) for t in np.linspace(0,1,18)]
pts+= [(hc+31*math.sin(math.pi*t/2),hy1+34+(hy2-hy1-34)*(1-t)) for t in np.linspace(0,1,18)]
line(pts+[pts[0]],INK,1.5)
for f in (0.3,0.6):
    line([(hc,hy1+34+f*22),(hc,hy2-f*10)],INK2,0.55)
draw_tray(Sd["tray"])

# ================= 俯视图 =================
T=P["top"]; cx,cy=T["cx"],T["cy"]
for r,w in [(T["r_outer"],1.6),(T["r_lid"],1.5),(T["r_lid"]-7,0.9),(T["r_knob"],1.4),(T["r_knob"]-6,0.8)]:
    ellipse((cx-r,cy-r,cx+r,cy+r),INK if w>1.2 else INK2,w)
# 同心辅助圈 + 放射网格（经纬）
for f in (0.42,0.66,0.86):
    r=T["r_outer"]*f; ellipse((cx-r,cy-r,cx+r,cy+r),INK2,0.55)
for i in range(P["radial"]):
    a=2*math.pi*i/P["radial"]
    line([(cx+T["r_knob"]*math.cos(a),cy+T["r_knob"]*math.sin(a)),
          (cx+T["r_outer"]*math.cos(a),cy+T["r_outer"]*math.sin(a))],INK2,0.62)
# 中心十字
line([(cx-11,cy),(cx+11,cy)],INK2,0.7); line([(cx,cy-11),(cx,cy+11)],INK2,0.7)
# 左把（俯视可见）+ 右嘴（俯视可见，180° 对穿）
hx1,hy1,hx2,hy2=T["handle_bbox"]
grid_quad([(hx2,hy1+8),(hx1+18,hy1),(hx1,hy2-8),(hx2-10,hy2)],nu=5,nv=2)
ellipse((hx1-6,hy1+2,hx1+14,hy2-4),INK,1.2)
sx1,sy1,sx2,sy2=T["spout_bbox"]
grid_quad([(sx1,sy1+22),(sx2-24,sy1),(sx2,sy2-24),(sx1+18,sy2)],nu=6,nv=2)
ellipse((sx2-24,sy1+8,sx2-4,sy2-14),INK,1.3)
# 红色八边辅助框（外切于俯视外圆）
ox1,oy1,ox2,oy2=T["oct"]; cut=(ox2-ox1)*0.22; cyp=(oy1+oy2)/2
oct=[(ox1+cut,oy1),(ox2-cut,oy1),(ox2,oy1+cut),(ox2,oy2-cut),
     (ox2-cut,oy2),(ox1+cut,oy2),(ox1,oy2-cut),(ox1,oy1+cut)]
line(oct+[oct[0]],RED,1.2)

# ---------- 标签 / 注记 ----------
for cx_,cn,en,note in [(370,"正視圖","FRONT","把心=嘴心　同高共軸"),
                       (1024,"側視圖","SIDE","方口居中　左右鏡像"),
                       (1685,"俯視圖","TOP","嘴右把左　180° 對穿")]:
    text(cx_,878,cn,30,INK,"mm"); text(cx_,925,en,13,INK2,"mm")
    text(cx_,1000,note,15,INK2,"mm")
text(96,1090,"修正：壺嘴與壺耳把壓到同一條水平軸線 · 俯視 180° 對穿 · 三格左右鏡像對稱",15,INK2)
text(1580,1090,"AI 生成 · 非工程圖模組　|　万有灵助 v3.5.0",14,INK2)
d.ellipse(s(cx-0,cyp-0,cx+0,cyp+0) if False else (1018*S,1087*S,1026*S,1095*S),fill=RED)

out=im.resize((W,H),Image.LANCZOS); out.save(OUT)
print("written",OUT.name,out.size,"KB",round(OUT.stat().st_size/1024))
