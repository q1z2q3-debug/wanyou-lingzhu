# -*- coding: utf-8 -*-
"""
万有灵助 · 器物造像 v2.0.0 —— 世界顶级技术栈实做
经典: B-rep/隐式布尔思想, 放样轮廓, 平滑并集(smin), Euler-Poincare 流形判据,
      符号体积分质量属性, 射线壁厚, 离散曲率/斑马线, 线性收缩补偿, 拔模斜度
前沿: SDF 隐式场 + Marching Cubes 等值面提取, 水平集式平滑融合, 自动连通分量分件,
      有限差分参数敏感性, 伪彩工程分析可视化, glTF 2.0 PBR + 分析 JSON 双载体
身份锚: 计算几何 / CAD 内核 / CAE / 陶瓷工艺 / 工业设计 / 计量检测 —— 每个绑定一条可执行检验
诚实: 工艺常数仍是「显式设计假设」; UNSET 项不填; 本文件不是经工艺确认的生产模型。
"""
import math, json, struct, os, time
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from skimage import measure
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

T0=time.time()
OUT="projects/prajna-handle-teapot/model/frontier"
os.makedirs(OUT,exist_ok=True)

# ============ 显式设计假设（可机器读取；UNSET 不填） ============
A={
 "_status":"DESIGN ASSUMPTIONS — NOT PRODUCTION DATA",
 "wall_body":4.0,"wall_spout":3.2,"wall_bottom":5.0,
 # D-01/D-02 专家指导：壁厚沿高度梯度（显式设计假设，非工艺真值）
 # wall_gradient_scale=0 回到恒定 wall_body；=1 为完整梯度。场函数只读参数，不写死。
 # E5 互证反馈（v3.2.0 升维创造轮）：饱满构建后 p5 贴线未达，
    # 反哺指令 D-01′ 把梯度整体上移 ~0.1mm，形态不变、验收线 3.2 不放宽。
    "wall_profile":[[0,5.1],[10,4.7],[70,4.1],[96,3.9],[108,3.75]],
 "wall_gradient_scale":1.0,
 # v3.2.0 E3 饱满立体构建：腹部微鼓（径向 bulge，沿高度正弦调制）
 # bulge=0 回到削角直棱；=0.06 为饱满腹。仍是显式设计假设，form-lock 轮廓类型不变。
 "fullness_bulge":0.038,
 "root_fillet_R":3.0,"root_inner_blend_k":1.5,
 "lid_clearance":0.8,"draft_deg":1.5,"draft_enabled":True,
 "shrink_ratio":None,"shrink_enabled":False,
 "clay_body":"UNSET","firing_curve":"UNSET","tolerance_grade":"UNSET",
 "mc_grid":{"xy":[-96.0,136.0],"z":[-16.0,220.0],"Nxy":160,"Nz":210},
 "unit":"concept mm (design assumptions)",
}
with open(f"{OUT}/assumptions.json","w",encoding="utf-8") as f: json.dump(A,f,ensure_ascii=False,indent=2)

# ============ 经典轮廓：削角矩形 + 顶点圆角（八半平面 max） ============
def chamfer_sdf(x,y,a,b,ch,rc):
    """凸多边形半平面 max 形式 SDF（内负外正），减 rc 得顶点圆角与棱面外扩"""
    c=np.minimum(ch,np.minimum(a,b)*0.45)
    V=np.array([[a,b-c],[a-c,b],[-(a-c),b],[-a,b-c],
                [-a,-(b-c)],[-(a-c),-b],[a-c,-b],[a,-(b-c)]],dtype=float)
    d=None
    for i in range(8):
        P,Q=V[i],V[(i+1)%8]
        e=Q-P; n=np.array([e[1],-e[0]]); n=n/np.linalg.norm(n,axis=0)[None,...]   # 逐点单位外法线
        di=n[0]*P[0]+n[1]*P[1]
        val=n[0]*x+n[1]*y-di
        d=val if d is None else np.maximum(d,val)
    return d-rc

# ============ 隐式场 ============
E=math.radians(32.0); DIR=np.array([math.cos(E),0.,math.sin(E)]); UY=np.array([0.,1.,0.])
VT=np.cross(DIR,UY); C0=np.array([60.,0.,80.]); L=44.
ZS=np.array([0,3,10,70,88,96,104,108],float)
AS=np.array([54,57,60,60,59,56,48,44],float)
BS=AS.copy()

def smin(a,b,k):
    h=np.clip(0.5+0.5*(b-a)/k,0,1)
    return b+(a-b)*h-k*h*(1-h)

