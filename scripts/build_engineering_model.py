# -*- coding: utf-8 -*-
"""
万有灵助 · 器物造像 v1.0.0
工程视角参数化壳体：真实壁厚 / 壶身开口 / 洞壁 / 楔形嘴内流道 / 根部圆角过渡 / 剖切检验
诚实边界：所有工程数值为「显式设计假设」，收缩率/泥料/烧成曲线/模具/公差必须由真实工艺方给定。
本文件不是经工艺确认的生产模型，不可直接加工或烧成。
"""
import math, json, struct, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT="projects/prajna-handle-teapot/model/engineering"
os.makedirs(OUT,exist_ok=True)

# ---------------- 显式设计假设（非行业数据，需工艺方确认） ----------------
A = {
 "_status": "DESIGN ASSUMPTIONS — NOT PRODUCTION DATA",
 "wall_body": 4.0, "wall_spout": 3.2, "wall_bottom": 5.0,
 "root_open_half_y": 10.0, "root_open_half_h": 9.0,
 "root_fillet_R": 3.0, "root_fillet_steps": 4,
 "flow_min_half": 5.4,
 "lid_clearance": 0.8, "draft_deg": 1.5,
 "shrink_ratio": "UNSET — 待工艺方给定（不臆造）",
 "clay_body": "UNSET — 待工艺方给定",
 "firing_curve": "UNSET — 待工艺方给定",
 "tolerance_grade": "UNSET — 待工艺方给定",
 "unit": "concept mm; 所有数值均为设计假设",
}
with open(f"{OUT}/engineering_assumptions.json","w",encoding="utf-8") as f:
    json.dump(A,f,ensure_ascii=False,indent=2)

# 轮廓与 v0.9.8 一致
CH, RC, ES, CS = 16.0, 3.2, 9, 4
SECTIONS=[(0,54,54),(3,57,57),(10,60,60),(70,60,60),(88,59,59),(96,56,56),(104,48,48),(108,44,44)]
# 加密分层，便于开口格点近似
def dense_sections(base, sub=4):
    out=[]
    for i in range(len(base)-1):
        z0,a0,b0=base[i]; z1,a1,b1=base[i+1]
        for k in range(sub):
            s=k/sub
            out.append((z0+(z1-z0)*s, a0+(a1-a0)*s, b0+(b1-b0)*s))
    out.append(base[-1]); return out
SEC=dense_sections(SECTIONS,4)

PARTS=[]; SHN={}
MATS=[("瓷胎_外表面",[0.90,0.87,0.81,1.0]),("瓷胎_內壁",[0.72,0.69,0.64,1.0]),
      ("洞壁_過渡",[0.80,0.76,0.70,1.0]),("流道_內腔",[0.34,0.33,0.31,1.0]),
      ("剖切_截面",[0.62,0.45,0.34,1.0])]
def add(name,mi,tris,norms=None):
    T=np.asarray(tris,dtype=np.float64).reshape(-1,3,3); PARTS.append((name,mi,T))
    if norms is not None: SHN[name]=np.asarray(norms,dtype=np.float64).reshape(-1,3)
def quad(a,b,c,d): return [(a,b,c),(a,c,d)]

def profile(a,b,c,rc,es=ES,cs=CS):
    c=min(c,a*.45,b*.45)
    V=[(a,b-c),(a-c,b),(-(a-c),b),(-a,b-c),(-a,-(b-c)),(-(a-c),-b),(a-c,-b),(a,-(b-c))]
    pts=[];grp=[]
    def bez(Aa,Vv,B,s): return ((1-s)**2*Aa[0]+2*(1-s)*s*Vv[0]+s*s*B[0],(1-s)**2*Aa[1]+2*(1-s)*s*Vv[1]+s*s*B[1])
    for i in range(8):
        P,Q,R=V[i-1],V[i],V[(i+1)%8]
        dPQ=np.array(Q)-np.array(P); L1=np.linalg.norm(dPQ); t1=min(.30,rc/L1)
        Ap=tuple(np.array(Q)-dPQ*t1)
        dQR=np.array(R)-np.array(Q); L2=np.linalg.norm(dQR); t2=min(.30,rc/L2)
        Bp=tuple(np.array(Q)+dQR*t2)
        for k in range(cs+1): pts.append(bez(Ap,Q,Bp,k/cs)); grp.append(("C",i))
        for k in range(1,es):
            s=k/es; pts.append(tuple(np.array(Q)+dQR*(t2+(1-t2)*s))); grp.append(("F",i))
    return pts,grp

