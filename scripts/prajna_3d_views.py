# -*- coding: utf-8 -*-
"""万有灵助 · 般若自在烧壶「一点点配合突破」第二步：三视图 → 适量三维图

真源：第一步 `vector/般若自在烧壶_三視圖線框_適配100.png`（线描矢量语言）
     + `topology/般若自在烧壶_拓扑线框三视图.svg`（拓扑线框语言）
     + `model/dna.json` / `assumptions.json`（唯一数值源，脚本不硬编码器物尺寸）
输出 3 张（适量）：01 三维轴测线描矢量、02 三维拓扑线框、03 三视↔三维互证板。
每张同时给 .svg 真矢量与 .png，线条配色/线宽沿用两份二维真源。
复跑：python3 scripts/prajna_3d_views.py
诚实：概念级线框，非工程图纸；UNSET 未填；不新增数值。
"""
import json, math
from pathlib import Path
import numpy as np
import cairosvg
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"projects/prajna-handle-teapot/model/step02";OUT.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
A=json.loads((ROOT/"projects/prajna-handle-teapot/model/frontier/assumptions.json").read_text(encoding="utf-8"))
# 二维真源线条语言（实测自两份 SVG）
INK="#3f3e3a";CYAN="#7fa8a8";SAND="#e3d9c4";RED="#a4634f";GOLD="#a4763f";PAPER="#f7f3ea"
W,H=1400,1100

# ---------- 统一正交投影：三视 + 轴测共用同一相机族 ----------
UP=np.array([0.,0.,1.])
def cam(d,up=UP):
    d=np.asarray(d,float);d/=np.linalg.norm(d)
    up=np.asarray(up,float)
    if abs(float(np.dot(up,d)))>0.999: up=np.array([0.,1.,0.])
    u=np.cross(up,d);u/=np.linalg.norm(u);v=np.cross(d,u)
    return u,v,d
VIEWS={"front":cam((0,-1,0)),"side":cam((1,0,0)),"top":cam((0,0,1),up=(0,1,0)),
       "iso":cam((1,-1.25,0.85))}
def proj(P,C,scale=1.0,off=(0,0),flip=False):
    u,v,d=C;P=np.asarray(P,float)
    x=P@u;y=P@v
    if flip:y=-y
    return np.stack([x*scale+off[0],y*scale+off[1]],1)
def depth(P,C):
    return np.asarray(P,float)@C[2]

# ---------- 几何：全部由 dna.json 参数生成 ----------
def chamfer_outline(a,b,ch,r,n_edge,n_corner,scale=1.0):
    """削角矩形 + 顶点圆角：4 直边 + 4 斜棱面 + 8 小圆角"""
    pts=[(a-ch,b),(a,b-ch),(a,-b+ch),(a-ch,-b),(-a+ch,-b),(-a,-b+ch),(-a,b-ch),(-a+ch,b)]
    out=[]
    for i in range(8):
        p0=np.array(pts[i-1],float);p1=np.array(pts[i],float);p2=np.array(pts[(i+1)%8],float)
        for j in range(n_edge):
            out.append(tuple((p0+(p1-p0)*j/n_edge)*scale))
    return np.array(out)
def body_rings(n=26,lat=10):
    a,b=D["body_half_w"],D["body_half_d"];ch=D["chamfer"];r=D["corner_round"]
    base=chamfer_outline(a,b,ch,r,D["edge_steps"],D["corner_steps"])
    zs=np.linspace(0,D["body_height"],n)
    bulge=A["fullness_bulge"]
    rings=[]
    for z in zs:
        # 腹部微鼓（显式设计假设），肩线以上略收
        s=1+bulge*math.sin(math.pi*z/D["body_height"])
        if z>D["shoulder_z"]:s*=1-D["shoulder_taper_ratio"]*(z-D["shoulder_z"])/(D["body_height"]-D["shoulder_z"])
        rings.append(np.column_stack([base[:,0]*s,base[:,1]*s,np.full(len(base),z)]))
    return base,zs,rings