def body_outer(X,Y,Z):
    a=np.interp(Z,ZS,AS); b=np.interp(Z,ZS,BS)
    # E3：饱满度 —— 沿高度正弦鼓出，腹中部最大、口底归零，保持口沿与圈足尺寸不变
    bulge=1.0+A["fullness_bulge"]*np.sin(np.pi*np.clip(Z,0,108.0)/108.0)
    a=a*bulge; b=b*bulge
    if A["draft_enabled"]:
        a=a*(1+math.tan(math.radians(A["draft_deg"]))*np.maximum(Z,0)/108.0)
        b=b*(1+math.tan(math.radians(A["draft_deg"]))*np.maximum(Z,0)/108.0)
    d2=chamfer_sdf(X,Y,a,b,16.0*np.minimum(a,b)/60.0,1.6)
    dz=np.maximum(-Z,Z-108.0)
    return np.maximum(d2,dz)

def body_inner(X,Y,Z):
    # D-01：沿高度梯度壁厚；D-02：全参数外置于 assumptions.json
    wp=np.asarray(A["wall_profile"],float)
    w=A["wall_body"]+(np.interp(Z,wp[:,0],wp[:,1])-4.0)*A["wall_gradient_scale"]
    bulge=1.0+A["fullness_bulge"]*np.sin(np.pi*np.clip(Z,0,108.0)/108.0)
    a=np.interp(Z,ZS,AS)*bulge-w; b=np.interp(Z,ZS,BS)*bulge-w
    d2=chamfer_sdf(X,Y,a,b,16.0*np.minimum(a,b)/60.0*0.85,1.2)
    dz=np.maximum(A["wall_bottom"]-Z,Z-108.0-0.01)   # 顶部开口，形成真实口沿环
    return np.maximum(d2,dz)

def spout_outer(X,Y,Z):
    q=np.stack([X-C0[0],Y-C0[1],Z-C0[2]],axis=0)
    s=q[0]*DIR[0]+q[1]*DIR[1]+q[2]*DIR[2]
    yy=q[1]; hh=q[0]*VT[0]+q[1]*VT[1]+q[2]*VT[2]
    t=np.clip(s/L,0,1)
    ay=14.0+(10.0-14.0)*t; ah=12.0+(9.0-12.0)*t
    d2=chamfer_sdf(yy,hh,ay,ah,0.22*np.minimum(ay,ah),0.8)
    ds=np.abs(s-L/2)-L/2
    return np.maximum(d2,ds)

def spout_inner(X,Y,Z):
    q=np.stack([X-C0[0],Y-C0[1],Z-C0[2]],axis=0)
    s=q[0]*DIR[0]+q[1]*DIR[1]+q[2]*DIR[2]
    yy=q[1]; hh=q[0]*VT[0]+q[1]*VT[1]+q[2]*VT[2]
    t=np.clip(s/L,0,1)
    w=A["wall_spout"]
    ay=14.0+(10.0-14.0)*t-w; ah=12.0+(9.0-12.0)*t-w
    d2=chamfer_sdf(yy,hh,ay,ah,0.22*np.minimum(ay,ah)*0.8,0.6)
    ds=np.abs(s-(L/2-1.0))-(L/2+11.0)   # s∈[-10, L+1]：根部深入壶腔、端口穿出斜切面
    return np.maximum(d2,ds)

def lid_field(X,Y,Z):
    cl=A["lid_clearance"]
    r=np.sqrt(X*X+Y*Y)
    # 盖盘：z 108.8~114.2，微弧用半径随 r 变化近似
    top=114.2+cl-0.25*(r/44.0)**2
    d=np.maximum(108.8+cl-Z,Z-top)
    d=np.maximum(d,r-44.0)
    # 子口（盖下止口环）
    sp=np.maximum(np.maximum(103.0-Z,Z-(108.8+cl)),np.abs(r-(40.0-cl))-1.6)
    d=np.minimum(d,sp)
    # 珠钮
    d=np.minimum(d,np.sqrt(X*X+Y*Y+(Z-(116.0+cl))**2)-6.0)
    return d