RINGS=[]; INNER=[]; GRP=None
for z,a,b in SEC:
    p,g=profile(a,b,CH*min(a,b)/60,RC*min(a,b)/60)
    RINGS.append([(x,y,z) for x,y in p]); GRP=g
    ai,bi=a-A["wall_body"],b-A["wall_body"]
    pi,_=profile(ai,bi,min(CH,ai*.45)*min(ai,bi)/60*1.8,RC*min(ai,bi)/60)
    INNER.append([(x,y,z if z>A["wall_bottom"] else A["wall_bottom"]) for x,y in pi])

M=len(RINGS[0]); FACE_X=7   # V7->V0 = +X 直棱面
RZ=80.0; RY=A["root_open_half_y"]; RH=A["root_open_half_h"]
def in_open(q):
    return abs(q[0]-max(q[0]*0+60,60))<1e9  # 占位，实际按组判断
open_cells=set()
for i in range(len(RINGS)-1):
    zc=(RINGS[i][0][2]+RINGS[i+1][0][2])/2
    for k in range(M):
        if GRP[k][0]!="F" or GRP[k][1]!=FACE_X: continue
        yc=(RINGS[i][k][1]+RINGS[i][(k+1)%M][1])/2
        if abs(zc-RZ)<=RH and abs(yc)<=RY: open_cells.add((i,k))

outer=[]; inner=[]; hole=[]
for i in range(len(RINGS)-1):
    for k in range(M):
        k2=(k+1)%M
        if (i,k) not in open_cells:
            outer += quad(RINGS[i][k],RINGS[i][k2],RINGS[i+1][k2],RINGS[i+1][k])
            inner += quad(INNER[i][k2],INNER[i][k],INNER[i+1][k],INNER[i+1][k2])
        else:
            # 洞壁：外壁四边形四边 ↔ 内壁对应四边形，构成开口的四个侧面
            O=[RINGS[i][k],RINGS[i][k2],RINGS[i+1][k2],RINGS[i+1][k]]
            I=[INNER[i][k],INNER[i][k2],INNER[i+1][k2],INNER[i+1][k]]
            for j in range(4): hole += quad(O[j],O[(j+1)%4],I[(j+1)%4],I[j])
# 底封口 / 顶盖座封口
bottom=[]; top=[]
for k in range(M):
    k2=(k+1)%M
    bottom += quad(RINGS[0][k],RINGS[0][k2],INNER[0][k2],INNER[0][k])
    top += quad(RINGS[-1][k2],RINGS[-1][k],INNER[-1][k],INNER[-1][k2])

def face_normals(tris, tags):
    T=np.asarray(tris,dtype=np.float64).reshape(-1,3,3)
    geo=np.array([(lambda n:n/np.linalg.norm(n) if np.linalg.norm(n)>1e-9 else np.array([0.,0.,1.]))(np.cross(t[1]-t[0],t[2]-t[0])) for t in T])
    acc={}
    for i,g in enumerate(tags): acc.setdefault(g,[]).append(i)
    fn={g:(lambda v:v/np.linalg.norm(v))(np.mean(geo[v],axis=0)) for g,v in acc.items()}
    return np.array([fn[g] for g in tags])
_ot=[]
for i in range(len(RINGS)-1):
    for k in range(M):
        if (i,k) not in open_cells: _ot += [(GRP[k][0],GRP[k][1])]*2
add("01_壺身外壁_帶開口",0,outer,face_normals(outer,_ot))
_it=[("I",GRP[k][1]) for i in range(len(RINGS)-1) for k in range(M) if (i,k) not in open_cells for _ in range(2)]
add("02_壺身內壁_抽殼",1,inner,face_normals(inner,_it))
add("03_根部洞口_洞壁",2,hole)
add("04_底壁_封口",1,bottom); add("05_蓋座_封口",0,top)

