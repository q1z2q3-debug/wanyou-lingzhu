# -*- coding: utf-8 -*-
"""
万有灵助 · 器物造像 v0.9.5
参数化三维概念网格生成器（可复用，不绑定单一器物）
输出：.glb / .obj / .stl + 轴测预览 PNG + DNA 参数表
诚实边界：概念级网格，非可加工/烧成工程模型。
"""
import math, json, struct, io, os
import numpy as np
from PIL import Image, ImageDraw

OUT = "projects/prajna-handle-teapot/model"
os.makedirs(OUT, exist_ok=True)

# ---------------- DNA 参数表（概念尺度，非工程尺寸） ----------------
DNA = {
 "profile_type": "chamfered_rect_with_rounded_corners",
 "chamfer": 16.0,              # 四角削角量 → 形成 4 条斜棱面
 "corner_round": 3.2,          # 8 个顶点圆角过渡半径（小，保硬棱）
 "edge_steps": 9, "corner_steps": 4,
 "body_half_w": 60.0, "body_half_d": 60.0,
 "body_height": 108.0, "shoulder_z": 96.0, "lid_seat_z": 108.0,
 "lid_seat_r": 44.0, "lid_top_z": 113.5, "knob_r": 6.0, "knob_z": 116.0,
 "vent_hole_r": 1.6, "vent_hole_dx": 11.0,
 # 壶嘴：楔形四棱台，从 +X 肩棱面共面切出（G-23 完整复刻）
 "spout_type": "wedge_faceted_taper",
 "junction_type": "shoulder_facet_coplanar_embed",
 "spout_root_x": 60.0, "spout_root_z": 80.0,
 "spout_root_half_y": 14.0, "spout_root_half_h": 12.0,
 "spout_tip_half_y": 10.0, "spout_tip_half_h": 9.0,
 "spout_tip_z_bias": 5.0,
 "spout_mouth_r_y": 6.6, "spout_mouth_r_h": 6.0,
 "spout_root_blend": 0.8, "spout_root_blend_len": 1.2,
 "spout_elev_deg": 32.0, "spout_len": 44.0,
 # 放射型拓扑（G-24）：连接处汇聚 → 沿楔体扇形展开 → 口沿均匀
 "spout_topology": "radial_fan_grid_from_junction_to_mouth",
 "radial_fan_count": 24, "radial_source_radius_ratio": 0.10,
 "radial_sections": 7, "topology_export": "glb LINES(mode=1) + fine-tube in obj/stl",
 "handle_span_half": 50.0, "handle_base_z": 104.0, "handle_rise": 86.0,
 "handle_tube_r": 5.0, "grip_tube_r": 7.0,
 "grip_arc_t0": 0.35, "grip_arc_t1": 0.65, "grip_rings": 22,
 "lug_ring_r": 9.0, "lug_tube_r": 2.5,
 "plaque_center": [-28.0, -60.45, 48.0], "plaque_half_w": 9.0, "plaque_half_h": 23.0,
 "handedness": "spout = +X, no side handle, handle plane = Y0 (front-back symmetry plane)",
 "unit": "concept mm (NOT engineering dimension)",
}
with open(f"{OUT}/dna.json","w",encoding="utf-8") as f:
    json.dump(DNA,f,ensure_ascii=False,indent=2)

# ---------------- 网格收集器 ----------------
PARTS = []   # (name, material_index, triangles[N,3,3])
MATS = [
 ("瓷胎_暖白啞光", [0.92,0.89,0.83,1.0]),
 ("黑鐵_提梁掛耳", [0.16,0.16,0.18,1.0]),
 ("藤編_暖棕",     [0.54,0.35,0.20,1.0]),
 ("銘牌_淺灰",     [0.80,0.76,0.68,1.0]),
 ("孔口_深灰",     [0.22,0.21,0.20,1.0]),
 ("拓撲線_墨灰",   [0.30,0.29,0.27,1.0]),
]
def add(name, mi, tris, norms=None):
    tris=np.asarray(tris,dtype=np.float64).reshape(-1,3,3)
    PARTS.append((name,mi,tris))
    if norms is not None:
        SHADE_NORMALS[name]=np.asarray(norms,dtype=np.float64).reshape(-1,3)

def quad(a,b,c,d):  # 两个三角形
    return [(a,b,c),(a,c,d)]