BASE,ZS,RINGS=body_rings()

def handle_curve(n=64):
    sp=D["handle_span_half"];hb=D["handle_base_z"];rise=D["handle_rise"]
    t=np.linspace(-1,1,n)
    return np.column_stack([sp*t,np.zeros(n),hb+rise*np.sqrt(np.clip(1-t*t,0,1))])
HANDLE=handle_curve()

def spout_points():
    """Z1 壶嘴核心区（第三步审核迭代）：楔形四棱台，非椭圆管。
    数值全部由 dna.json 导出，不新增器物尺寸：
      上缘沿 spout_elev_deg 仰角；下缘以更大角度上扬使断面高度 2*hh0 → 2*hh1 收缩；
      hy0 → hy1 使俯视呈收敛梯形；口平面按 spout_tip_z_bias 斜切。
    """
    x0=D["spout_root_x"];z0=D["spout_root_z"];L=D["spout_len"];e=math.radians(D["spout_elev_deg"])
    hy0,hh0=D["spout_root_half_y"],D["spout_root_half_h"]
    hy1,hh1=D["spout_tip_half_y"],D["spout_tip_half_h"]
    N=D["radial_sections"]
    sec=[]
    for k in range(N+1):
        t=(k/N)**(1+D["radial_source_radius_ratio"])   # 断面采样：指数 1+ratio 使根部间距小、向口部渐疏（真源 A3 实测）；非器物数值
        cx=x0+L*t*math.cos(e)
        zc=z0+L*t*math.sin(e)+D["spout_tip_z_bias"]*t*t
        hy=hy0+(hy1-hy0)*t
        hh=hh0+(hh1-hh0)*t
        # 上下缘不关于中心对称：上缘走 32° 轴，下缘额外上扬 hh0-hh1 的两倍 → 楔形收敛
        z_top=zc+hh
        z_bot=zc-hh+2*(hh0-hh1)*t
        corners=[np.array([cx,-hy,z_top]),np.array([cx,hy,z_top]),
                 np.array([cx,hy,z_bot]),np.array([cx,-hy,z_bot])]
        sec.append({"c":np.array([cx,0,(z_top+z_bot)/2]),"hy":hy,"hh":(z_top-z_bot)/2,
                    "t":t,"z_top":z_top,"z_bot":z_bot,"corners":corners})
    return sec
SPOUT=spout_points()
def spout_fan(n_fan=None):
    """A2+A3：24 条**贯穿式**主经线 —— 从壶身 +X 棱面出发，在根部环连续弯折，
    再沿各断面扇开直到斜切椭圆口；外加每断面一条纬线（闭合四边形）。
    真源放大图显示的正是「壶身正交经纬在腋窝 V 区弯折后扇出」，不是独立贴一个楔体。
    坐标全部由 dna.json 导出：spout_root_blend / spout_root_blend_len / radial_*。
    """
    nf=n_fan or D["radial_fan_count"]
    x0=D["spout_root_x"];z0=D["spout_root_z"]
    bl=D["spout_root_blend"];blen=D["spout_root_blend_len"]
    hy0,hh0=D["spout_root_half_y"],D["spout_root_half_h"]
    hy_s=hy0/bl;hh_s=hh0/bl
    body=[np.array([x0-blen,-hy_s,z0+hh_s]),np.array([x0-blen,hy_s,z0+hh_s]),
          np.array([x0-blen,hy_s,z0-hh_s]),np.array([x0-blen,-hy_s,z0-hh_s])]
    q=SPOUT[-1];ry,rh=D["spout_mouth_r_y"],D["spout_mouth_r_h"]
    slant=D["spout_tip_z_bias"]/max(rh,1)
    lines=[]
    for j in range(nf):
        u=j/nf*4;k=int(u)%4;f=u-int(u)
        a=body[k]*(1-f)+body[(k+1)%4]*f
        root=SPOUT[0]["corners"][k]*(1-f)+SPOUT[0]["corners"][(k+1)%4]*f
        pts=[a,root]
        for s in SPOUT[1:]:
            pts.append(s["corners"][k]*(1-f)+s["corners"][(k+1)%4]*f)
        ang=2*math.pi*j/nf
        pts.append(np.array([q["c"][0]+slant*rh*math.sin(ang),ry*math.cos(ang),q["c"][2]+rh*math.sin(ang)]))
        lines.append(pts)
    for s in SPOUT:
        lines.append(s["corners"]+[s["corners"][0]])
    return lines