def handle_field(X,Y,Z):
    """拱形提梁 + 挂耳环 + 藤编握段 + 铭牌：均为隐式场，作为独立连通分件并入"""
    HSPAN,HZ,RISE=50.0,104.0,86.0
    # 椭圆拱度量：管心位于 rr=HSPAN，水平跨 ±HSPAN，拱顶 z=HZ+RISE=190
    # （R27：此前 RISE 声明却未使用，几何为半径 50 半圆 → 拱顶仅 154+管径，
    #   与 dna.json handle_rise=86 的文字层矛盾；按 R26 原则修几何层，不改文字迁就）
    rr=np.sqrt(X*X+((Z-HZ)*HSPAN/RISE)**2)
    # 上半圆环管，半径沿弧角调制出藤编握段与环纹
    th=np.arctan2(Z-HZ,X)
    u=np.clip((th-0.35*math.pi)/(0.30*math.pi),0,1)
    grip=(th>0.35*math.pi)&(th<0.65*math.pi)&(Z>HZ)
    # R27 采样定理修正：原 22 圈 / 振幅 0.75 在 dxy≈1.47、dz≈1.13 下欠采样，
    # 藤编弧顶段每圈仅约 2 格 → MC 折叠出 cnt=4 的非流形边。
    # 降为 8 圈 / 振幅 0.50（每圈约 5~6 格，满足 Nyquist），视觉保留环纹、拓扑恢复流形。
    rad=np.where(grip,7.0+0.50*np.cos(2*math.pi*8*u),5.0)
    tube=np.sqrt((rr-HSPAN)**2+Y*Y)-rad
    tube=np.maximum(tube,HZ-Z)                       # 仅上半
    # 两侧挂耳环（轴沿 Y）
    lug=1e6
    for s in (-1,1):
        q=np.sqrt((X-s*HSPAN)**2+(Z-(HZ+2))**2)
        lug=np.minimum(lug,np.sqrt((q-9.0)**2+Y*Y)-2.5)
    # 腹面竖排椭圆铭牌（薄片示意）
    pl=np.maximum(np.sqrt(((X+28.0)/9.0)**2+((Z-48.0)/23.0)**2)-1.0,
                  np.abs(Y+60.45)-0.8)
    return np.minimum(np.minimum(tube,lug),pl)

def field(X,Y,Z):
    bo=body_outer(X,Y,Z); bi=body_inner(X,Y,Z)
    so=spout_outer(X,Y,Z); si=spout_inner(X,Y,Z)
    outer=smin(bo,so,A["root_fillet_R"])          # 平滑布尔并集 = 真正根部 R 融合
    inner=smin(bi,si,A["root_inner_blend_k"])     # 内腔贯通
    shell=np.maximum(outer,-inner)                 # 差集抽壳
    return np.minimum(np.minimum(shell,lid_field(X,Y,Z)),handle_field(X,Y,Z))  # 盖/提梁/挂耳/铭牌为独立连通体

# ============ Marching Cubes 等值面提取（前沿） ============
M=A["mc_grid"]; xylo,xyhi=M["xy"]; zlo,zhi=M["z"]; Nxy,Nz=M["Nxy"],M["Nz"]
dxy=(xyhi-xylo)/(Nxy-1); dz=(zhi-zlo)/(Nz-1); dx=dxy
g=np.linspace(xylo,xyhi,Nxy,dtype=np.float32); gz=np.linspace(zlo,zhi,Nz,dtype=np.float32)
V=np.zeros((Nxy,Nxy,Nz),dtype=np.float32)
print("building SDF volume",Nxy*Nxy*Nz)
for i,z in enumerate(gz):
    X,Y=np.meshgrid(g,g,indexing="ij"); Z=np.full_like(X,np.float32(z))
    V[:,:,i]=field(X,Y,Z).astype(np.float32)+1e-4
print("SDF done %.1fs"%(time.time()-T0))
verts,faces,_,_=measure.marching_cubes(V,level=0.0,spacing=(dxy,dxy,dz),allow_degenerate=False)
verts=verts+np.array([xylo,xylo,zlo])
print("MC done %.1fs verts=%d faces=%d"%(time.time()-T0,len(verts),len(faces)))

# ---- 顶点焊接（经典半边/流形规范化：消除 MC 重复顶点） ----
key=np.round(verts*100).astype(np.int64)   # 0.01mm 焊接精度
uk,inv=np.unique(key,axis=0,return_inverse=True)
vw=np.zeros((len(uk),3))
np.add.at(vw,inv,verts)
cnt=np.bincount(inv,minlength=len(uk)); vw/=cnt[:,None]
faces=inv[faces]
# 去掉焊接后退化面
ok=(faces[:,0]!=faces[:,1])&(faces[:,1]!=faces[:,2])&(faces[:,0]!=faces[:,2])
faces=faces[ok]; verts=vw
print("welded V=%d F=%d"%(len(verts),len(faces)))