def chamfered_profile(a, b, c, rc, edge_steps=9, corner_steps=4):
    """削角矩形 + 顶点圆角：8 条直边（4 长边平面 + 4 斜棱面）+ 8 段圆角过渡。
    返回 (pts, group)：group 标识每段轮廓所属面组，用于硬棱着色法线。"""
    c=min(c, a*0.45, b*0.45)
    # 削角多边形顶点（逆时针，从右侧长边下端起）
    V=[(a, b-c), (a-c, b), (-(a-c), b), (-a, b-c),
       (-a, -(b-c)), (-(a-c), -b), (a-c, -b), (a, -(b-c))]
    def bez(A, Vv, B, s):
        return ((1-s)**2*A[0]+2*(1-s)*s*Vv[0]+s*s*B[0],
                (1-s)**2*A[1]+2*(1-s)*s*Vv[1]+s*s*B[1])
    pts=[]; group=[]
    n=len(V)
    for i in range(n):
        P,Q,R = V[i-1], V[i], V[(i+1)%n]
        # 进入圆角的点 A（在 P->Q 上，距 Q 为 rc）
        dPQ=(Q[0]-P[0], Q[1]-P[1]); L1=(dPQ[0]**2+dPQ[1]**2)**.5
        t1=min(0.30, rc/L1)
        A=(Q[0]-dPQ[0]*t1, Q[1]-dPQ[1]*t1)
        # 离开圆角的点 B（在 Q->R 上，距 Q 为 rc）
        dQR=(R[0]-Q[0], R[1]-Q[1]); L2=(dQR[0]**2+dQR[1]**2)**.5
        t2=min(0.30, rc/L2)
        B=(Q[0]+dQR[0]*t2, Q[1]+dQR[1]*t2)
        # 圆角过渡（C 组）
        for k in range(corner_steps+1):
            s=k/corner_steps
            pts.append(bez(A,Q,B,s)); group.append(("C",i))
        # 直边 Q->R 的中间部分（F 组，整条边共用一个面法线）
        for k in range(1, edge_steps):
            s=k/edge_steps
            pts.append((Q[0]+dQR[0]*(t2+(1-t2)*s), Q[1]+dQR[1]*(t2+(1-t2)*s)))
            group.append(("F",i))
    return pts, group

SHADE_NORMALS = {}   # name -> 每三角形一条「着色法线」（硬棱写进模型文件）

def loft_faceted(sections, seg_profile=None, edge_steps=9, corner_steps=4):
    """圆角削角矩形放样；F 组跨层聚合成贯通面法线，C 组保留渐变 → 硬棱可见。"""
    tris=[]; gmeta=[]   # 与 tris 等长：(kind, edge_index)
    prof=[]
    for z,a,b in sections:
        c=DNA["chamfer"]*min(a,b)/DNA["body_half_w"]
        rc=DNA["corner_round"]*min(a,b)/DNA["body_half_w"]
        pts,g=chamfered_profile(a,b,c,rc,edge_steps,corner_steps)
        prof.append(([(x,y,z) for x,y in pts], g))
    M=len(prof[0][0])
    for i in range(len(prof)-1):
        r0,g0=prof[i]; r1,g1=prof[i+1]
        for k in range(M):
            k2=(k+1)%M
            tris += quad(r0[k],r0[k2],r1[k2],r1[k])
            tag=g0[k]
            gmeta += [tag,tag]
    # 底/顶盖：法线朝下/朝上
    r0,_=prof[0]; r1,_=prof[-1]
    for k in range(M):
        tris.append(((0.,0.,sections[0][0]),r0[k],r0[(k+1)%M])); gmeta.append(("CAP_B",0))
        tris.append(((0.,0.,sections[-1][0]),r1[(k+1)%M],r1[k])); gmeta.append(("CAP_T",0))
    T=np.asarray(tris,dtype=np.float64).reshape(-1,3,3)
    geo=[]
    for tri in T:
        n=np.cross(tri[1]-tri[0],tri[2]-tri[0]); L=np.linalg.norm(n)
        geo.append(n/L if L>1e-9 else np.array([0.,0.,1.]))
    geo=np.asarray(geo)
    # F 组按 edge_index 跨层平均
    acc={}
    for idx,tag in enumerate(gmeta):
        if tag[0]=="F": acc.setdefault(tag[1],[]).append(idx)
    faceN={k:np.mean(geo[v],axis=0) for k,v in acc.items()}
    for k in faceN: faceN[k]=faceN[k]/np.linalg.norm(faceN[k])
    norms=geo.copy()
    for idx,tag in enumerate(gmeta):
        if tag[0]=="F": norms[idx]=faceN[tag[1]]
    return T, norms

def lathe(profile, seg=48):
    """[(z,r)] 绕 Z 轴旋转体"""
    rings=[[(r*math.cos(2*math.pi*k/seg), r*math.sin(2*math.pi*k/seg), z) for k in range(seg)] for z,r in profile]
    tris=[]
    for i in range(len(rings)-1):
        for k in range(seg):
            k2=(k+1)%seg
            tris += quad(rings[i][k],rings[i][k2],rings[i+1][k2],rings[i+1][k])
    return tris

def sphere(center,r,seg=20,rings=12):
    cx,cy,cz=center; tris=[]
    pts=[[(cx+r*math.sin(math.pi*j/rings)*math.cos(2*math.pi*k/seg),
           cy+r*math.sin(math.pi*j/rings)*math.sin(2*math.pi*k/seg),
           cz+r*math.cos(math.pi*j/rings)) for k in range(seg)] for j in range(rings+1)]
    for j in range(rings):
        for k in range(seg):
            k2=(k+1)%seg
            tris += quad(pts[j][k],pts[j][k2],pts[j+1][k2],pts[j+1][k])
    return tris