# ---------------- 楔形嘴：外壳 + 内流道 + 端口环带 ----------------
def ring(c,uy,vy,ay,ah,ch=.22,steps=3):
    V=[(ay,ah*(1-ch)),(ay*(1-ch),ah),(-ay*(1-ch),ah),(-ay,ah*(1-ch)),
       (-ay,-ah*(1-ch)),(-ay*(1-ch),-ah),(ay*(1-ch),-ah),(ay,-ah*(1-ch))]
    out=[]
    for i in range(8):
        Q=V[i]; R=V[(i+1)%8]
        for k in range(steps):
            s=k/steps; out.append(tuple(np.array(c)+(Q[0]+(R[0]-Q[0])*s)*uy+(Q[1]+(R[1]-Q[1])*s)*vy))
    return out
def conn(r0,r1):
    o=[];M0=len(r0)
    for k in range(M0): o+=quad(r0[k],r0[(k+1)%M0],r1[(k+1)%M0],r1[k]); return o
def connect(r0,r1):
    o=[];M0=len(r0)
    for k in range(M0): o+=quad(r0[k],r0[(k+1)%M0],r1[(k+1)%M0],r1[k])
    return o
e=math.radians(32.); d=np.array([math.cos(e),0.,math.sin(e)]); uy=np.array([0.,1.,0.])
vt=np.cross(d,uy); c0=np.array([60.,0.,RZ]); L=44.; ct=c0+d*L+np.array([0.,0.,5.]); cm=c0+d*(L*.5)+np.array([0.,0.,1.75])
O=[ring(c0-np.array([1.2,0,0]),uy,np.array([0.,0.,1.]),14.8,12.8),
   ring(c0,uy,np.array([0.,0.,1.]),14.,12.),
   ring(cm,uy,vt,12.,10.5), ring(ct,uy,vt,10.,9.)]
# 内流道（同心收缩，端口留最小通径）
I=[]
for j,r in enumerate(O):
    ctr=[c0-np.array([1.2,0,0]),c0,cm,ct][j]
    sc=[(14.8-A["wall_spout"])/14.8,(14.-A["wall_spout"])/14.,(12.-A["wall_spout"])/12.,(10.-A["wall_spout"])/10.][j]
    I.append([tuple(np.array(ctr)+sc*(np.array(q)-np.array(ctr))) for q in r])