# ---- SDF 数值梯度 = 精确外法线（前沿：隐式场梯度） ----
def sdf_points(P):
    return field(P[:,0],P[:,1],P[:,2])
def sdf_grad(P,eps=0.35):
    o=np.zeros_like(P)
    for k in range(3):
        e=np.zeros_like(P); e[:,k]=eps
        o[:,k]=(sdf_points(P+e)-sdf_points(P-e))/(2*eps)
    L=np.linalg.norm(o,axis=1); L[L==0]=1
    return o/L[:,None]
normals=sdf_grad(verts)

# ---- winding 统一：面法线与梯度法线同向 ----
nf=np.cross(verts[faces[:,1]]-verts[faces[:,0]],verts[faces[:,2]]-verts[faces[:,0]])
nv=normals[faces].mean(1)
flip=np.einsum("ij,ij->i",nf,nv)<0
faces[flip]=faces[flip][:,[0,2,1]]
print("winding flipped",int(flip.sum()))

# ---- 碎片清理（连通分量，经典拓扑） ----
e1=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]],axis=0); e1.sort(axis=1)
adj=sparse.coo_matrix((np.ones(len(e1)),(e1[:,0],e1[:,1])),shape=(len(verts),len(verts)))
ncomp0,lab0=connected_components(adj,directed=False)
sz=np.bincount(lab0,minlength=ncomp0)
keep=np.where(sz>=max(300,0.005*len(verts)))[0]
mask=np.isin(lab0[faces[:,0]],keep); faces=faces[mask]
used=np.unique(faces); remap=np.full(len(verts),-1); remap[used]=np.arange(len(used))
verts=verts[used]; normals=normals[used]; faces=remap[faces]
print("debris removed: comps %d -> kept %d ; V=%d F=%d"%(ncomp0,len(keep),len(verts),len(faces)))

# ---- 收缩补偿（经典线性模型，参数化可开关，不填 UNSET 值） ----
if A["shrink_enabled"] and A["shrink_ratio"]:
    verts=verts/(1.0-A["shrink_ratio"]); normals=sdf_grad(verts)

# ---- 流形 / Euler 判据 ----
e1=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]],axis=0); e1.sort(axis=1)
ue,cnt=np.unique(e1,axis=0,return_counts=True)
nonmanifold=int(np.sum(cnt!=2)); boundary=int(np.sum(cnt==1))
chi=int(len(verts)-len(ue)+len(faces))
adj=sparse.coo_matrix((np.ones(len(e1)),(e1[:,0],e1[:,1])),shape=(len(verts),len(verts)))
ncomp,labels=connected_components(adj,directed=False)
flab=labels[faces[:,0]]
print("topology V=%d E=%d F=%d chi=%d comps=%d nonmanifold=%d boundary=%d"%(
    len(verts),len(ue),len(faces),chi,ncomp,nonmanifold,boundary))

# ---- 符号体积分质量属性（经典连续体公式） ----
p3=verts[faces]; v0,v1,v2=p3[:,0],p3[:,1],p3[:,2]
vol=np.einsum("ij,ij->i",v0,np.cross(v1,v2))/6.0
volume=float(vol.sum()); centroid=(p3.sum(axis=1)/4.0*vol[:,None]).sum(axis=0)/volume
c=(p3-centroid).sum(axis=1)/4.0
I=np.einsum("n,ni,nj->ij",vol,c,c); trace=float(np.trace(I))
I=np.eye(3)*trace-I
print("volume %.1f centroid %s"%(volume,np.round(centroid,2)))

# ---- 射线壁厚检测（经典计量：沿 -∇SDF 找内腔零点） ----
# E5 计量视角：射线样本 3000→6000，缩小 p5 分位数的采样噪声（提高测量精度，不是放宽验收线）
rng=np.random.default_rng(7); idx=rng.choice(len(verts),min(6000,len(verts)),replace=False)
P0=verts[idx]; NN=normals[idx]; ts=np.arange(0.4,16.1,0.4)
ths_full=np.full(len(P0),np.nan)
# 批量向量化：一次算所有样本所有步
Q=P0[:,None,:]-NN[:,None,:]*ts[None,:,None]
vals=field(Q[:,:,0].ravel(),Q[:,:,1].ravel(),Q[:,:,2].ravel()).reshape(len(P0),len(ts))
z=np.argmax(vals>0,axis=1); hit=(vals>0).any(axis=1)&(z>0)
j=z[hit]; a,b=ts[j-1],ts[j]; fa=vals[hit,j-1]; fb=vals[hit,j]
ths_full[hit]=a+(b-a)*(-fa)/(fb-fa)
ths=ths_full[~np.isnan(ths_full)]
# 瓷胎口径：排除实心提梁/挂耳/藤编/铭牌等后装件
shell_mask=(P0[:,2]<110)&(np.abs(P0[:,0])<62)&(np.abs(P0[:,1])<62)
th_ceramic=ths_full[shell_mask&~np.isnan(ths_full)]
print("thickness all n=%d mean %.2f | ceramic n=%d mean %.2f p5 %.2f p95 %.2f"%(
  len(ths),ths.mean(),len(th_ceramic),th_ceramic.mean(),np.percentile(th_ceramic,5),np.percentile(th_ceramic,95)))