def tube(path, r, sides=12):
    """沿折线路径扫圆管（用平行传输近似，路径在 XZ 平面时用固定 Y 轴作参考）"""
    tris=[]; P=np.array(path,dtype=float)
    frames=[]
    for i in range(len(P)):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]
        t=t/np.linalg.norm(t)
        ref=np.array([0.,1.,0.])
        if abs(np.dot(t,ref))>0.95: ref=np.array([1.,0.,0.])
        u=np.cross(t,ref); u=u/np.linalg.norm(u)
        v=np.cross(t,u)
        frames.append((u,v))
    rings=[]
    for i,p in enumerate(P):
        u,v=frames[i]
        rings.append([tuple(p + r*(math.cos(2*math.pi*k/sides)*u + math.sin(2*math.pi*k/sides)*v)) for k in range(sides)])
    for i in range(len(rings)-1):
        for k in range(sides):
            k2=(k+1)%sides
            tris += quad(rings[i][k],rings[i][k2],rings[i+1][k2],rings[i+1][k])
    return tris

def torus(center, R, r, seg=24, sides=8, plane="XZ"):
    cx,cy,cz=center; tris=[]; rings=[]
    for i in range(seg):
        t=2*math.pi*i/seg
        if plane=="XZ": base=np.array([cx+R*math.cos(t),cy,cz+R*math.sin(t)]); nrm=np.array([math.cos(t),0,math.sin(t)])
        else: base=np.array([cx+R*math.cos(t),cy+R*math.sin(t),cz]); nrm=np.array([math.cos(t),math.sin(t),0])
        ref=np.array([0.,1.,0.]) if plane=="XZ" else np.array([0.,0.,1.])
        u=np.cross(nrm,ref); u=u/np.linalg.norm(u); v=np.cross(nrm,u)
        rings.append([tuple(base + r*(math.cos(2*math.pi*k/sides)*u+math.sin(2*math.pi*k/sides)*v)) for k in range(sides)])
    for i in range(seg):
        i2=(i+1)%seg
        for k in range(sides):
            k2=(k+1)%sides
            tris += quad(rings[i][k],rings[i][k2],rings[i2][k2],rings[i2][k])
    return tris

def disc(center, r, axis="Z", seg=24):
    cx,cy,cz=center; tris=[]
    for k in range(seg):
        a1,a2=2*math.pi*k/seg,2*math.pi*(k+1)/seg
        if axis=="Z": p1=(cx+r*math.cos(a1),cy+r*math.sin(a1),cz); p2=(cx+r*math.cos(a2),cy+r*math.sin(a2),cz)
        elif axis=="Y": p1=(cx+r*math.cos(a1),cy,cz+r*math.sin(a1)); p2=(cx+r*math.cos(a2),cy,cz+r*math.sin(a2))
        else: p1=(cx,cy+r*math.cos(a1),cz+r*math.sin(a1)); p2=(cx,cy+r*math.cos(a2),cz+r*math.sin(a2))
        tris.append(((cx,cy,cz),p1,p2))
    return tris

# ---------------- 组装（严格按已审三视图元素表） ----------------
_body, _bn = loft_faceted([
    (0,54,54),(3,57,57),(10,60,60),(70,60,60),(88,59,59),
    (96,56,56),(104,48,48),(108,44,44)],
    edge_steps=DNA["edge_steps"], corner_steps=DNA["corner_steps"])
add("01_Body_圓角方棱鼓腹", 0, _body, _bn)

add("02_Lid_平蓋微弧", 0, lathe([
    (108,44),(110,43.5),(112,40),(113,30),(113.4,14),(113.5,0.0)]))
add("03_Knob_珠鈕", 0, sphere((0,0,116),DNA["knob_r"]))
# 透气孔（圆片示意，非真实穿孔）
for dx in (-DNA["vent_hole_dx"], DNA["vent_hole_dx"]):
    add("04_VentHole_示意",4, disc((dx,0,113.1),DNA["vent_hole_r"],"Z"))

# ---- 壶嘴：楔形四棱台，从肩棱面共面切出（G-23 完整复刻 04-spout-wire / 05-spout-render）----
def rect_ring(c, uy, vy, ay, ah, chamfer=0.22, steps=3):
    """以 (uy,vy) 为局部轴的带倒角矩形环，逆时针 8 组 × steps 段"""
    V=[(ay, ah*(1-chamfer)), (ay*(1-chamfer), ah),
       (-ay*(1-chamfer), ah), (-ay, ah*(1-chamfer)),
       (-ay, -ah*(1-chamfer)), (-ay*(1-chamfer), -ah),
       (ay*(1-chamfer), -ah), (ay, -ah*(1-chamfer))]
    pts=[]
    for i in range(8):
        Q=V[i]; R=V[(i+1)%8]
        for k in range(steps):
            s=k/steps
            pos=np.array(c)+(Q[0]+(R[0]-Q[0])*s)*uy+(Q[1]+(R[1]-Q[1])*s)*vy
            pts.append(tuple(pos))
    return pts

def connect(r0, r1):
    tr=[]; M=len(r0)
    for k in range(M):
        k2=(k+1)%M
        tr += quad(r0[k],r0[k2],r1[k2],r1[k])
    return tr

