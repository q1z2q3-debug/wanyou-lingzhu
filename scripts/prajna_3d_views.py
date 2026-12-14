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
    """削角矩形 + 顶点圆角：4 直边面 + 4 斜棱面 + 8 圆角。
    step-10 S3：**r 与 n_corner 首次真正参与几何**（V3 / R43「声明即须使用」）：
      每个角沿入射/出射边各退 r，用二次贝塞尔圆弧平滑 n_corner 点；
      直边面与斜棱面各取 n_edge 点；圆角中点即面与面交界棱。
    返回 (points, face_idx)，face_idx 为 8 个圆角段中点的索引。
    """
    pts=[np.array(q,float) for q in [(a-ch,b),(a,b-ch),(a,-b+ch),(a-ch,-b),
        (-a+ch,-b),(-a,-b+ch),(-a,b-ch),(-a+ch,b)]]
    info=[]
    for i in range(8):
        p0,p1,p2=pts[i-1],pts[i],pts[(i+1)%8]
        e_in=(p1-p0)/np.linalg.norm(p1-p0);e_out=(p2-p1)/np.linalg.norm(p2-p1)
        rr=min(r,0.45*np.linalg.norm(p1-p0),0.45*np.linalg.norm(p2-p1))
        info.append((p1-rr*e_in,p1,p1+rr*e_out))
    out=[]
    for i in range(8):
        A,p1,B=info[i];prevB=info[i-1][2]
        for j in range(n_edge):
            out.append((prevB+(A-prevB)*j/n_edge)*scale)
        for j in range(n_corner):
            u=(j+0.5)/n_corner
            out.append(((1-u)**2*A+2*(1-u)*u*p1+u*u*B)*scale)
    idx=[i*(n_edge+n_corner)+n_edge+n_corner//2 for i in range(8)]
    return np.array(out),idx
def body_rings(n=26,lat=10):
    a,b=D["body_half_w"],D["body_half_d"];ch=D["chamfer"];r=D["corner_round"]
    base,face_idx=chamfer_outline(a,b,ch,r,D["edge_steps"],D["corner_steps"])
    cap=1-D["shoulder_taper_ratio"]
    # 肩段目标轮廓：收窄后的削角矩形（同点数、同面组结构）
    target,_=chamfer_outline(a*cap,b*cap,ch*cap,r*cap,D["edge_steps"],D["corner_steps"])
    zs=np.linspace(0,D["body_height"],n)
    bulge=A["fullness_bulge"]
    rings=[]
    for z in zs:
        if z>D["shoulder_z"]:
            # V6：肩段由 base→target **逐点线性插值**，每条棱独立斜向盖沿对应角点
            u=(z-D["shoulder_z"])/(D["body_height"]-D["shoulder_z"])
            xy=base[:,:2]*(1-u)+target[:,:2]*u
        else:
            s=1+bulge*math.sin(math.pi*z/D["body_height"])
            xy=base[:,:2]*s
        rings.append(np.column_stack([xy[:,0],xy[:,1],np.full(len(base),z)]))
    return base,zs,rings,face_idx
BASE,ZS,RINGS,FACE_IDX=body_rings()

def handle_curve(n=64):
    sp=D["handle_span_half"];hb=D["handle_base_z"];rise=D["handle_rise"]
    t=np.linspace(-1,1,n)
    return np.column_stack([sp*t,np.zeros(n),hb+rise*np.sqrt(np.clip(1-t*t,0,1))])
HANDLE=handle_curve()

def spout_points():
    """Z1 椭圆接触面（step-08）：**壶嘴与壶体接触的面是椭圆**。
    用户指导：正视图定椭圆的**长**、俯视图定**宽**、两视合定**位置**。
      长 = Z 半轴 rn(0) = spout_root_half_h（正视根部弧 127px / 382px·H0/2）
      宽 = Y 半轴 ry(0) = spout_root_half_y（俯视接触面 108px / 486px·B/2）
      位置 = (x=+X 肩棱面, y=俯视中心, z=正视根部中心)
    椭圆位于 +X 肩棱面（YZ 平面，basis_n=Z）；沿轴向上斜出时
    ry/rn 渐变到相等（**圆断面**，R40）、断面平面渐变到垂直于轴；
    口部由斜切平面切圆管得椭圆口。三视共用同一几何 + 同一 proj。
    """
    x0=D["spout_root_x"];z0=D["spout_root_z"];L=D["spout_len"];e=math.radians(D["spout_elev_deg"])
    ry0,rn0=D["spout_root_half_y"],D["spout_root_half_h"]
    ry1,rn1=D["spout_tip_half_y"],D["spout_tip_half_h"]
    N=D["radial_sections"];M=D["radial_fan_count"]
    T=np.array([math.cos(e),0.,math.sin(e)])
    Y=np.array([0.,1.,0.]);Z=np.array([0.,0.,1.]);Nv=np.array([-math.sin(e),0.,math.cos(e)])
    sec=[]
    for k in range(N+1):
        t=(k/N)**(1+D["radial_source_radius_ratio"])
        c=np.array([x0+L*t*math.cos(e),0.,z0+L*t*math.sin(e)+D["spout_tip_z_bias"]*t*t])
        ry=ry0+(ry1-ry0)*t;rn=rn0+(rn1-rn0)*t
        bn=Z*(1-t)+Nv*t;bn/=np.linalg.norm(bn)
        th=np.linspace(0,2*math.pi,M,endpoint=False)
        ring=[c+ry*(Y*math.cos(u))+rn*(bn*math.sin(u)) for u in th]
        zs=[q[2] for q in ring]
        corners=[ring[0],ring[M//4],ring[M//2],ring[3*M//4]]
        sec.append({"c":c,"ry":ry,"rn":rn,"r":rn,"ring":ring,"corners":corners,"t":t,
                    "z_top":max(zs),"z_bot":min(zs),
                    "axis":T,"basis_y":Y,"basis_n":bn})
    return sec
SPOUT=spout_points()
def spout_fan(n_fan=None):
    """三维认知拓扑：24 条**贯穿式**经线，轨迹连续可循。
    领圈外环（放大圆环）→ 根部环（圆形断面与棱面相交的椭圆环）→ 各断面圆环 → 斜切椭圆口环。
    外加每断面一条纬线（闭合**圆环**，不是四边形）。
    全部坐标由 dna.json 导出：spout_root_blend / spout_root_blend_len / radial_*。
    """
    nf=n_fan or D["radial_fan_count"]
    x0=D["spout_root_x"];z0=D["spout_root_z"];e=math.radians(D["spout_elev_deg"])
    bl=D["spout_root_blend"];blen=D["spout_root_blend_len"]
    T=np.array([math.cos(e),0.,math.sin(e)]);Y=np.array([0.,1.,0.]);Nv=np.array([-math.sin(e),0.,math.cos(e)])
    ry0=SPOUT[0]["ry"];rn0=SPOUT[0]["rn"];c0=SPOUT[0]["c"]
    # 领圈外环：沿嘴轴向壶身后退 blen、椭圆两半轴各放大 1/bl → **椭圆领圈**
    cb=c0-blen*T;rby=ry0/bl;rbn=rn0/bl
    b0=SPOUT[0]["basis_n"]
    body_ring=[cb+rby*(Y*math.cos(2*math.pi*j/nf))+rbn*(b0*math.sin(2*math.pi*j/nf)) for j in range(nf)]
    q=SPOUT[-1];ry,rh=D["spout_mouth_r_y"],D["spout_mouth_r_h"]
    slant=D["spout_tip_z_bias"]/max(rh,1)
    lines=[]
    for j in range(nf):
        pts=[body_ring[j]]
        for s in SPOUT:
            pts.append(s["ring"][j])
        ang=2*math.pi*j/nf
        # 斜切椭圆口环上的点（圆管与斜切平面相交）
        pts.append(np.array([q["c"][0]+slant*rh*math.sin(ang),ry*math.cos(ang),q["c"][2]+rh*math.sin(ang)]))
        lines.append(pts)
    for s in SPOUT:
        lines.append(s["ring"]+[s["ring"][0]])
    return lines
FAN=spout_fan()

def junction_through_lines(n=8):
    """环形交界带：8 条青灰示意线，展示壶身棱面正交网格在腋窝 V 区
    连续弯折进入**根部环**（圆形断面与棱面相交的椭圆领圈）。与主经线不重复。"""
    e=math.radians(D["spout_elev_deg"]);bl=D["spout_root_blend"];blen=D["spout_root_blend_len"]
    T=np.array([math.cos(e),0.,math.sin(e)]);Y=np.array([0.,1.,0.]);Nv=np.array([-math.sin(e),0.,math.cos(e)])
    s0=SPOUT[0];c0=s0["c"];ry0=s0["ry"];rn0=s0["rn"]
    cb=c0-2*blen*T;rby=ry0/bl;rbn=rn0/bl;b0=s0["basis_n"]
    out=[]
    for j in range(n):
        u=2*math.pi*j/n
        a=cb+rby*(Y*math.cos(u))+rbn*(b0*math.sin(u))
        root=c0+ry0*(Y*math.cos(u))+rn0*(b0*math.sin(u))
        mid=c0-blen*T+rby*(Y*math.cos(u))+rbn*(b0*math.sin(u))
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


# ---------- Z4 盖座 / 珠钮（step-11 S3）----------
# 四环：盖板下沿、盖板上沿（薄双线）、粗圈、内圈；半径由俯视同心圆组定（C1）。
# 珠钮为**整球**经纬，球心 z=knob_z（C2 正视定高出盖沿量）；双孔为 YZ 平面圆环（C3 侧视）。
def circles(z,r,n=64,cy=0):
    t=np.linspace(0,2*math.pi,n+1)
    return np.column_stack([r*np.cos(t),r*np.sin(t)+cy,np.full(n+1,z)])
CIRCLES=[circles(D["lid_seat_z"],D["lid_seat_r"]),
         circles(D["lid_top_z"],D["lid_seat_r"]),
         circles(D["lid_top_z"],D["lid_seat_r"]*D["lid_top_ratio"]),
         circles(D["lid_top_z"],D["lid_inner_r"])]
def disc_yz(x,y,z,r,n=24):
    t=np.linspace(0,2*math.pi,n+1)
    return np.column_stack([np.full(n+1,x),r*np.cos(t)+y,r*np.sin(t)+z])
def lid_vent_holes():
    """C3 侧视双孔：环平面为 YZ，x 由肩面收窄公式派生（不新增器物尺寸）。"""
    z=D["lid_vent_hole_z"];u=(z-D["shoulder_z"])/(D["body_height"]-D["shoulder_z"])
    x=D["body_half_w"]*(1-D["shoulder_taper_ratio"]*u)
    return [disc_yz(x,sg*D["lid_vent_hole_dx"],z,D["lid_vent_hole_r"])
            for sg in (-1,1)]
VENT_HOLES=lid_vent_holes()
def knob_lines(n=12):
    """整球经纬：n 条子午线 + 3 个纬圈；球心 (0,0,knob_z)、半径 knob_r。
    正视/侧视投影为完整圆（C2），俯视只取纬圈避免放射线污染。"""
    kr=D["knob_r"];zc=D["knob_z"];out=[]
    for i in range(n):
        a=2*math.pi*i/n
        out.append([np.array([kr*math.sin(ph)*math.cos(a),kr*math.sin(ph)*math.sin(a),
                              zc+kr*math.cos(ph)]) for ph in np.linspace(0,math.pi,20)])
    for f in (0.25,0.5,0.75):
        z=zc+kr*(1-2*f);r=kr*math.sqrt(max(0,1-(1-2*f)**2))
        out.append(circles(z,r,32))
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
    # Z6 交付前自查：左下尾注与俯视格下方标签重叠 → 改右下对齐（三张版式统一）
    return [extra,f'<text x="{W-42}" y="{H-14}" font-size="13" fill="{GOLD}" text-anchor="end">萬有靈助 · 器物造像 · 第二步　|　概念級線框 · 非工程圖紙 · UNSET 未填</text>',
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
    for i in FACE_IDX:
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
def ring_yz(y0,z0,r,n=32):
    """侧视表现层：YZ 平面圆（side 相机的投影面），proj 后仍是圆。"""
    th=np.linspace(0,2*math.pi,n+1)
    return np.column_stack([np.full(n+1,0.),y0+r*np.cos(th),z0+r*np.sin(th)])
def handle_side_overlay(C,scale,off,flip=FLIP):
    """step-17 S3 · 侧视（新有效真源：拱門方形鑄鐵壺三視圖 + 标注版耳厚）：
    豎桿雙線 + **頂部粗藤管密環** + 中段 **U 形環（提梁穿孔）**
    + 下方 **葉形耳** + 葉頂 **圓口**；杆脚圆盘束口保留。
    全部为视图专属表现层（YZ 伪三维点走 proj），**不改 HANDLE 三维本体**；
    侧视挂耳由本函数承载，lug_lines(side) 仍返回空以免重复绘制。
    """
    rh=D["vector_side_rod_halfw"];rc=D["vector_side_collar_r"];rs=D["vector_side_seat_r"]
    z0=D["lid_top_z"];zc=z0+D["vector_side_collar_above_lid"]
    zs=z0-D["vector_side_seat_below_lid"];zt=zc+D["vector_side_rod_above_collar"]
    gw=D["vector_side_grip_halfw"];NR=D["vector_side_grip_rings"]
    UR=D["vector_side_u_ring_r"];LW=D["vector_side_leaf_halfw"];LH=D["vector_side_leaf_halfh"]
    MR=D["vector_side_round_mouth_r"]
    GZ0=z0+D["vector_side_grip_z0"];GZ1=z0+D["vector_side_grip_z1"]
    UZ=z0+D["vector_side_u_z"];LZ=z0+D["vector_side_leaf_z"];MZ=z0+D["vector_side_mouth_z"]
    b=[]
    # 竖杆双线（下半细杆）
    for sgn in (-1,1):
        b.append(poly(proj(np.array([[0.,sgn*rh,zs],[0.,sgn*rh,zt]]),C,scale,off,flip),INK,1.5))
    # 顶部粗藤管：双线外廓 + 密环截面线
    gz0,gz1=GZ0,GZ1
    for sgn in (-1,1):
        b.append(poly(proj(np.array([[0.,sgn*gw,gz0],[0.,sgn*gw,gz1]]),C,scale,off,flip),INK,1.3))
    for i in range(NR):
        z=gz0+(gz1-gz0)*i/(NR-1)
        b.append(poly(proj(np.array([[0.,-gw,z],[0.,gw,z]]),C,scale,off,flip),GOLD,0.5))
    # 杆上圆盘束口 + 杆脚圆座
    b.append(poly(proj(ring_yz(0,zc,rc),C,scale,off,flip),INK,1.2))
    b.append(poly(proj(ring_yz(0,zs,rs),C,scale,off,flip),INK,1.2))
    # U 形环（提梁穿挂耳）：两侧竖边 + 顶部半圆，位于盖面之上
    uz=UZ
    th=np.linspace(0,math.pi,20)
    b.append(poly(proj(np.column_stack([np.zeros(20),UR*np.cos(th),uz+UR*np.sin(th)*0.55]),C,scale,off,flip),INK,1.2))
    for sgn in (-1,1):
        b.append(poly(proj(np.array([[0.,sgn*UR,uz],[0.,sgn*UR,uz-UR*1.5]]),C,scale,off,flip),INK,1.2))
    # 叶形耳（下方水滴/椭圆叶）+ 顶部圆口
    lz=LZ
    th2=np.linspace(0,2*math.pi,40)
    b.append(poly(proj(np.column_stack([np.zeros(40),LW*np.cos(th2),lz+LH*np.sin(th2)]),C,scale,off,flip),INK,1.1))
    b.append(poly(proj(np.column_stack([np.zeros(25),MR*np.cos(np.linspace(0,2*math.pi,25)),
        MZ+MR*np.sin(np.linspace(0,2*math.pi,25))]),C,scale,off,flip),CYAN,0.9))
    return b
def handle_top_overlay(C,scale,off,flip=FLIP):
    """step-14 S3 · H2 俯视（step-17 按新有效真源升级）：
    **直帶**（sag=0，重心变化 <14px）+ 33 圈密集環紋覆蓋 0.96 跨 + 兩端渦卷掛耳。
    屏幕坐標繪製（同 Z6 版式層先例）；帶與藤編為各視真源語言，非三維本體投影。
    """
    q0=proj(np.array([[0.,0.,0.]]),C,scale,off,flip)[0]
    half=D["handle_span_half"];gfrac=D["vector_handle_top_grip_frac"]
    sag=D["vector_handle_top_sag"];bh=D["vector_handle_top_belt_half"]
    yoff=D["vector_handle_top_belt_offset"]   # 带整体上移，露出版心珠钮圆（真源/实物一致）
    NR=D["vector_handle_top_rings"]
    b=[]
    # 两条弧带边界（细线，从一端挂耳连到另一端）
    u=np.linspace(-1,1,60)
    arc=sag*np.sqrt(np.clip(1-u*u,0,1))
    for sgn in (-1,1):
        b.append(poly(np.column_stack([q0[0]+u*half*scale,
            q0[1]-yoff*scale-arc*scale+sgn*bh*scale]),INK,1.1))
    # 38 圈藤编：沿弧带法向的短截面线，只覆盖中段 0.57 跨
    for i in range(NR):
        uu=-1+2*i/(NR-1);x=uu*gfrac*half
        a=sag*np.sqrt(max(0,1-(x/half)**2))
        yy=q0[1]-yoff*scale-a*scale
        b.append(poly([(q0[0]+x*scale,yy-bh*scale),
                       (q0[0]+x*scale,yy+bh*scale)],GOLD,0.55))
    return b
def handle_lines(C,scale,off,flip=FLIP,view=None):
    """Z2 提梁（step-05 S3 / step-14 复门 / **step-16 升级**）：
    **正视图/ISO/默认**沿用三维本体 HANDLE 的 proj 拱环；
    step-16 升级：藤编覆盖 0.7975 跨、48 圈密环，**中间粗管 / 两端细黑杆**分段表达
    （真源 + 四张实物图一致），两端保留束口。
    **侧视/俯视**仍走 step-14 视图专属表现层（不继承正视通过状态）。
    """
    if view=="side":return handle_side_overlay(C,scale,off,flip)
    if view=="top":return handle_top_overlay(C,scale,off,flip)
    b=[]
    t0,t1=D["vector_grip_arc_t0"],D["vector_grip_arc_t1"]
    NR=D["vector_grip_rings"];rr=D["grip_tube_r"];tr=D["handle_tube_r"]
    th=np.linspace(0,2*math.pi,20)
    # 分段管径：裸露段细杆（±tr）、藤编段粗管（±rr）
    seg=[(0.0,t0,tr),(t0,t1,rr),(t1,1.0,tr)]
    for ta,tb,rad in seg:
        idx=np.linspace(int(ta*(len(HANDLE)-1)),int(tb*(len(HANDLE)-1)),max(6,int((tb-ta)*40)+6)).astype(int)
        for sg in (-1,1):
            b.append(poly(proj(np.column_stack([HANDLE[idx,0],np.full(len(idx),sg*rad),HANDLE[idx,2]]),C,scale,off,flip),INK,1.5))
    # 藤编段：垂直切线的环截面线（48 圈密排）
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
    """Z1 可见性纪律：侧视（沿 +X）壶嘴被壶身遮挡 → 必须消失。
    三维认知：无论 front/top/iso，画的都是**同一组圆形断面几何**经 proj 后的投影面。"""
    if view=="side": return []
    b=[]
    if fan:
        add_lines(b,FAN,C,scale,off,RED,0.45,flip=flip)
        add_lines(b,JUNCTION_LINES,C,scale,off,CYAN,0.55,flip=flip)
    else:
        # 圆形锥台的外轮廓 = 上下两条母线（断面圆在 Z 向的两个极值点）
        for sg in (1,-1):
            b.append(poly(proj([s["c"]+sg*s["rn"]*s["basis_n"] for s in SPOUT],C,scale,off,flip),INK,1.3))
        # 根部环（环形交界）与口部环：闭合圆环
        for k in (0,len(SPOUT)-1):
            q=SPOUT[k]
            b.append(poly(proj(q["ring"]+[q["ring"][0]],C,scale,off,flip),INK,1.2))
        # 少量辅助经线：同一三维断面环的其余采样角，投影面上仍可循迹
        M=D["radial_fan_count"]
        for j in range(M//8,M,M//8):
            b.append(poly(proj([s["ring"][j] for s in SPOUT],C,scale,off,flip),CYAN,0.45))
    # 斜切椭圆口：斜切平面切圆管 → 椭圆口环；x 随 sin 偏移由 spout_tip_z_bias 导出
    t=np.linspace(0,2*math.pi,25);q=SPOUT[-1]
    slant=D["spout_tip_z_bias"]/max(D["spout_mouth_r_h"],1)
    ring=np.column_stack([q["c"][0]+slant*D["spout_mouth_r_h"]*np.sin(t),
                          D["spout_mouth_r_y"]*np.cos(t),
                          q["c"][2]+D["spout_mouth_r_h"]*np.sin(t)])
    b.append(poly(proj(ring,C,scale,off,flip),INK,1.4))
    # A1：口面内正交细网格
    add_lines(b,MOUTH_GRID,C,scale,off,CYAN,0.45,flip=flip)
    return b
def lid_lines(C,scale,off,flip=FLIP,mesh=False,view=None):
    b=[]
    # 交付前自查（step-11）：真源俯视粗圈为粗线、其余细线；环线粗细分级
    widths=[1.1,1.1,1.8,1.0]
    for j,c in enumerate(CIRCLES):b.append(poly(proj(c,C,scale,off,flip),INK,widths[j]))
    # 盖板薄双线短竖线：俯视两环投影重合，短竖线不可见（R40 可见性）→ 俯视不画
    if view!="top":
        for i in range(0,64,8):
            b.append(poly(proj([CIRCLES[0][i],CIRCLES[1][i]],C,scale,off,flip),CYAN,0.7))
    meridians=KNOB[:12];latitudes=KNOB[12:]
    if view=="top":
        meridians=[]     # 俯视不画子午线（真源珠钮只有圆环）
    if mesh:
        add_lines(b,latitudes,C,scale,off,CYAN,0.5,flip=flip)
        add_lines(b,meridians,C,scale,off,CYAN,0.5,flip=flip)
    else:
        for L in meridians[::2]:b.append(poly(proj(L,C,scale,off,flip),INK,0.8))
        for L in latitudes[::2]:b.append(poly(proj(L,C,scale,off,flip),INK,0.6))
    for h in VENT_HOLES:b.append(poly(proj(h,C,scale,off,flip),INK,0.9))
    return b
def plaque_lines(C,scale,off,flip=FLIP,mesh=False,view=None):
    """Z5 铭牌（step-12 S3）：**胶囊形**外框 + 竖排六字，贴在 -Y 直边面。
    真源正视：x217..270 / y450..630，中部两竖边等距、上下端半宽收窄 → 长圆（胶囊），
    非矩形亦非纯椭圆；端半径 = 半宽。中心 (x,z) 由正视定、归一到 B/H0。
    可见性：front / iso 可见，side / top 被壶身遮挡消失（R40）。
    """
    if view in ("side","top"):return []
    c=np.array(D["plaque_center"]);hw,hh=D["plaque_half_w"],D["plaque_half_h"]
    zt,zt_b=c[2]+hh-hw,c[2]-hh+hw
    th=np.linspace(0,math.pi,14)
    pts=[np.array([c[0]+hw*math.cos(u),c[1],zt+hw*math.sin(u)]) for u in th]
    pts.append(np.array([c[0]-hw,c[1],zt_b]))
    pts += [np.array([c[0]+hw*math.cos(u),c[1],zt_b+hw*math.sin(u)]) for u in np.linspace(math.pi,2*math.pi,14)]
    pts.append(pts[0])
    b=[poly(proj(pts,C,scale,off,flip),INK,1.2)]
    if mesh:
        # 内部细网格裁剪在胶囊边界内（横竖端点按端圆弧收缩）
        for i in range(1,6):
            x=c[0]-hw+2*hw*i/6
            dz=hw*math.sqrt(max(0,1-((x-c[0])/hw)**2))
            b.append(poly(proj([np.array([x,c[1],zt_b-dz]),np.array([x,c[1],zt+dz])],C,scale,off,flip),CYAN,0.4))
        for i in range(1,9):
            z=c[2]-hh+2*hh*i/9
            if z>zt:half=hw*math.sqrt(max(0,1-((z-zt)/hw)**2))
            elif z<zt_b:half=hw*math.sqrt(max(0,1-((z-zt_b)/hw)**2))
            else:half=hw
            b.append(poly(proj([np.array([c[0]-half,c[1],z]),np.array([c[0]+half,c[1],z])],C,scale,off,flip),CYAN,0.4))
    return b
def plaque_text(C,scale,off,flip=FLIP,view=None):
    """Z5 六字竖排：字心由 plaque_center + plaque_char_pitch 等距导出（与真源谷点同源）。
    文字为 SVG <text> 近似复刻，非字形转曲；iso 斜投影下字形不随面倾斜（诚实边界）。"""
    if view in ("side","top"):return []
    c=np.array(D["plaque_center"]);pitch=D["plaque_char_pitch"]
    txt=D["plaque_text"];n=len(txt)
    fs=pitch*scale*1.02   # 交付前自查：0.88 字号明显小于真源（字/框≈0.58），二次校准
    out=[]
    for i,ch in enumerate(txt):
        z=c[2]+(n-1)/2*pitch-i*pitch
        q=proj([np.array([c[0],c[1],z])],C,scale,off,flip)[0]
        out.append(f'<text x="{q[0]:.1f}" y="{q[1]:.1f}" font-size="{fs:.1f}" fill="{INK}" '
                   f'text-anchor="middle" dominant-baseline="central" '
                   f'font-family="WenQuanYi Micro Hei, serif">{ch}</text>')
    return out
def lug_lines(C,scale,off,flip=FLIP,view=None):
    """Z2 挂耳（step-05 S3）+ step-14 复门：侧视无挂耳（圆座归提梁表现层）、俯视涡卷放大。
    叶形/柱脚尺寸全部由 lug_ring_r / lug_tube_r / handle_tube_r / vector_lug_leaf_ratio 导出。"""
    b=[]
    R=D["lug_ring_r"];tube=D["lug_tube_r"];hb=D["handle_base_z"]
    leaf_h=2*R*D["vector_lug_leaf_ratio"]
    if view=="side":
        # step-17：新有效真源侧视有 U 形环 + 叶形耳 + 圆口，
        # 由 handle_side_overlay 统一承载（视图专属表现层）；此处仍返回空避免重复绘制。
        return []
    for s in (-1,1):
        cx=s*D["handle_span_half"]
        if view=="top":
            # 俯视：两端卷曲螺旋（真源 top_view_curl_ink_px=1554），平面 XY 内收
            a=np.linspace(0,2*math.pi*1.4,30)
            r=R*D["vector_lug_top_curl_scale"]*(1-0.55*a/(2*math.pi*1.4))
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
s+=body_edges(C,SCALE,OFF)+handle_lines(C,SCALE,OFF)+spout_lines(C,SCALE,OFF,view="iso")+lid_lines(C,SCALE,OFF)+plaque_lines(C,SCALE,OFF)+plaque_text(C,SCALE,OFF)+lug_lines(C,SCALE,OFF,view="iso")
# 基准/尺寸线（沿用二维真源语言）
axis=np.array([[-90,0,0],[95,0,0]]);s.append(poly(proj(axis,C,SCALE,OFF,FLIP),CYAN,0.7,"6 5"))
zax=np.array([[0,0,-8],[0,0,205]]);s.append(poly(proj(zax,C,SCALE,OFF,FLIP),CYAN,0.7,"6 5"))
# 标注引线
notes=[("橢圓拱提梁 · 三態之拱環",HANDLE[len(HANDLE)//2],(80,200)),
       ("+X 圓形斷面壺嘴 · 環形交界 · 斜切橢圓口",SPOUT[-1]["c"],(80,270)),
       ("削角八棱壺身 · 腹部微鼓",np.array([0,-D["body_half_d"],D["body_height"]*0.5]),(80,340)),
       ("蓋座四環 / 整球珠鈕",np.array([0,0,D["knob_z"]]),(80,410)),
       ("腹面橢圓銘牌",np.array(D["plaque_center"]),(80,480))]
for t,p,at in notes:
    q=proj([p],C,SCALE,OFF,FLIP)[0]
    s.append(poly([at,(at[0]+360,at[1]-6),q],CYAN,0.6,"3 4"));s.append(dot(*q));s.append(label(at[0],at[1]-10,t,15))
s.append(label(80,600,"手性：spout = +X，提梁平面 Y0（前後對稱）",14,RED))
s.append(label(80,632,"數值全部讀自 dna.json / assumptions.json，未新增任何尺寸",13,GOLD))
s+=tail();render("01_三維軸測_線描矢量.svg",s)

# ============ 02 三维拓扑线框图 ============
s=head("般若自在燒壺 · 三維拓撲線框圖","STEP 02 / 02　|　由拓撲線框三視圖真源升維　|　圓形斷面放射拓撲 + 表現層藤編疊環")
s+=body_edges(C,SCALE,OFF,color=INK,w=1.1)+body_mesh(C,SCALE,OFF)+handle_lines(C,SCALE,OFF)
s+=spout_lines(C,SCALE,OFF,fan=True,view="iso")+lid_lines(C,SCALE,OFF,mesh=True)+plaque_lines(C,SCALE,OFF,mesh=True)+plaque_text(C,SCALE,OFF)+lug_lines(C,SCALE,OFF,view="iso")
s.append(label(80,200,f'壺身經緯：{len(BASE)} 輪廓點 × {len(RINGS)} 斷面',14,CYAN))
s.append(label(80,232,f'嘴部放射拓撲：{D["radial_fan_count"]} 經線 × {len(SPOUT)} 斷面',14,RED))
s.append(label(80,264,f'藤編：線描 {D["vector_grip_rings"]} 圈 / 網格 {D["grip_rings"]} 圈（Nyquist 分工）',14,GOLD))
s.append(label(80,296,"提梁三態：正視拱環 / 側視豎桿 / 俯視橫帶",14,INK))
s+=tail();render("02_三維_拓撲線框.svg",s)

# ---------- Z6 版式层（step-13 S3）：真源标注系统，几何层冻结 ----------
# 由 z6_layout_measurement.json 反哺：中心虚线周期 15.1px（俯视 12.54）、
# 水平尺寸线 y=753.5 / 竖直 x=710（真源 1440 画布）；按 03 板 (W=1400, sc=1.55) 折算。
def center_dashes(ox,oy,key):
    """Q2：每格竖直中心虚线贯穿视图与留白；俯视另加水平中心虚线。"""
    # 交付前自查：初版 oy-235..oy+225 贯穿整页、上排与下排连成一条 →
    # 收紧到「单视 + 紧邻留白」，俯视水平虚线也不跨中缝
    out=[poly([(ox,oy-215),(ox,oy+150)],CYAN,0.8,dash="10,5",op=0.75)]
    if key=="top":
        out.append(poly([(ox-230,oy+40),(ox+230,oy+40)],CYAN,0.8,dash="8,5",op=0.75))
    return out
def dimension_lines(ox,oy,sc=1.55):
    """Q3：正视格下方水平 + 右侧竖直两组留白尺寸线，两端短斜箭头，数值留白。"""
    b=D["body_half_w"];ybot=oy+40;hw=b*sc
    yh=ybot+round(55/381*D["body_height"]*sc)   # 真源 55px/381·H0·sc = 24
    x0,x1=ox-hw,ox+hw
    out=[poly([(x0,yh),(x1,yh)],CYAN,0.9,op=0.8)]   # 自查：SAND 过淡几乎不可辨
    for xx,sgn in ((x0,1),(x1,-1)):
        out.append(poly([(xx+sgn*7,yh-4),(xx,yh),(xx+sgn*7,yh+4)],CYAN,0.9,op=0.8))
    xv=x1+round(90/487*(2*b)*sc)                 # 真源 x=710 相对中心 +333.5px/487·B·sc
    ytop=ybot-D["body_height"]*sc
    out.append(poly([(xv,ytop),(xv,ybot)],CYAN,0.9,op=0.8))
    for yy,sgn in ((ytop,1),(ybot,-1)):
        out.append(poly([(xv-4,yy+sgn*7),(xv,yy),(xv+4,yy+sgn*7)],CYAN,0.9,op=0.8))
    return out

# ============ 03 三视 ↔ 三维互证板 ============
s=head("般若自在燒壺 · 三視與三維互證板","STEP 02 / 03　|　同一幾何 · 四台正交相機 · 收口互證（不舖開渲染 / 材質 / 工程圖）")
# step-16 交付前看图自查：上排拱顶 z=190 在 sc=1.55 下落在 y≈105.5，
# 低于格上界 oy-235=125 被裁 → 上排 oy 360→390（版式层，不改几何/proj/scale）
cells=[("正視圖","front",(340,390)),("側視圖","side",(1040,390)),
       ("俯視圖","top",(690,850)),("三維軸測","iso",(1040,850))]
for title,key,(ox,oy) in cells:
    sc=1.55 if key!="iso" else 1.62
    cv=VIEWS[key]
    # Z6 S3：真源无每视格框；标签改深墨「正視圖」等，移到视图下方居中（Q1）
    s+=center_dashes(ox,oy,key)
    if key=="front":s+=dimension_lines(ox,oy,sc)
    # 第三处自查：ISO 收口格标签在右下与 tail 尾注重叠 → 该格标签移格上方居中
    # （真源三栏标签仍在下方居中；ISO 是项目互证收口格，作为约定差异）
    s.append(label(ox,oy-245 if key=="iso" else oy+205,title,20,INK,anchor="middle"))
    fl=True
    for L in body_edges(cv,sc,(ox,oy+60),w=1.0,flip=fl):s.append(L)
    for L in handle_lines(cv,sc,(ox,oy+60),flip=fl,view=key):s.append(L)
    for L in spout_lines(cv,sc,(ox,oy+60),flip=fl,view=key):s.append(L)
    for L in lid_lines(cv,sc,(ox,oy+60),flip=fl,view=key):s.append(L)
    for L in plaque_lines(cv,sc,(ox,oy+60),flip=fl,view=key):s.append(L)
    for L in plaque_text(cv,sc,(ox,oy+60),flip=fl,view=key):s.append(L)
    for L in lug_lines(cv,sc,(ox,oy+60),flip=fl,view=key):s.append(L)
    # 关键对应点：珠钮、嘴口、提梁顶、壶底中心
    KP=[np.array([0,0,D["knob_z"]]),SPOUT[-1]["c"],HANDLE[len(HANDLE)//2],np.array([0,0,0])]
    for p in KP:
        q=proj([p],cv,sc,(ox,oy+60),fl)[0];s.append(dot(*q,r=2.6))
# 数值口径（由门读出后写入，此处仅标文字）
s.append(label(42,1020,"四台相機共用同一組 dna.json 幾何；中心虛線 · 留白尺寸線 · 三欄標籤按真源版式復刻（Z6）",13,CYAN))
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
 "z4_lid":"四環蓋板 + 整球珠鈕 + 側視雙孔（step-11 Z4 S3）",
   "z6_layout":{"layout":"上兩下一 + ISO 互證收口格","labels":["正視圖","側視圖","俯視圖","三維軸測"],
   "center_dash":True,"dimension_lines":"留白無數值","frame":False,"figure_number":None},
 "z5_plaque":{"shape":"capsule","text":D["plaque_text"],"char_pitch":D["plaque_char_pitch"],
   "half_w":D["plaque_half_w"],"half_h":D["plaque_half_h"],"center":D["plaque_center"],
   "visibility":{"front":True,"side":False,"top":False,"iso":True}},
 "z1_spout_iteration":"step-08 椭圆接触面（正視定長/俯視定寬/兩視合定位置，沿軸漸變回圓斷面）→ step-06 三维认知：楔形四棱台（二维投影误读）→ 圆形断面扫掠锥台 + 环形根部领圈 + 斜切椭圆口 + 侧视消失；三视同一三维源",
 "z1_aspects":"深化（S1→S5 重跑）：A1 口面内网格 / A2 交界带 V 汇聚与连续弯折 / A3 贯穿式拓扑经线",
 "z2_step05":"提梁核心区：表现层密集藤编叠环 + 叶形挂耳柱脚 + 侧视重合半圆；Z1 冻结",
 "geometry_extra":{"junction_fold_lines":len(JUNCTION_LINES),"mouth_grid_lines":len(MOUTH_GRID),
   "fan_meridians_through_body":True,
   "spout_form_3d":D["spout_form_3d"],"circular_section":True,
   "junction_ellipse":{"long_Z":D["spout_root_half_h"],"short_Y":D["spout_root_half_y"],
     "center":[D["spout_root_x"],0,D["spout_root_z"]],"gradient_to_circle":True},
   "z2_vector_grip_rings":len([1 for _ in range(D["vector_grip_rings"])]),
   "z2_lug_leaf":True}}
(ROOT/"runs/wireframe/prajna_step02.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"count":3,"files":[p.name for p in sorted(OUT.glob('*.svg'))],
 "geometry":M["geometry"],"camera":M["camera"]},ensure_ascii=False,indent=1))