FAN=spout_fan()

def junction_through_lines(n=8):
    """A2 交界带专属：少量青灰示意线，展示壶身正交网格在 x=x0-blen..x0
    的腋窝 V 区如何连续弯折进入根部环。与主经线不重复（主经线已贯穿）。"""
    x0=D["spout_root_x"];z0=D["spout_root_z"]
    bl=D["spout_root_blend"];blen=D["spout_root_blend_len"]
    hy0,hh0=D["spout_root_half_y"],D["spout_root_half_h"]
    hy_s=hy0/bl;hh_s=hh0/bl
    body=[np.array([x0-2*blen,-hy_s,z0+hh_s]),np.array([x0-2*blen,hy_s,z0+hh_s]),
          np.array([x0-2*blen,hy_s,z0-hh_s]),np.array([x0-2*blen,-hy_s,z0-hh_s])]
    out=[]
    for j in range(n):
        u=j/n*4;k=int(u)%4;f=u-int(u)
        a=body[k]*(1-f)+body[(k+1)%4]*f
        root=SPOUT[0]["corners"][k]*(1-f)+SPOUT[0]["corners"][(k+1)%4]*f
        # 两段折线：壶身网格方向（水平/竖直）→ 弯折 → 根部环，形成 V 汇聚
        mid=np.array([x0-blen,(a[1]+root[1])/2,(a[2]+root[2])/2])
        out.append([a,mid,root])
    return out
JUNCTION_LINES=junction_through_lines()

def mouth_grid_lines(n=7):
    """A1：口面内正交细网格（真源俯视开口 inner_grid_px=780，非空腔）。
    范围由 spout_mouth_r_y / spout_mouth_r_h 导出；n 为视图采样数，非器物数值。"""
    q=SPOUT[-1];ry,rh=D["spout_mouth_r_y"],D["spout_mouth_r_h"]
    slant=D["spout_tip_z_bias"]/max(rh,1);out=[]
    for i in range(1,n):
        u=-1+2*i/n
        # 横向（沿 y）与纵向（沿 rh 方向），裁剪在椭圆内
        h=ry*math.sqrt(max(0,1-u*u)); v=rh*math.sqrt(max(0,1-u*u))
        out.append([np.array([q["c"][0],-h,q["c"][2]+u*rh]),
                    np.array([q["c"][0],h,q["c"][2]+u*rh])])
        out.append([np.array([q["c"][0],u*ry,q["c"][2]-v]),
                    np.array([q["c"][0],u*ry,q["c"][2]+v])])
    return out
MOUTH_GRID=mouth_grid_lines()


# 盖圈（两层）与珠钮经纬
def circles(z,r,n=64,cy=0):
    t=np.linspace(0,2*math.pi,n+1)
    return np.column_stack([r*np.cos(t),r*np.sin(t)+cy,np.full(n+1,z)])
CIRCLES=[circles(D["lid_seat_z"],D["lid_seat_r"]),circles(D["lid_top_z"],D["lid_seat_r"]*D["lid_top_ratio"])]
def knob_lines(n=12):
    kr=D["knob_r"];z0=D["lid_top_z"];z1=D["knob_z"]+kr
    out=[]
    for i in range(n):
        a=2*math.pi*i/n
        out.append([np.array([kr*math.cos(a)*f,kr*math.sin(a)*f,z0+(z1-z0)*f]) for f in np.linspace(0,1,10)])
    for f in (0.3,0.6,0.85):
        out.append(circles(z0+(z1-z0)*f,kr*math.sqrt(1-(2*f-1)**2),32))
    return out