e=math.radians(DNA["spout_elev_deg"]); d=np.array([math.cos(e),0.,math.sin(e)])
uy=np.array([0.,1.,0.]); vflat=np.array([0.,0.,1.])
vtip=np.cross(d,uy)   # 斜切端面内的"高"轴
rx=DNA["spout_root_x"]; rz=DNA["spout_root_z"]; L=DNA["spout_len"]
c0=np.array([rx,0.,rz])
ctip=c0+d*L+np.array([0.,0.,DNA["spout_tip_z_bias"]])
cmid=c0+d*(L*0.5)+np.array([0.,0.,DNA["spout_tip_z_bias"]*0.35])

# 根部领圈（与壶身棱面同材质，表达「从本体切出」而非「插上去」）
bl=DNA["spout_root_blend"]; bll=DNA["spout_root_blend_len"]
r_blend=rect_ring(c0-np.array([bll,0.,0.]), uy, vflat,
                  DNA["spout_root_half_y"]+bl, DNA["spout_root_half_h"]+bl)
r_root =rect_ring(c0, uy, vflat, DNA["spout_root_half_y"], DNA["spout_root_half_h"])
r_mid  =rect_ring(cmid, uy, vtip, 12.0, 10.5)
r_tip  =rect_ring(ctip, uy, vtip, DNA["spout_tip_half_y"], DNA["spout_tip_half_h"])

wedge = connect(r_blend,r_root)+connect(r_root,r_mid)+connect(r_mid,r_tip)

def faceted_norms(tris, groups, steps=3):
    """按矩形轮廓的 8 个边组聚合几何法线 → 楔体各面平整，与硬棱壶身同一套面感"""
    T=np.asarray(tris,dtype=np.float64).reshape(-1,3,3)
    geo=[]
    for tri in T:
        n=np.cross(tri[1]-tri[0],tri[2]-tri[0]); L=np.linalg.norm(n)
        geo.append(n/L if L>1e-9 else np.array([0.,0.,1.]))
    geo=np.asarray(geo); acc={}
    for idx,g in enumerate(groups): acc.setdefault(g,[]).append(idx)
    fn={g:(lambda v:v/np.linalg.norm(v))(np.mean(geo[ids],axis=0)) for g,ids in acc.items()}
    return np.array([fn[g] for g in groups])