sp_out=[];sp_in=[];tags=[]
for j in range(3):
    sp_out+=connect(O[j],O[j+1]); sp_in+=connect(I[j+1],I[j]); tags += [(j,k//3)]*len(connect(O[j],O[j+1]))
add("06_嘴體外楔_帶壁",0,sp_out,face_normals(sp_out,tags))
add("07_嘴體內流道",3,sp_in)
# 端口环带（外口 ↔ 内口），斜切端面
lip=[]
for k in range(len(O[-1])): lip+=quad(O[-1][k],O[-1][(k+1)%len(O[-1])],I[-1][(k+1)%len(I[-1])],I[-1][k])
add("08_斜切口_端面環帶",0,lip)
# 根部过渡圆角近似：4 圈渐变环（表达工程 R 角，非精确 fillet）
fil=[]
for s in range(A["root_fillet_steps"]):
    t0=s/A["root_fillet_steps"]; t1=(s+1)/A["root_fillet_steps"]
    f=lambda t:(1-math.cos(math.pi/2*t))*A["root_fillet_R"]
    r0=ring(c0+np.array([0.,0.,0.])+d*0+np.array([f(t0)*0,0,0]),uy,np.array([0.,0.,1.]),14.+f(t0),12.+f(t0))
    r1=ring(c0,uy,np.array([0.,0.,1.]),14.+f(t1),12.+f(t1))
    # 用轴向微移构成过渡带
    r0=[tuple(np.array(q)-d*f(t0)*.35) for q in r0]
    r1=[tuple(np.array(q)-d*f(t1)*.35) for q in r1]
    fil+=connect(r0,r1)
add("09_根部圓角過渡_R近似",2,fil)

TOTAL=sum(len(t) for _,_,t in PARTS); print("parts",len(PARTS),"tris",TOTAL)

# ---------------- 盖分件：子口 + 配合间隙（工程配合项） ----------------
def lathe(prof,seg=48):
    rings=[[(r*math.cos(2*math.pi*k/seg),r*math.sin(2*math.pi*k/seg),z) for k in range(seg)] for z,r in prof]
    o=[]
    for i in range(len(rings)-1):
        for k in range(seg): o+=quad(rings[i][k],rings[i][(k+1)%seg],rings[i+1][(k+1)%seg],rings[i+1][k])
    return o
cl=A["lid_clearance"]
lid=lathe([(108+cl,44-cl),(110+cl,43.5-cl),(112+cl,40-cl),(113+cl,30),(113.4+cl,14),(113.5+cl,0.1)])
# 子口（盖下止口，工程配合面）
spig=lathe([(103,40-cl),(108+cl,40-cl)])
add("10_蓋_帶配合間隙",0,lid)
add("11_蓋子口_止口",2,spig)
# 珠钮
def sph(c,r,seg=20,rings=12):
    cx,cy,cz=c;pts=[[(cx+r*math.sin(math.pi*j/rings)*math.cos(2*math.pi*k/seg),cy+r*math.sin(math.pi*j/rings)*math.sin(2*math.pi*k/seg),cz+r*math.cos(math.pi*j/rings)) for k in range(seg)] for j in range(rings+1)]
    o=[]
    for j in range(rings):
        for k in range(seg): o+=quad(pts[j][k],pts[j][(k+1)%seg],pts[j+1][(k+1)%seg],pts[j+1][k])
    return o
add("12_珠鈕",0,sph((0,0,116+cl),6.))

# ---------------- 导出 ----------------
def normals_of(name,T):
    if name in SHN: return SHN[name]
    return np.array([(lambda n:n/np.linalg.norm(n) if np.linalg.norm(n)>1e-9 else np.array([0.,0.,1.]))(np.cross(t[1]-t[0],t[2]-t[0])) for t in T])
with open(f"{OUT}/般若自在燒壺_工程化殼體.obj","w",encoding="utf-8") as f:
    f.write("# 万有灵助 v1.0.0 | 工程视角参数化壳体 | 显式设计假设 | 非生产模型\n")
    for name,mi,T in PARTS:
        f.write(f"o {name}\nusemtl {MATS[mi][0]}\n")
        N=normals_of(name,T)
        for k,t in enumerate(T):
            for p in t: f.write(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
            f.write(f"vn {N[k][0]:.4f} {N[k][1]:.4f} {N[k][2]:.4f}\n")
    vi=1;ni=1
    for name,mi,T in PARTS:
        f.write(f"g {name}\n")
        for _ in T: f.write(f"f {vi}//{ni} {vi+1}//{ni} {vi+2}//{ni}\n"); vi+=3; ni+=1
with open(f"{OUT}/般若自在燒壺_工程化殼體.mtl","w",encoding="utf-8") as f:
    for n,c in MATS: f.write(f"newmtl {n}\nKd {c[0]:.3f} {c[1]:.3f} {c[2]:.3f}\nd 1.0\n\n")
with open(f"{OUT}/般若自在燒壺_工程化殼體.stl","wb") as f:
    f.write(b"WANYOU LINGZHU v1.0.0 ENGINEERING SHELL (ASSUMPTIONS)".ljust(80,b" "))
    f.write(struct.pack("<I",TOTAL))
    for name,mi,T in PARTS:
        N=normals_of(name,T)
        for k,t in enumerate(T):
            f.write(struct.pack("<12f",*N[k],*t[0],*t[1],*t[2])); f.write(struct.pack("<H",0))
blob=bytearray();views=[];accs=[]
def av(dat,target=None):
    while len(blob)%4: blob.append(0)
    o=len(blob);blob.extend(dat);v={"buffer":0,"byteOffset":o,"byteLength":len(dat)}
    if target:v["target"]=target
    views.append(v);return len(views)-1
prims=[]
for name,mi,T in PARTS:
    pos=T.reshape(-1,3).astype(np.float32); N=normals_of(name,T).astype(np.float32)
    nor=np.repeat(N,3,axis=0)
    pv=av(pos.tobytes(),34962);nv=av(nor.tobytes(),34962)
    pa=len(accs);accs.append({"bufferView":pv,"componentType":5126,"count":len(pos),"type":"VEC3","min":pos.min(0).tolist(),"max":pos.max(0).tolist()})
    na=len(accs);accs.append({"bufferView":nv,"componentType":5126,"count":len(nor),"type":"VEC3"})
    prims.append({"attributes":{"POSITION":pa,"NORMAL":na},"material":mi,"mode":4})
g={"asset":{"version":"2.0","generator":"万有灵助 v1.0.0 engineering"},
 "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"般若自在燒壺_工程化殼體"}],
 "meshes":[{"primitives":prims}],
 "materials":[{"name":n,"pbrMetallicRoughness":{"baseColorFactor":c,"metallicFactor":.05,"roughnessFactor":.78},"doubleSided":True} for n,c in MATS],
 "buffers":[{"byteLength":len(blob)}],"bufferViews":views,"accessors":accs,
 "extras":{"status":"DESIGN ASSUMPTIONS","shrink_ratio":"UNSET","clay_body":"UNSET"}}
jb=json.dumps(g,ensure_ascii=False,separators=(",",":")).encode()
while len(jb)%4: jb+=b" "
while len(blob)%4: blob.append(0)
with open(f"{OUT}/般若自在燒壺_工程化殼體.glb","wb") as f:
    f.write(struct.pack("<4sII",b"glTF",2,12+8+len(jb)+8+len(blob)))
    f.write(struct.pack("<I4s",len(jb),b"JSON")+jb)
    f.write(struct.pack("<I4s",len(blob),b"BIN\x00")+bytes(blob))
print("glb KB",round((20+len(jb)+len(blob))/1024))

# ---------------- 轴测 + 剖切预览 ----------------
S=1.5;W,H=int(760*S),int(820*S)
ang_a=math.radians(-32); ang_b=math.radians(62)
def rot(p):
    x,y,z=p
    x2=x*math.cos(ang_a)-y*math.sin(ang_a); y2=x*math.sin(ang_a)+y*math.cos(ang_a)
    return np.array([x2, y2*math.cos(ang_b)+z*math.sin(ang_b), -y2*math.sin(ang_b)+z*math.cos(ang_b)])
allp=np.concatenate([T.reshape(-1,3) for _,_,T in PARTS])
rp=np.array([rot(p) for p in allp[::max(1,len(allp)//4000)]])
mn,mx=rp.min(0),rp.max(0); sc=min(W*.78/(mx[0]-mn[0]),H*.74/(mx[1]-mn[1]))
off=np.array([W/2-(mn[0]+mx[0])/2*sc,H/2-(mn[1]+mx[1])/2*sc])
proj=lambda p:(off[0]+rot(p)[0]*sc,H-(off[1]+rot(p)[1]*sc))
light=np.array([.45,-.7,.55]); light/=np.linalg.norm(light)
def clip_y(tri, ymax=0.0):
    """Sutherland-Hodgman：保留 y<=ymax 的半空间，返回多边形顶点"""
    poly=list(tri); out=[]
    for i in range(len(poly)):
        P=poly[i]; Q=poly[(i+1)%len(poly)]
        inP=P[1]<=ymax+1e-9; inQ=Q[1]<=ymax+1e-9
        if inP: out.append(P)
        if inP!=inQ:
            s=(ymax-P[1])/(Q[1]-P[1])
            out.append(tuple(np.array(P)+s*(np.array(Q)-np.array(P))))
    return out

def render(path, cut=False, title=""):
    img=Image.new("RGB",(W,H),"#f6f1e7"); dr=ImageDraw.Draw(img)
    cx,cy=proj((0,0,-2)); dr.ellipse((cx-110*S,cy-15*S,cx+110*S,cy+15*S),fill="#e8e0d0")
    arr=np.array(img); zb=np.full((H,W),-1e9); cuts=[]
    for name,mi,T in PARTS:
        col=np.array(MATS[mi][1][:3])*255; N=normals_of(name,T)
        for k,t0 in enumerate(T):
            poly=clip_y(t0) if cut else list(t0)
            if len(poly)<3: continue
            n=N[k]; lam=.50+.48*max(0.,float(np.dot(n,light)))+.08*max(0.,float(-np.dot(n,light)))
            c=tuple(int(max(0,min(255,v))) for v in col*lam)
            # 记录截面边（y≈0 的边）供截面着色
            if cut:
                for j in range(len(poly)):
                    P,Q=poly[j],poly[(j+1)%len(poly)]
                    if abs(P[1])<1e-6 and abs(Q[1])<1e-6: cuts.append((P,Q))
            for j in range(1,len(poly)-1):
                t=(poly[0],poly[j],poly[j+1])
                rp3=[rot(q) for q in t]; pts=[proj(q) for q in t]
                (x1,y1),(x2,y2),(x3,y3)=pts
                x0=max(0,int(min(x1,x2,x3))); xe=min(W-1,int(max(x1,x2,x3))+1)
                y0=max(0,int(min(y1,y2,y3))); ye=min(H-1,int(max(y1,y2,y3))+1)
                if xe<x0 or ye<y0: continue
                X,Y=np.meshgrid(np.arange(x0,xe+1)+.5,np.arange(y0,ye+1)+.5)
                den=(y2-y3)*(x1-x3)+(x3-x2)*(y1-y3)
                if abs(den)<1e-9: continue
                w1=((y2-y3)*(X-x3)+(x3-x2)*(Y-y3))/den; w2=((y3-y1)*(X-x3)+(x1-x3)*(Y-y3))/den; w3=1-w1-w2
                m=(w1>=-1e-5)&(w2>=-1e-5)&(w3>=-1e-5); dz=w1*rp3[0][2]+w2*rp3[1][2]+w3*rp3[2][2]
                sub=zb[y0:ye+1,x0:xe+1]; up=m&(dz>sub+1e-5); sub[up]=dz[up]
                arr[y0:ye+1,x0:xe+1][up]=np.array(c,dtype=np.uint8)
    im=Image.fromarray(arr)
    if cut:
        d0=ImageDraw.Draw(im)
        for P,Q in cuts:
            a1,b1=proj(P),proj(Q)
            d0.line((a1[0],a1[1],b1[0],b1[1]),fill=(158,113,87),width=3)  # 截面：暖棕标出壁厚
    im=im.resize((760,820),Image.LANCZOS); d=ImageDraw.Draw(im)
    fp="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
    d.text((26,22),title,font=ImageFont.truetype(fp,25),fill="#2a2622")
    sub2="剖切面以暖棕標出 | 顯式設計假設 | 非生產模型 | 萬有靈助 v1.0.0" if cut else "工程視角 | 顯式設計假設 | 非生產模型 | 萬有靈助 v1.0.0"
    d.text((26,60),sub2,font=ImageFont.truetype(fp,15),fill="#7a6f5c")
    im.save(path)
render(f"{OUT}/工程化軸測預覽.png",False,"般若自在燒壺 · 工程化殼體")
render(f"{OUT}/工程化剖切預覽.png",True,"剖切檢驗 · 壁厚與貫通流道")
print("parts(final)",len(PARTS),"tris(final)",sum(len(x) for _,_,x in PARTS))

# ---------------- 二维工程剖面示意（XZ 平面，代码自绘，非 AI 生成） ----------------
def engineering_section(path):
    PW,PH=1000,760; im=Image.new("RGB",(PW,PH),"#f6f1e7"); d=ImageDraw.Draw(im)
    fp="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
    FT=lambda s:ImageFont.truetype(fp,s)
    sc=2.35; ox,oy=330,640
    P=lambda x,z:(ox+x*sc, oy-z*sc)
    ink="#3a3630"; dim="#7a6f5c"; gold="#a8802f"; brown="#9e7157"; fill="#e7ddc9"
    # 外轮廓（正视，XZ）
    outer=[(-56,0),(-60,10),(-60,70),(-56,88),(-48,104),(-44,108),(44,108),(48,104),(56,88),(60,70),(60,10),(56,0)]
    inner=[(-52,5),(-56,10),(-56,70),(-52,87),(-44,100),(-40,104),(40,104),(44,100),(52,87),(56,70),(56,10),(52,5)]
    # 壁厚带填充
    d.polygon([P(*q) for q in outer]+[P(*q) for q in inner[::-1]],fill=fill)
    d.line([P(*q) for q in outer]+[P(*outer[0])],fill=ink,width=3)
    d.line([P(*q) for q in inner]+[P(*inner[0])],fill=ink,width=2)
    # 盖 + 子口 + 配合间隙
    d.line([P(-44,108.8),P(-40,113.4),P(0,114.2),P(40,113.4),P(44,108.8)],fill=ink,width=3)
    d.line([P(-40,103),P(-40,108.8)],fill=brown,width=3); d.line([P(40,103),P(40,108.8)],fill=brown,width=3)
    d.ellipse([P(-6,116)[0]-11,P(-6,116)[1]-11,P(6,116)[0]+11,P(6,116)[1]+11],outline=ink,width=2)
    # 右侧楔嘴：外壳双线 + 内流道双线（贯通到壶腔）
    e=math.radians(32.); dx, dz=math.cos(e),math.sin(e)
    c0=(60,80); L=44; tip=(c0[0]+dx*L, c0[1]+dz*L+5)
    def ln(a,b,c="#3a3630",w=3): d.line([P(*a),P(*b)],fill=c,width=w)
    # 外壳上下缘
    ln((60,92),(tip[0],tip[1]+9)); ln((60,68),(tip[0],tip[1]-9))
    ln((tip[0],tip[1]+9),(tip[0],tip[1]-9),brown,3)   # 斜切端面
    # 内流道（壁厚 3.2）
    ln((60,88.8),(tip[0]-3.2,tip[1]+5.8),brown,2); ln((60,71.2),(tip[0]-3.2,tip[1]-5.8),brown,2)
    ln((tip[0]-3.2,tip[1]+5.8),(tip[0]-3.2,tip[1]-5.8),brown,2)
    # 根部洞口（壶身 +X 棱面开口）
    ln((60,89),(60,71),gold,5)
    # 根部圆角示意
    d.arc([P(57,88)[0]-14,P(57,88)[1]-14,P(57,88)[0]+14,P(57,88)[1]+14],0,120,fill=gold,width=2)
    d.arc([P(57,72)[0]-14,P(57,72)[1]-14,P(57,72)[0]+14,P(57,72)[1]+14],240,360,fill=gold,width=2)
    # 标注
    d.text((26,24),"工程剖面示意 · 連接處 → 壺口",font=FT(30),fill=ink)
    d.text((26,66),"顯式設計假設 · 非生產圖紙 · 萬有靈助 v1.0.0",font=FT(16),fill=dim)
    notes=[("t 身 = 4.0（假設）",(60,180)),("t 嘴 = 3.2（假設）",(60,214)),
           ("根部 R ≈ 3.0（近似）",(60,248)),("洞口 20×18（格點近似）",(60,282)),
           ("最小通徑 ≈ 10.8（假設）",(60,316)),("蓋口間隙 0.8（假設）",(60,350)),
           ("拔模 1.5°（假設）",(60,384)),
           ("收縮率 / 泥料 / 燒成曲線 / 公差",(60,430)),
           ("均為 UNSET，待真實工藝方給定",(60,456))]
    for s,(x,y) in notes:
        d.text((x,y),s,font=FT(17),fill="#9c3a2e" if ("UNSET" in s or "收縮率" in s) else gold)
    d.text((26,PH-52),"米色帶 = 壁厚截面；暖棕雙線 = 貫通流道與端面；金色 = 根部開口與 R 角；紅字 = 不可臆造、待確認",font=FT(15),fill=dim)
    im.save(path)
engineering_section(f"{OUT}/工程剖面示意.png")

print("previews saved")