KNOB=knob_lines()

# ---------- SVG 基础 ----------
def head(title,sub):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
      f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
      '<g font-family="WenQuanYi Micro Hei, sans-serif">',
      f'<text x="42" y="54" font-size="30" fill="{INK}" letter-spacing="3">{title}</text>',
      f'<text x="44" y="84" font-size="14" fill="{CYAN}" letter-spacing="1">{sub}</text>',
      f'<line x1="42" y1="98" x2="{W-42}" y2="98" stroke="{SAND}" stroke-width="1"/>']
def tail(extra=""):
    return [extra,f'<text x="42" y="{H-34}" font-size="13" fill="{GOLD}">萬有靈助 · 器物造像 · 第二步　|　概念級線框 · 非工程圖紙 · UNSET 未填</text>',
      '</g></svg>']
def poly(q,color=INK,w=1.0,dash=None,close=False,op=1.0):
    s=f'<polyline points="'+" ".join(f"{x:.1f},{y:.1f}" for x,y in q)+f'" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"'
    if dash:s+=f' stroke-dasharray="{dash}"'
    if close:s+=' /><polyline points="" fill="none"/>'
    return s+'/>'
def dot(x,y,color=RED,r=3.2):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>'
def label(x,y,t,size=14,color=INK,anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{t}</text>'

def add_lines(buf,lines,C,scale,off,color,w=0.6,dash=None,flip=True):
    for L in lines:buf.append(poly(proj(L,C,scale,off,flip),color,w,dash))

# 全局版式：主图居中偏右，标注左栏
SCALE=3.15;OFF=(820,690);FLIP=True

def body_edges(C,scale,off,color=INK,w=1.3,flip=FLIP):
    b=[]
    # 轮廓：上下环 + 竖棱（8 角点）
    for k in (0,len(RINGS)-1):b.append(poly(proj(RINGS[k],C,scale,off,flip),color,w))
    for i in range(0,len(BASE),max(1,len(BASE)//8)):
        col=np.array([[RINGS[k][i][0],RINGS[k][i][1],RINGS[k][i][2]] for k in range(len(RINGS))])
        b.append(poly(proj(col,C,scale,off,flip),color,w*0.8))
    return b
def body_mesh(C,scale,off,flip=FLIP,color=CYAN,w=0.45,lat=9,lon=None):
    b=[];N=len(RINGS);lon=lon or D["radial_sections"]*2
    for k in range(1,lat):
        idx=int(k*N/(lat));b.append(poly(proj(RINGS[idx],C,scale,off,flip),color,w))
    for i in np.linspace(0,len(BASE)-1,lon,endpoint=False).astype(int):
        b.append(poly(proj(np.array([[RINGS[k][i][0],RINGS[k][i][1],RINGS[k][i][2]] for k in range(N)]),C,scale,off,flip),color,w))
    return b
def handle_lines(C,scale,off,flip=FLIP,view=None):
    """Z2 提梁（step-05 S3）：藤编握段由**表现层参数**驱动，与 3D 网格 grip_rings 分工。
    真源为密集叠环、覆盖拱顶大段；环平面垂直于提梁切线（法向 N 在 XZ 平面 + Y 前后），
    正视呈斜向短线、侧视呈横向叠线、俯视呈横向短线 —— 三态同源。"""
    b=[]
    for s in (-1,1):
        b.append(poly(proj(np.column_stack([HANDLE[:,0],np.full(len(HANDLE),s*D["handle_tube_r"]),HANDLE[:,2]]),C,scale,off,flip),INK,1.5))
    # 藤编段：垂直切线的环截面线
    t0,t1=D["vector_grip_arc_t0"],D["vector_grip_arc_t1"]
    NR=D["vector_grip_rings"];rr=D["grip_tube_r"];th=np.linspace(0,2*math.pi,20)
    for j in range(NR):
        t=t0+(t1-t0)*j/(NR-1);k=int(t*(len(HANDLE)-1))
        p=HANDLE[k];k1=min(k+1,len(HANDLE)-1);k0=max(k-1,0)
        T=HANDLE[k1]-HANDLE[k0];T/=np.linalg.norm(T)
        N=np.array([-T[2],0.,T[0]])
        ring=np.array([p+rr*(np.array([0.,1.,0.])*math.cos(a)+N*math.sin(a)) for a in th])
        b.append(poly(proj(ring,C,scale,off,flip),GOLD,0.45))
    # 藤编两端束口线（真源两端有明显收口）
    for t in (t0,t1):
        k=int(t*(len(HANDLE)-1));p=HANDLE[k]
        T=HANDLE[min(k+1,len(HANDLE)-1)]-HANDLE[max(k-1,0)];T/=np.linalg.norm(T)
        N=np.array([-T[2],0.,T[0]])
        ring=np.array([p+rr*(np.array([0.,1.,0.])*math.cos(a)+N*math.sin(a)) for a in th])
        b.append(poly(proj(ring,C,scale,off,flip),INK,0.8))
    return b
def spout_lines(C,scale,off,flip=FLIP,fan=False,view=None):
    """Z1 可见性纪律：侧视（沿 +X）壶嘴被壶身遮挡 → 必须消失。"""
    if view=="side": return []
    b=[]
    if fan:
        add_lines(b,FAN,C,scale,off,RED,0.45,flip=flip)
        # A2：交界带 V 汇聚弯折示意（主经线已贯穿，此处只补交界段）
        add_lines(b,JUNCTION_LINES,C,scale,off,CYAN,0.55,flip=flip)
    else:
        for j in (0,1,2,3):
            b.append(poly(proj([s["corners"][j] for s in SPOUT],C,scale,off,flip),INK,1.3 if j in (0,2) else 0.9))
        for k in (0,len(SPOUT)-1):
            q=SPOUT[k]
            ring=q["corners"]+[q["corners"][0]]
            b.append(poly(proj(ring,C,scale,off,flip),INK,1.2))
    # 斜切椭圆口：口环平面法向与嘴轴不垂直，x 随 sin 偏移（由 spout_tip_z_bias 导出）
    t=np.linspace(0,2*math.pi,25);q=SPOUT[-1]
    slant=D["spout_tip_z_bias"]/max(D["spout_mouth_r_h"],1)
    ring=np.column_stack([q["c"][0]+slant*D["spout_mouth_r_h"]*np.sin(t),
                          D["spout_mouth_r_y"]*np.cos(t),
                          q["c"][2]+D["spout_mouth_r_h"]*np.sin(t)])
    b.append(poly(proj(ring,C,scale,off,flip),INK,1.4))
    # A1：口面内正交细网格
    add_lines(b,MOUTH_GRID,C,scale,off,CYAN,0.45,flip=flip)
    return b
def lid_lines(C,scale,off,flip=FLIP,mesh=False):
    b=[]
    for c in CIRCLES:b.append(poly(proj(c,C,scale,off,flip),INK,1.3))
    for i in range(0,64,8):
        b.append(poly(proj([CIRCLES[0][i],CIRCLES[1][i]],C,scale,off,flip),CYAN,0.7))
    if mesh:add_lines(b,KNOB,C,scale,off,CYAN,0.5,flip=flip)
    else:
        for L in KNOB[:12:2]:b.append(poly(proj(L,C,scale,off,flip),INK,0.8))
    return b
def plaque_lines(C,scale,off,flip=FLIP,mesh=False):
    c=np.array(D["plaque_center"]);hw,hh=D["plaque_half_w"],D["plaque_half_h"]
    pts=[np.array([c[0]-hw,c[1],c[2]-hh]),np.array([c[0]+hw,c[1],c[2]-hh]),
         np.array([c[0]+hw,c[1],c[2]+hh]),np.array([c[0]-hw,c[1],c[2]+hh]),
         np.array([c[0]-hw,c[1],c[2]-hh])]
    b=[poly(proj(pts,C,scale,off,flip),INK,1.2)]
    if mesh:
        for i in range(1,6):
            x=c[0]-hw+2*hw*i/6
            b.append(poly(proj([np.array([x,c[1],c[2]-hh]),np.array([x,c[1],c[2]+hh])],C,scale,off,flip),CYAN,0.45))
        for i in range(1,9):
            z=c[2]-hh+2*hh*i/9
            b.append(poly(proj([np.array([c[0]-hw,c[1],z]),np.array([c[0]+hw,c[1],z])],C,scale,off,flip),CYAN,0.45))
    return b
def lug_lines(C,scale,off,flip=FLIP,view=None):
    """Z2 挂耳（step-05 S3）：真源为水滴/叶形环 + 竖向柱脚；侧视两挂耳重合成半圆。
    叶形/柱脚尺寸全部由 lug_ring_r / lug_tube_r / handle_tube_r / vector_lug_leaf_ratio 导出。"""
    b=[]
    R=D["lug_ring_r"];tube=D["lug_tube_r"];hb=D["handle_base_z"]
    leaf_h=2*R*D["vector_lug_leaf_ratio"]
    if view=="side":
        # 侧视：两挂耳前后重合为一个圆环（真源侧视提梁底部半圆），只画一次
        t=np.linspace(0,2*math.pi,24)
        b.append(poly(proj(np.column_stack([R*np.cos(t),np.zeros(24),hb+R*np.sin(t)]),C,scale,off,flip),INK,1.1))
        return b
    for s in (-1,1):
        cx=s*D["handle_span_half"]
        if view=="top":
            # 俯视：两端卷曲螺旋（真源 top_view_curl_ink_px=1554），平面 XY 内收
            a=np.linspace(0,2*math.pi*1.4,30)
            r=R*(1-0.55*a/(2*math.pi*1.4))
            b.append(poly(proj(np.column_stack([cx+r*np.cos(a),r*np.sin(a),np.full(30,hb)]),C,scale,off,flip),INK,0.9))
            continue
        # 叶形：左右两条曲线自底部汇于上方尖点
        for sg in (-1,1):
            u=np.linspace(0,1,22)
            z=hb-R+(leaf_h)*u
            w=R*(1-u**1.6)
            b.append(poly(proj(np.column_stack([cx+sg*w,np.full(22,0),z]),C,scale,off,flip),INK,1.1))
        # 内部环孔（下半圆）
        a=np.linspace(math.pi,2*math.pi,18)
        b.append(poly(proj(np.column_stack([cx+tube*np.cos(a),np.zeros(18),hb-R+tube*0.4+tube*np.sin(a)]),C,scale,off,flip),CYAN,0.7))
        # 竖向柱脚：自叶底向下延伸 handle_tube_r*2
        for sg in (-1,1):
            b.append(poly(proj([np.array([cx+sg*tube,0,hb-R]),
                                np.array([cx+sg*tube,0,hb-R-2*D["handle_tube_r"]])],C,scale,off,flip),INK,1.0))
    return b

def render(name,svg):
    p=OUT/name;p.write_text("\n".join(svg),encoding="utf-8")
    cairosvg.svg2png(bytestring="\n".join(svg).encode("utf-8"),write_to=str(p.with_suffix(".png")),output_width=W,output_height=H)
    return p

# ============ 01 三维轴测线描矢量图 ============
C=VIEWS["iso"]
s=head("般若自在燒壺 · 三維軸測線描矢量圖","STEP 02 / 01　|　由三視圖線描矢量真源升維　|　同等軸測相機 · 深墨輪廓 + 青灰基準線")
s+=body_edges(C,SCALE,OFF)+handle_lines(C,SCALE,OFF)+spout_lines(C,SCALE,OFF,view="iso")+lid_lines(C,SCALE,OFF)+plaque_lines(C,SCALE,OFF)+lug_lines(C,SCALE,OFF,view="iso")
# 基准/尺寸线（沿用二维真源语言）
axis=np.array([[-90,0,0],[95,0,0]]);s.append(poly(proj(axis,C,SCALE,OFF,FLIP),CYAN,0.7,"6 5"))
zax=np.array([[0,0,-8],[0,0,205]]);s.append(poly(proj(zax,C,SCALE,OFF,FLIP),CYAN,0.7,"6 5"))
# 标注引线
notes=[("橢圓拱提梁 · 三態之拱環",HANDLE[len(HANDLE)//2],(80,200)),
       ("+X 楔形壺嘴 · 斜切橢圓口",SPOUT[-1]["c"],(80,270)),
       ("削角八棱壺身 · 腹部微鼓",np.array([0,-D["body_half_d"],D["body_height"]*0.5]),(80,340)),
       ("蓋座 / 珠鈕",np.array([0,0,D["knob_z"]]),(80,410)),
       ("腹面橢圓銘牌",np.array(D["plaque_center"]),(80,480))]
for t,p,at in notes:
    q=proj([p],C,SCALE,OFF,FLIP)[0]
    s.append(poly([at,(at[0]+360,at[1]-6),q],CYAN,0.6,"3 4"));s.append(dot(*q));s.append(label(at[0],at[1]-10,t,15))
s.append(label(80,600,"手性：spout = +X，提梁平面 Y0（前後對稱）",14,RED))
s.append(label(80,632,"數值全部讀自 dna.json / assumptions.json，未新增任何尺寸",13,GOLD))
s+=tail();render("01_三維軸測_線描矢量.svg",s)

# ============ 02 三维拓扑线框图 ============
s=head("般若自在燒壺 · 三維拓撲線框圖","STEP 02 / 02　|　由拓撲線框三視圖真源升維　|　經緯網 + 放射拓撲 + 表現層藤編疊環")
s+=body_edges(C,SCALE,OFF,color=INK,w=1.1)+body_mesh(C,SCALE,OFF)+handle_lines(C,SCALE,OFF)
s+=spout_lines(C,SCALE,OFF,fan=True,view="iso")+lid_lines(C,SCALE,OFF,mesh=True)+plaque_lines(C,SCALE,OFF,mesh=True)+lug_lines(C,SCALE,OFF,view="iso")
s.append(label(80,200,f'壺身經緯：{len(BASE)} 輪廓點 × {len(RINGS)} 斷面',14,CYAN))
s.append(label(80,232,f'嘴部放射拓撲：{D["radial_fan_count"]} 經線 × {len(SPOUT)} 斷面',14,RED))
s.append(label(80,264,f'藤編：線描 {D["vector_grip_rings"]} 圈 / 網格 {D["grip_rings"]} 圈（Nyquist 分工）',14,GOLD))
s.append(label(80,296,"提梁三態：正視拱環 / 側視豎桿 / 俯視橫帶",14,INK))
s+=tail();render("02_三維_拓撲線框.svg",s)

# ============ 03 三视 ↔ 三维互证板 ============
s=head("般若自在燒壺 · 三視與三維互證板","STEP 02 / 03　|　同一幾何 · 四台正交相機 · 收口互證（不舖開渲染 / 材質 / 工程圖）")
cells=[("正視 FRONT","front",(340,360)),("側視 SIDE","side",(1040,360)),
       ("俯視 TOP","top",(340,850)),("三維軸測 ISO","iso",(1040,850))]
for title,key,(ox,oy) in cells:
    sc=1.55 if key!="iso" else 1.62
    cv=VIEWS[key]
    s.append(f'<rect x="{ox-300}" y="{oy-235}" width="600" height="470" fill="none" stroke="{SAND}" stroke-width="1"/>')
    s.append(label(ox-286,oy-208,title,18,GOLD))
    fl=True
    for L in body_edges(cv,sc,(ox,oy+40),w=1.0,flip=fl):s.append(L)
    for L in handle_lines(cv,sc,(ox,oy+40),flip=fl,view=key):s.append(L)
    for L in spout_lines(cv,sc,(ox,oy+40),flip=fl,view=key):s.append(L)
    for L in lid_lines(cv,sc,(ox,oy+40),flip=fl):s.append(L)
    for L in plaque_lines(cv,sc,(ox,oy+40),flip=fl):s.append(L)
    for L in lug_lines(cv,sc,(ox,oy+40),flip=fl,view=key):s.append(L)
    # 关键对应点：珠钮、嘴口、提梁顶、壶底中心
    KP=[np.array([0,0,D["knob_z"]]),SPOUT[-1]["c"],HANDLE[len(HANDLE)//2],np.array([0,0,0])]
    for p in KP:
        q=proj([p],cv,sc,(ox,oy+40),fl)[0];s.append(dot(*q,r=2.6))
# 数值口径（由门读出后写入，此处仅标文字）
s.append(label(42,1020,"四台相機共用同一組 dna.json 幾何；反投影包圍盒、三視等高、提梁三態與手性由 step02_gate.py 逐項校驗",13,CYAN))
s+=tail();render("03_三視與三維互證板.svg",s)

M={"version":"step-02","name":"自在烧壶 三视图 → 适量三维图",
 "truth":["projects/prajna-handle-teapot/vector/般若自在烧壶_三視圖線框_適配100.png",
          "projects/prajna-handle-teapot/topology/般若自在烧壶_拓扑线框三视图.svg",
          "projects/prajna-handle-teapot/model/dna.json"],
 "outputs":["01_三維軸測_線描矢量.svg","02_三維_拓撲線框.svg","03_三視與三維互證板.svg"],
 "count":3,"ratio":"3 视 → 3 相位（线描轴测 / 拓扑线框 / 互证收口）；不铺开渲染、材质、工程图",
 "camera":{k:[round(float(x),4) for x in c[2]] for k,c in VIEWS.items()},
 "scale":SCALE,"line_palette":[INK,CYAN,SAND,RED,GOLD],
 "geometry":{"body_outline_points":len(BASE),"body_sections":len(RINGS),"handle_samples":len(HANDLE),
   "spout_sections":len(SPOUT),"spout_fan_lines":len(FAN),"grip_rings":D["grip_rings"]},
 "honesty":"概念级线框，非工程图纸；数值全部读自 dna/assumptions，未新增；UNSET 未填",
 "z1_spout_iteration":"第三步：椭圆管 → 楔形四棱台 + 根部 V 汇聚 + 斜切椭圆口 + 侧视消失",
 "z1_aspects":"深化（S1→S5 重跑）：A1 口面内网格 / A2 交界带 V 汇聚与连续弯折 / A3 贯穿式拓扑经线",
 "z2_step05":"提梁核心区：表现层密集藤编叠环 + 叶形挂耳柱脚 + 侧视重合半圆；Z1 冻结",
 "geometry_extra":{"junction_fold_lines":len(JUNCTION_LINES),"mouth_grid_lines":len(MOUTH_GRID),
   "fan_meridians_through_body":True,
   "z2_vector_grip_rings":len([1 for _ in range(D["vector_grip_rings"])]),
   "z2_lug_leaf":True}}
(ROOT/"runs/wireframe/prajna_step02.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"count":3,"files":[p.name for p in sorted(OUT.glob('*.svg'))],
 "geometry":M["geometry"],"camera":M["camera"]},ensure_ascii=False,indent=1))