_ng=[]
for _seg in range(3):
    for _k in range(8*3):
        _ng += [(_seg,_k//3),(_seg,_k//3)]
add("05_Spout_楔形嘴_肩棱面共面嵌入",0,wedge,faceted_norms(wedge,_ng))

# 端部斜切椭圆口：口沿环（瓷胎）+ 内腔深色椭圆
mouth_outer=[]; mouth_inner=[]
N=32
for k in range(N):
    th=2*math.pi*k/N
    mouth_outer.append(tuple(ctip+d*0.35+DNA["spout_mouth_r_y"]*math.cos(th)*uy+DNA["spout_mouth_r_h"]*math.sin(th)*vtip))
    mouth_inner.append(tuple(ctip+d*0.32+DNA["spout_mouth_r_y"]*0.88*math.cos(th)*uy+DNA["spout_mouth_r_h"]*0.88*math.sin(th)*vtip))
rim=[]
for k in range(N):
    k2=(k+1)%N
    rim += quad(mouth_outer[k],mouth_outer[k2],mouth_inner[k2],mouth_inner[k])
add("06_SpoutRim_斜切橢圓口沿",0,rim)
inner=[]
for k in range(N):
    inner.append((tuple(ctip+d*0.30),mouth_inner[k],mouth_inner[(k+1)%N]))
add("07_SpoutMouth_口內深色內腔",4,inner)

# 根部与棱面的一体化过渡面（薄斜面，落在 x=60 棱面外沿）
rootlip=[]
for k in range(len(r_root)):
    k2=(k+1)%len(r_root)
    rootlip += quad(r_blend[k],r_blend[k2],r_root[k2],r_root[k])
add("08_SpoutRootBlend_棱面融合領圈",0,rootlip)

# ---- 放射型拓扑层（G-24）：连接处 → 楔体表面 → 壶口 ----
TOPO_N = DNA["radial_fan_count"]
def lerp_ring(A,B,s):
    return [tuple(np.array(A[k])*(1-s)+np.array(B[k])*s) for k in range(len(A))]
def outward(ring, center, off=0.45):
    out=[]
    for q in ring:
        v=np.array(q)-np.array(center); L=np.linalg.norm(v)
        out.append(tuple(np.array(q)+off*v/L if L>1e-9 else np.array(q)))
    return out

# 源环：连接处密集收束（位于肩直棱面内侧一点，对应线框图的汇聚区）
# 源环 = 根部环向连接中心的相似收缩（同参数序 → 经线不交叉，形成干净扇形放射）
_shrink=DNA["radial_source_radius_ratio"]
_src=[tuple(np.array(c0-np.array([1.4,0.,0.]))*0+ (np.array(c0)+_shrink*(np.array(q)-np.array(c0)))) for q in r_root]
_sec=[_src, lerp_ring(_src,r_root,0.55), r_root, lerp_ring(r_root,r_mid,0.5),
      r_mid, lerp_ring(r_mid,r_tip,0.55), r_tip]
_centers=[c0, c0, c0, c0+d*(L*0.25), cmid, c0+d*(L*0.75), ctip]
_sec=[outward(_sec[i],_centers[i]) for i in range(len(_sec))]

TOPO_LINES=[]   # 供 glb LINES 与预览叠加的线段点对
_topo_tris=[]
# 经线（放射）：源环一点 → 逐断面 → 口沿
for k in range(TOPO_N):
    path=[_sec[i][k] for i in range(len(_sec))]
    _topo_tris += tube(path,0.32,5)
    for i in range(len(path)-1): TOPO_LINES.append((path[i],path[i+1]))
# 纬线（环向）：各断面闭合成放射网格的弧线
for i in range(1,len(_sec)):
    ring=_sec[i]; path=list(ring)+[ring[0]]
    _topo_tris += tube(path,0.26,5)
    for k in range(len(ring)):
        TOPO_LINES.append((ring[k],ring[(k+1)%len(ring)]))
add("09_SpoutRadialTopology_放射拓撲線束",5,_topo_tris)

# 提梁：整根位于 Y=0 平面 → 正视拱环 / 侧视竖杆 / 俯视横带
HSPAN, HZ, RISE = DNA["handle_span_half"], DNA["handle_base_z"], DNA["handle_rise"]
arc=[]
for i in range(65):
    t=math.pi - math.pi*i/64      # 左 -> 右
    arc.append((HSPAN*math.cos(t), 0.0, HZ+RISE*math.sin(t)))
add("07_Handle_拱形提梁",1,tube(arc,DNA["handle_tube_r"],14))
# 藤编握段：拱顶一段加粗管 + 22 道细环
t0,t1=DNA["grip_arc_t0"]*math.pi, DNA["grip_arc_t1"]*math.pi
t0,t1=DNA["grip_arc_t0"]*math.pi, DNA["grip_arc_t1"]*math.pi
def hpt(u):  # u: 0..1 左->右
    t=math.pi*(1-u)
    return np.array([HSPAN*math.cos(t),0.0,HZ+RISE*math.sin(t)])
# 拱顶中段 u ∈ [0.325,0.675]
grip=[hpt(u) for u in np.linspace(0.325,0.675,33)]
add("08_Grip_藤編握段",2,tube(grip,DNA["grip_tube_r"],14))
ringtris=[]
for i in range(DNA["grip_rings"]):
    u=0.325+(0.35)*i/(DNA["grip_rings"]-1)
    p=hpt(u); t=(hpt(min(u+0.002,1))-hpt(max(u-0.002,0))); t=t/np.linalg.norm(t)
    # 绕管轴的小环
    ref=np.array([0.,1.,0.]); a=np.cross(t,ref); a=a/np.linalg.norm(a); b=np.cross(t,a)
    rr=DNA["grip_tube_r"]+0.55
    R=[]; seg=16; sides=6
    for k in range(seg):
        th=2*math.pi*k/seg
        c=p+rr*(math.cos(th)*a+math.sin(th)*b)
        nrm=math.cos(th)*a+math.sin(th)*b
        uu=np.cross(t,nrm); uu=uu/np.linalg.norm(uu); vv=np.cross(t,uu)
        R.append([tuple(c+0.85*(math.cos(2*math.pi*j/sides)*uu+math.sin(2*math.pi*j/sides)*vv)) for j in range(sides)])
    for k in range(seg):
        k2=(k+1)%seg
        for j in range(sides):
            j2=(j+1)%sides
            ringtris += quad(R[k][j],R[k][j2],R[k2][j2],R[k2][j])
add("09_GripRings_藤編環",2,ringtris)

for s in (-1,1):
    add("10_Lug_掛耳環",1,torus((s*HSPAN,0,HZ+2),DNA["lug_ring_r"],DNA["lug_tube_r"],plane="XZ"))

# 铭牌：正视腹面左侧竖排椭圆（薄片示意，文字不做几何）
pc=DNA["plaque_center"]; pw,ph=DNA["plaque_half_w"],DNA["plaque_half_h"]
pl=[]
for k in range(28):
    a1,a2=2*math.pi*k/28,2*math.pi*(k+1)/28
    p1=(pc[0]+pw*math.cos(a1),pc[1],pc[2]+ph*math.sin(a1))
    p2=(pc[0]+pw*math.cos(a2),pc[1],pc[2]+ph*math.sin(a2))
    pl.append(((pc[0],pc[1],pc[2]),p1,p2))
add("11_Plaque_橢圓銘牌示意",3,pl)

TOTAL=sum(len(t) for _,_,t in PARTS)
print("parts",len(PARTS),"triangles",TOTAL)

# ---------------- 导出 OBJ ----------------
# 上面 vn 索引写法重写一遍更稳
with open(f"{OUT}/般若自在燒壺_概念三維模型.obj","w",encoding="utf-8") as f:
    f.write("# 万有灵助 v0.9.5 | 概念级三维网格 | 非工程模型 | 单位: concept mm\n")
    f.write("# handedness: spout=+X, handle plane=Y0\n")
    for name,mi,tris in PARTS:
        f.write(f"o {name}\nusemtl {MATS[mi][0]}\n")
        sn=SHADE_NORMALS.get(name)
        for ti,tri in enumerate(tris):
            if sn is not None: n=sn[ti]
            else:
                n=np.cross(tri[1]-tri[0],tri[2]-tri[0]); L=np.linalg.norm(n)
                n=n/L if L>1e-9 else np.array([0.,0.,1.])
            vbase=None
            for j,p in enumerate(tri):
                f.write(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
            f.write(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n")
    # 第二遍：面索引（vn 与 v 同序，每个三角面一条 vn）
    idx=1; ni=1; cursor=0
    for name,mi,tris in PARTS:
        f.write(f"g {name}\n")
        for tri in tris:
            f.write(f"f {idx}//{ni} {idx+1}//{ni} {idx+2}//{ni}\n")
            idx+=3; ni+=1
with open(f"{OUT}/般若自在燒壺_概念三維模型.mtl","w",encoding="utf-8") as f:
    for n,c in MATS:
        f.write(f"newmtl {n}\nKd {c[0]:.3f} {c[1]:.3f} {c[2]:.3f}\nKa 0.25 0.24 0.22\nd 1.0\nillum 2\n\n")

# ---------------- 导出二进制 STL ----------------
with open(f"{OUT}/般若自在燒壺_概念三維模型.stl","wb") as f:
    f.write(b"WANYOU LINGZHU v0.9.5 CONCEPT MESH".ljust(80,b" "))
    f.write(struct.pack("<I",TOTAL))
    for name,mi,tris in PARTS:
        sn=SHADE_NORMALS.get(name)
        for ti,tri in enumerate(tris):
            if sn is not None: n=sn[ti]
            else:
                n=np.cross(tri[1]-tri[0],tri[2]-tri[0]); L=np.linalg.norm(n)
                n=n/L if L>1e-9 else np.array([0.,0.,1.])
            f.write(struct.pack("<12f",*n,*tri[0],*tri[1],*tri[2]))
            f.write(struct.pack("<H",0))

# ---------------- 导出 GLB (glTF 2.0, non-indexed) ----------------
blob=bytearray(); views=[]; accs=[]
def append_view(data, target=None):
    while len(blob)%4: blob.append(0)
    off=len(blob); blob.extend(data)
    v={"buffer":0,"byteOffset":off,"byteLength":len(data)}
    if target: v["target"]=target
    views.append(v); return len(views)-1
prims=[]
for name,mi,tris in PARTS:
    pos=np.asarray(tris,dtype=np.float32).reshape(-1,3)
    nor=[]
    sn=SHADE_NORMALS.get(name)
    for ti,tri in enumerate(tris):
        if sn is not None: n=sn[ti]
        else:
            n=np.cross(tri[1]-tri[0],tri[2]-tri[0]); L=np.linalg.norm(n)
            n=n/L if L>1e-9 else np.array([0.,0.,1.])
        nor += [n,n,n]
    nor=np.asarray(nor,dtype=np.float32)
    pv=append_view(pos.tobytes(),34962)
    nv=append_view(nor.tobytes(),34962)
    pa=len(accs); accs.append({"bufferView":pv,"componentType":5126,"count":len(pos),"type":"VEC3",
        "min":pos.min(axis=0).tolist(),"max":pos.max(axis=0).tolist()})
    na=len(accs); accs.append({"bufferView":nv,"componentType":5126,"count":len(nor),"type":"VEC3"})
    prims.append({"attributes":{"POSITION":pa,"NORMAL":na},"material":mi,"mode":4})
# 放射拓扑：glTF LINES primitive（mode=1），机器可读的纯线拓扑
_lp=np.asarray([q for seg in TOPO_LINES for q in seg],dtype=np.float32)
_lv=append_view(_lp.tobytes(),34962)
_la=len(accs); accs.append({"bufferView":_lv,"componentType":5126,"count":len(_lp),"type":"VEC3",
    "min":_lp.min(axis=0).tolist(),"max":_lp.max(axis=0).tolist()})
prims.append({"attributes":{"POSITION":_la},"material":5,"mode":1,"extras":{"topology":"radial_fan_grid","source":"G-24"}})

gltf={"asset":{"version":"2.0","generator":"万有灵助 Wanyou Lingzhu v0.9.5"},
 "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"般若自在燒壺_概念模型"}],
 "meshes":[{"name":"般若自在燒壺_概念模型","primitives":prims}],
 "materials":[{"name":n,"pbrMetallicRoughness":{"baseColorFactor":c,"metallicFactor":0.05 if mi==0 else 0.6,"roughnessFactor":0.72},"doubleSided":True} for mi,(n,c) in enumerate(MATS)],
 "buffers":[{"byteLength":len(blob)}],"bufferViews":views,"accessors":accs}
jb=json.dumps(gltf,ensure_ascii=False,separators=(",",":")).encode("utf-8")
while len(jb)%4: jb+=b" "
while len(blob)%4: blob.append(0)
glb=struct.pack("<4sII",b"glTF",2,12+8+len(jb)+8+len(blob))
glb+=struct.pack("<I4s",len(jb),b"JSON")+jb
glb+=struct.pack("<I4s",len(blob),b"BIN\x00")+bytes(blob)
with open(f"{OUT}/般若自在燒壺_概念三維模型.glb","wb") as f: f.write(glb)
print("glb KB",round(len(glb)/1024))

# ---------------- 轴测预览（painter's algorithm, 自绘无外部3D库） ----------------
S=1.6; W,H=int(760*S),int(820*S)
img=Image.new("RGB",(W,H),"#f6f1e7"); dr=ImageDraw.Draw(img)
def rot(p):
    a=math.radians(-32); b=math.radians(62)
    x,y,z=p
    x2=x*math.cos(a)-y*math.sin(a); y2=x*math.sin(a)+y*math.cos(a)
    y3=y2*math.cos(b)+z*math.sin(b); z3=-y2*math.sin(b)+z*math.cos(b)
    return np.array([x2,y3,z3])
# 归一化到画布
allp=np.concatenate([t.reshape(-1,3) for _,_,t in PARTS])
rp=np.array([rot(p) for p in allp[::max(1,len(allp)//4000)]])
mn,mx=rp.min(axis=0),rp.max(axis=0)
scale=min((W*0.80)/(mx[0]-mn[0]),(H*0.76)/(mx[1]-mn[1]))
off=np.array([W/2-((mn[0]+mx[0])/2)*scale, H/2-((mn[1]+mx[1])/2)*scale])
def proj(p):
    q=rot(p); return (off[0]+q[0]*scale, H-(off[1]+q[1]*scale))
# 接地阴影
cx,cy=proj((0,0,-2)); dr.ellipse((cx-115*S,cy-16*S,cx+115*S,cy+16*S),fill="#e8e0d0")
faces=[]
light=np.array([0.45,-0.7,0.55]); light=light/np.linalg.norm(light)
for name,mi,tris in PARTS:
    if name.startswith("09_SpoutRadialTopology"): continue  # 预览用矢量线叠加，避免细管堆叠毛边
    col=np.array(MATS[mi][1][:3])*255
    sn=SHADE_NORMALS.get(name)
    for ti,tri in enumerate(tris):
        n=sn[ti] if sn is not None else np.cross(tri[1]-tri[0],tri[2]-tri[0])
        L=np.linalg.norm(n)
        if L<1e-9: continue
        n=n/L
        lam=0.52+0.46*max(0.0,float(np.dot(n,light)))+0.10*max(0.0,float(-np.dot(n,light)))
        c=tuple(int(max(0,min(255,v))) for v in col*lam)
        rp=[rot(q) for q in tri]
        faces.append(([proj(q) for q in tri],[r[2] for r in rp],c))

# z-buffer 软件光栅化（消除画家算法在共面扇形上的排序条纹）
arr=np.zeros((H,W,3),dtype=np.uint8); arr[:]=np.array([246,241,231],dtype=np.uint8)
zb=np.full((H,W),-1e9,dtype=np.float64)
# 接地阴影
cx,cy=proj((0,0,-2)); dr.ellipse((cx-115*S,cy-16*S,cx+115*S,cy+16*S),fill="#e8e0d0")
arr=np.array(img,dtype=np.uint8)
for poly,ds,c in faces:
    (x1,y1),(x2,y2),(x3,y3)=poly
    x0=max(0,int(min(x1,x2,x3))); xe=min(W-1,int(max(x1,x2,x3))+1)
    y0=max(0,int(min(y1,y2,y3))); ye=min(H-1,int(max(y1,y2,y3))+1)
    if xe<x0 or ye<y0: continue
    X,Y=np.meshgrid(np.arange(x0,xe+1)+0.5,np.arange(y0,ye+1)+0.5)
    den=(y2-y3)*(x1-x3)+(x3-x2)*(y1-y3)
    if abs(den)<1e-9: continue
    w1=((y2-y3)*(X-x3)+(x3-x2)*(Y-y3))/den
    w2=((y3-y1)*(X-x3)+(x1-x3)*(Y-y3))/den
    w3=1.0-w1-w2
    mask=(w1>=-1e-5)&(w2>=-1e-5)&(w3>=-1e-5)
    dz=w1*ds[0]+w2*ds[1]+w3*ds[2]
    sub=zb[y0:ye+1,x0:xe+1]
    upd=mask&(dz>sub+1e-5)
    sub[upd]=dz[upd]
    view=arr[y0:ye+1,x0:xe+1]
    view[upd]=np.array(c,dtype=np.uint8)
img=Image.fromarray(arr)
_dr=ImageDraw.Draw(img)
for (_a,_b) in TOPO_LINES:
    _pa,_pb=proj(np.array(_a)),proj(np.array(_b))
    _dr.line((_pa[0],_pa[1],_pb[0],_pb[1]),fill=(104,100,92),width=1)
img=img.resize((760,820),Image.LANCZOS)
d2=ImageDraw.Draw(img)
try:
    from PIL import ImageFont
    fp="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
    F=ImageFont.truetype(fp,26)
    d2.text((28,24),"般若自在燒壺 · 三維概念模型",font=F,fill="#2a2622")
    d2.text((28,62),"軸測預覽 | 非工程模型 | 放射拓撲 | 萬有靈助 v0.9.8",font=ImageFont.truetype(fp,16),fill="#7a6f5c")
except Exception: pass
img.save(f"{OUT}/三維軸測預覽.png")
print("preview saved")

# DNA md
lines=["# 壺型 DNA 參數表（TASK-024 閉環 · v0.9.5）","",
"> **概念尺度參數，非工程尺寸**；用於「同一壺型」的機器可校驗，不用於加工或燒成。","",
"| 鍵 | 值 | 含義 |","|---|---|---|"]
desc={"profile_type":"輪廓類型：削角矩形 + 頂點圓角","chamfer":"四角削角量 → 4 條斜棱面",
"corner_round":"8 頂點圓角過渡半徑（小，保硬棱）","edge_steps":"每條直邊分段",
"corner_steps":"每段圓角分段","body_half_w":"腹半寬","body_half_d":"腹半深",
"body_height":"壺身高","shoulder_z":"肩起點","lid_seat_z":"蓋台高度","lid_seat_r":"蓋台半徑",
"lid_top_z":"蓋頂","knob_r":"珠鈕半徑","knob_z":"珠鈕中心高","vent_hole_r":"透氣孔半徑（示意）",
"vent_hole_dx":"透氣孔 X 偏距",
"spout_type":"嘴體類型：楔形四棱台（非圓管）","junction_type":"連接類型：肩棱面共面嵌入",
"spout_root_x":"嘴根所在的 +X 直棱面","spout_root_z":"嘴根中心高",
"spout_root_half_y":"嘴根半寬（沿 Y）","spout_root_half_h":"嘴根半高（沿 Z）",
"spout_tip_half_y":"嘴端半寬","spout_tip_half_h":"嘴端半高","spout_tip_z_bias":"嘴端上翹偏置",
"spout_mouth_r_y":"斜切橢圓口半寬","spout_mouth_r_h":"斜切橢圓口半高",
"spout_root_blend":"棱面融合領圈外擴量","spout_root_blend_len":"領圈縱深",
"spout_elev_deg":"嘴仰角","spout_len":"嘴軸長度",
"spout_topology":"拓撲類型：連接處→嘴口的放射扇網格","radial_fan_count":"放射經線數",
"radial_source_radius_ratio":"連接處源環收縮比（越小程序越密）","radial_sections":"放射斷面數",
"topology_export":"拓撲線導出方式",
"handle_span_half":"提梁半跨","handle_base_z":"提梁腳高","handle_rise":"拱高",
"handle_tube_r":"提梁管徑","grip_tube_r":"握段管徑","grip_rings":"藤編環數",
"lug_ring_r":"掛耳環半徑","lug_tube_r":"掛耳管徑","plaque_center":"銘牌中心",
"plaque_half_w":"銘牌半寬","plaque_half_h":"銘牌半高","handedness":"手性／對稱面","unit":"單位"}
for k,v in DNA.items(): lines.append(f"| `{k}` | `{v}` | {desc.get(k,'')} |")
lines += ["","## 三態可校驗（由幾何自動成立）","",
"- 整根提梁位於 **Y=0 平面** → 正視（沿 -Y）= 拱環；側視（沿 X）= 豎桿；俯視（沿 Z）= 橫帶。",
"- `handedness = spout +X`：嘴在右、無側把；俯視嘴向右凸出。",
"- **嘴身連接（G-23）**：`junction_type = shoulder_facet_coplanar_embed`；嘴根環落在壺身 +X 直棱面 `x=60`、z∈[68,92]、y∈[±14]，以「棱面融合領圈」一體化過渡，再經中段收束至斜切端面 `ctip`；口部為**斜切橢圓口 + 深色內腔**，非正圓管口。可校驗：根部環的四條邊全部落在該棱面有效範圍內，且與 `element-sheet.md` 的連接描述一致。",
"- **放射型拓撲（G-24）**：`spout_topology=radial_fan_grid_from_junction_to_mouth`；24 條經線從連接處源環密集收束、沿 6 個斷面扇形展開至斜切口沿，5 道緯線構成放射網格；`.glb` 含 `mode=1` LINES 純線拓撲，`.obj/.stl` 為細管幾何，非「只在預覽裡畫線」。",
"- **棱角可顯示**：`profile_type=chamfered_rect_with_rounded_corners`，`chamfer=16` 形成 4 條斜棱面、8 條直邊、8 段小圓角；F 組跨層聚合成貫通面法線並寫進 `.obj`/`.glb`/`.stl` 的 NORMAL，故硬棱在第三方軟體中亦可見（非僅預覽著色）。4 次對稱 → 正視與側視等寬，與棱柱「正側不等寬」規則區分。","",
"> 校驗方式：讀 `dna.json` + `.glb` 分組名，逐項對照 `projects/prajna-handle-teapot/element-sheet.md`。"]
open(f"{OUT}/壺型DNA參數表.md","w",encoding="utf-8").write("\n".join(lines))
print("done")