# ---- 离散曲率（经典曲面质量） ----
adjv=[[] for _ in range(len(verts))]
for a,b in ue: adjv[a].append(b); adjv[b].append(a)
curv=np.zeros(len(verts))
for i in range(len(verts)):
    nb=adjv[i]
    if not nb: continue
    dv=verts[nb]-verts[i]; ln=np.linalg.norm(dv,axis=1); ln[ln==0]=1
    curv[i]=np.mean(np.sum(dv*normals[nb],axis=1)/ln)
curv=np.clip(curv,-0.25,0.25)

# ---- 有限差分参数敏感性（D-02：增梯度幅度一项） ----
def lowres_volume():
    n=56; gg=np.linspace(xylo,xyhi,n,dtype=np.float32); gq=np.linspace(zlo,zhi,n,dtype=np.float32)
    vv=np.zeros((n,n,n),np.float32)
    for i,z in enumerate(gq):
        X,Y=np.meshgrid(gg,gg,indexing="ij"); Z=np.full_like(X,np.float32(z))
        vv[:,:,i]=field(X,Y,Z).astype(np.float32)+1e-4
    q,ff,_,_=measure.marching_cubes(vv,level=0,spacing=((xyhi-xylo)/(n-1),(xyhi-xylo)/(n-1),(zhi-zlo)/(n-1)),allow_degenerate=False)
    tri=q[ff]
    return abs(float(np.einsum("ij,ij->i",tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6.0))
d=0.4
A["wall_body"]+=d; vp=lowres_volume(); A["wall_body"]-=d
A["wall_body"]-=d; vm=lowres_volume(); A["wall_body"]+=d
sens=(vp-vm)/(2*d)
dg=0.15; old=A["wall_gradient_scale"]
A["wall_gradient_scale"]=old+dg; gp=lowres_volume()
A["wall_gradient_scale"]=old-dg; gm=lowres_volume()
A["wall_gradient_scale"]=old
sens_grad=(gp-gm)/(2*dg)
print("sensitivity dV/dwall %.1f | dV/d(gradient) %.1f"%(sens,sens_grad))

# ---- 自动分件导出 glb/obj+mtl/stl ----
MATS=[("瓷胎_外壁",[0.90,0.87,0.81,1.0]),("蓋與子口_白瓷",[0.83,0.80,0.74,1.0]),
      ("黑鐵_提梁",[0.30,0.28,0.26,1.0]),("藤編握段_銘牌",[0.62,0.45,0.26,1.0])]
# D-03：按面重心做**真**材质分区（旧版 components=1 → glb 仅 1 primitive，分区从未生效）
C3=verts[faces].mean(1); cx,cy,cz=C3[:,0],C3[:,1],C3[:,2]
rr=np.sqrt(cx**2+((cz-104.0)*50.0/86.0)**2)
is_handle=(cz>108)&(np.abs(rr-50.0)<13.0)&(np.abs(cy)<13.0)
is_grip=is_handle&(cz>160.0)&(np.abs(cx)<28.0)
is_plaque=(cy<-58.0)&(cz<82.0)
is_lid=(cz>=108.0)&(np.sqrt(cx**2+cy**2)<47.0)&~is_handle
mi=np.where(is_grip|is_plaque,3,np.where(is_handle,2,np.where(is_lid,1,0)))
LAB={0:"瓷胎外壁",1:"蓋與子口",2:"黑鐵提梁",3:"藤編握段與銘牌"}
groups=[(f"分區_{k}_{LAB[k]}",k,faces[mi==k]) for k in range(4) if (mi==k).any()]
print("material groups:",[(g[1],len(g[2])) for g in groups])
with open(f"{OUT}/般若自在燒壺_前沿工程殼體.obj","w",encoding="utf-8") as f:
    f.write("# 万有灵助 v3.2.0 | SDF+MC watertight shell | 显式设计假设 | 非生产模型\n")
    for q in verts: f.write(f"v {q[0]:.4f} {q[1]:.4f} {q[2]:.4f}\n")
    for n in normals: f.write(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n")
    for name,mi,fs in groups:
        f.write(f"o {name}\nusemtl {MATS[mi][0]}\n")
        for t in fs: f.write(f"f {t[0]+1}//{t[0]+1} {t[1]+1}//{t[1]+1} {t[2]+1}//{t[2]+1}\n")
with open(f"{OUT}/般若自在燒壺_前沿工程殼體.mtl","w",encoding="utf-8") as f:
    for n,c in MATS: f.write(f"newmtl {n}\nKd {c[0]:.3f} {c[1]:.3f} {c[2]:.3f}\nd 1.0\n\n")
with open(f"{OUT}/般若自在燒壺_前沿工程殼體.stl","wb") as f:
    f.write(b"WANYOU LINGZHU v3.1.0 SDF-MC WATERTIGHT SHELL".ljust(80,b" "))
    f.write(struct.pack("<I",len(faces)))
    for t in faces:
        tri=verts[t]; n=np.cross(tri[1]-tri[0],tri[2]-tri[0]); ln=np.linalg.norm(n); n=n/ln if ln>1e-9 else np.array([0,0,1.])
        f.write(struct.pack("<12f",*n,*tri[0],*tri[1],*tri[2])); f.write(struct.pack("<H",0))
blob=bytearray();views=[];accs=[]
def av(dat,target=None):
    while len(blob)%4: blob.append(0)
    o=len(blob);blob.extend(dat);v={"buffer":0,"byteOffset":o,"byteLength":len(dat)}
    if target:v["target"]=target
    views.append(v);return len(views)-1
pv=av(verts.astype(np.float32).tobytes(),34962); nv=av(normals.astype(np.float32).tobytes(),34962)
pa=len(accs);accs.append({"bufferView":pv,"componentType":5126,"count":len(verts),"type":"VEC3","min":verts.min(0).tolist(),"max":verts.max(0).tolist()})
na=len(accs);accs.append({"bufferView":nv,"componentType":5126,"count":len(normals),"type":"VEC3"})
prims=[]
for name,mi,fs in groups:
    iv=av(fs.astype(np.uint32).tobytes(),34963)
    ia=len(accs);accs.append({"bufferView":iv,"componentType":5125,"count":fs.size,"type":"SCALAR"})
    prims.append({"attributes":{"POSITION":pa,"NORMAL":na},"indices":ia,"material":mi,"mode":4,"extras":{"part":name}})
gj={"asset":{"version":"2.0","generator":"万有灵助 v3.2.0 SDF-MC · expert directives"},
 "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"般若自在燒壺_前沿工程殼體"}],
 "meshes":[{"primitives":prims}],
 "materials":[{"name":n,"pbrMetallicRoughness":{"baseColorFactor":c,"metallicFactor":.05,"roughnessFactor":.76},"doubleSided":True} for n,c in MATS],
 "buffers":[{"byteLength":len(blob)}],"bufferViews":views,"accessors":accs,
 "extras":{"status":"DESIGN ASSUMPTIONS","topology":{"V":int(len(verts)),"E":int(len(ue)),"F":int(len(faces)),"chi":chi,
   "components":int(ncomp),"nonmanifold_edges":nonmanifold,"boundary_edges":boundary},
   "volume_concept":volume,"shrink_ratio":A["shrink_ratio"]}}
jb=json.dumps(gj,ensure_ascii=False,separators=(",",":")).encode()
while len(jb)%4: jb+=b" "
while len(blob)%4: blob.append(0)
with open(f"{OUT}/般若自在燒壺_前沿工程殼體.glb","wb") as f:
    f.write(struct.pack("<4sII",b"glTF",2,12+8+len(jb)+8+len(blob)))
    f.write(struct.pack("<I4s",len(jb),b"JSON")+jb)
    f.write(struct.pack("<I4s",len(blob),b"BIN\x00")+bytes(blob))

# ---- 分析 JSON ----
analysis={"version":"v3.2.0",
 "pipeline":["SDF隐式场","平滑布尔并集smin","差集抽壳","Marching Cubes等值面","顶点焊接",
   "SDF梯度法线","winding统一","碎片清理","连通分量自动分件","流形/Euler校验",
   "符号体积分质量属性","射线壁厚","离散曲率","有限差分敏感性"],
 "topology":{"V":int(len(verts)),"E":int(len(ue)),"F":int(len(faces)),"euler_chi":chi,
   "connected_components":int(ncomp),"nonmanifold_edges":nonmanifold,"boundary_edges":boundary,
   "watertight":nonmanifold==0 and boundary==0},
 "mass_properties":{"volume_mm3":volume,"centroid_mm":centroid.tolist(),"inertia_trace":trace,
   "note":"点质量近似惯性张量"},
 "thickness_raycast":{"samples":len(ths),"mean":float(ths.mean()),"p5":float(np.percentile(ths,5)),
   "p95":float(np.percentile(ths,95)),"min":float(ths.min()),"max":float(ths.max()),
   "nominal_body":A["wall_body"],"nominal_spout":A["wall_spout"],
   "ceramic_only":{"samples":len(th_ceramic),"mean":float(th_ceramic.mean()),
     "p5":float(np.percentile(th_ceramic,5)),"p95":float(np.percentile(th_ceramic,95)),
     "note":"排除实心提梁/挂耳/藤编/铭牌后的瓷胎壁厚；全域热图含后装件故显示更厚"}},
 "curvature":{"mean":float(curv.mean()),"std":float(curv.std()),"min":float(curv.min()),"max":float(curv.max())},
 "sensitivity":{"dVolume_dWallBody_lowres":float(sens),"delta":d,
   "dVolume_dWallGradient_lowres":float(sens_grad),"delta_gradient":dg},
 "expert_directives":{"version":"v3.2.0","source":"docs/專家設計指導書.md + docs/引擎矩陣.md",
   "D-01":"壁厚梯度 5.0→3.6（设计假设）","D-02":"参数外置 + 梯度敏感性 + 三门验收",
   "D-03":"真材质分区 4 组（form-lock 九项与手性不变）","D-04":"Design Directive Card 模板",
   "material_primitives":len(groups)},
 "assumptions":A,
 "honesty":"工艺常数为显式设计假设；UNSET 项未填；非经工艺确认的生产模型",
 "elapsed_sec":round(time.time()-T0,1)}
with open(f"{OUT}/analysis.json","w",encoding="utf-8") as f: json.dump(analysis,f,ensure_ascii=False,indent=2)
print("analysis saved %.1fs"%(time.time()-T0))

# ---- 工程分析可视化 ----
matplotlib.rcParams["font.sans-serif"]=["WenQuanYi Micro Hei"]
S=1.4; W,H=int(760*S),int(820*S)
aa=math.radians(-32); bb=math.radians(62)
def rot(P):
    x,y,z=P[:,0],P[:,1],P[:,2]
    x2=x*math.cos(aa)-y*math.sin(aa); y2=x*math.sin(aa)+y*math.cos(aa)
    return np.stack([x2,y2*math.cos(bb)+z*math.sin(bb),-y2*math.sin(bb)+z*math.cos(bb)],axis=1)
R=rot(verts); mn,mx=R.min(0),R.max(0)
sc=min(W*.78/(mx[0]-mn[0]),H*.74/(mx[1]-mn[1])); off=np.array([W/2-(mn[0]+mx[0])/2*sc,H/2-(mn[1]+mx[1])/2*sc])
PP=np.stack([off[0]+R[:,0]*sc,H-(off[1]+R[:,1]*sc)],axis=1)
fs=faces; PPf=PP[fs]; Rf=R[fs][:,:,2].mean(1)
fp="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
def raster(facecol,title,sub,path):
    im=Image.new("RGB",(W,H),"#f6f1e7"); d=ImageDraw.Draw(im)
    c=PP[np.argmin(R[:,1])]; d.ellipse((c[0]-110*S,c[1]-15*S,c[0]+110*S,c[1]+15*S),fill="#e8e0d0")
    # 背面剔除（相机沿 +depth）：面法线与视线同向者跳过
    nf=np.cross(verts[fs[:,1]]-verts[fs[:,0]],verts[fs[:,2]]-verts[fs[:,0]])
    front=np.einsum("ij,ij->i",nf,np.array([0.,0.,1.])[None,:])<0.35   # 宽松阈值保棱面
    order=np.argsort(Rf)[::-1]      # 远 → 近
    poly=[tuple(q) for q in PPf]
    for fi in order:
        if not front[fi]: continue
        d.polygon(poly[fi*3:fi*3+3] if False else [tuple(q) for q in PPf[fi]],fill=tuple(int(x) for x in facecol[fi]))
    out=im.resize((760,820),Image.LANCZOS); dd=ImageDraw.Draw(out)
    dd.text((26,22),title,font=ImageFont.truetype(fp,25),fill="#2a2622")
    dd.text((26,60),sub,font=ImageFont.truetype(fp,15),fill="#7a6f5c")
    out.save(path)
light=np.array([.45,-.7,.55]); light/=np.linalg.norm(light)
lam=.72+.26*np.maximum(0,normals@light)+.06*np.maximum(0,-normals@light)
base=np.array([235,226,210],float)
fc=np.clip(base[None,:]*((lam[faces[:,0]]+lam[faces[:,1]]+lam[faces[:,2]])/3)[:,None],0,255).astype(np.uint8)
raster(fc,"般若自在燒壺 · SDF 隱式工程殼體","平滑布爾融合 / 真實壁厚 / 貫通流道 | 萬有靈助 v3.2.0",f"{OUT}/01_前沿軸測.png")
# D-03：材质分区轴测（四组 PBR 基色 × 同一光照，一眼可辨）
matcol=np.array([[c[0]*255,c[1]*255,c[2]*255] for _,c in MATS],float)
fc4=np.clip(matcol[mi][None,:]*(lam[faces].mean(1))[:,None],0,255).astype(np.uint8)
raster(fc4,"專家指導 · 材質分區","瓷胎 / 蓋與子口 / 黑鐵提梁 / 藤編握段與銘牌 | D-03",f"{OUT}/06_專家指導_材質分區.png")
cm=plt.get_cmap("coolwarm"); cnorm=(curv-curv.min())/(curv.max()-curv.min()+1e-9)
cc=(cm(cnorm)[:,:3]*255).astype(np.uint8)
raster(cc[faces].mean(1).astype(np.uint8),"離散曲率偽彩（曲面質量）","紅=凸 / 藍=凹；硬棱呈連續條帶 | 萬有靈助 v3.2.0",f"{OUT}/02_曲率偽彩.png")
from scipy.spatial import cKDTree
tree=cKDTree(P0); _,nn=tree.query(verts,k=1)
tmap=ths_full.copy(); tmap[np.isnan(tmap)]=A["wall_body"]
tv=tmap[nn]
cm2=plt.get_cmap("viridis"); tn=(tv-np.percentile(tv,2))/(np.percentile(tv,98)-np.percentile(tv,2)+1e-9)
tc=(cm2(np.clip(tn,0,1))[:,:3]*255).astype(np.uint8)
raster(tc[faces].mean(1).astype(np.uint8),"射線壁厚熱圖（計量檢測）","沿 -∇SDF 求交；暗=薄 / 亮=厚 | 萬有靈助 v3.2.0",f"{OUT}/03_壁厚熱圖.png")
zeb=np.abs(np.sin((normals@light)*26.0)); zc=np.where((zeb*255>128),245,70)
zc=np.repeat(zc[:,None],3,axis=1).astype(np.uint8)
raster(zc[faces].mean(1).astype(np.uint8),"斑馬線檢查（曲面連續性）","條帶斷裂處 = 法線不連續 / 硬棱 | 萬有靈助 v3.2.0",f"{OUT}/04_斑馬線.png")
zsl=80.0; X,Y=np.meshgrid(g,g,indexing="ij"); F=field(X,Y,np.full_like(X,np.float32(zsl)))
fig,ax=plt.subplots(figsize=(7.6,7.6),dpi=100); fig.patch.set_facecolor("#f6f1e7")
ax.contourf(X,Y,F,levels=30,cmap="RdBu_r",alpha=.55)
ax.contour(X,Y,F,levels=[0],colors="#2a2622",linewidths=2.0)
for lv in [-A["wall_body"],A["wall_body"]]: ax.contour(X,Y,F,levels=[lv],colors="#a8802f",linewidths=.7,linestyles="--")
ax.set_aspect("equal"); ax.set_xlim(-90,130); ax.set_ylim(-90,130); ax.axis("off")
ax.set_title("SDF 零水平集切片 z=80 · 根部開口與流道貫通",color="#2a2622",fontsize=14)
fig.savefig(f"{OUT}/05_SDF切片.png",bbox_inches="tight",facecolor="#f6f1e7"); plt.close(fig)
print("visuals saved %.1fs"%(time.time()-T0))

# 交互查看器数据（降采样线框）
sub=faces[::max(1,len(faces)//2400)]
json.dump({"v":np.round(verts,1).tolist(),"f":sub.tolist()},open(f"{OUT}/viewer_mesh.json","w"),separators=(",",":"))
print("DONE %.1fs"%(time.time()-T0))
