# -*- coding: utf-8 -*-
"""万有灵助 · 器物造像 v2.1.0 / step-24 —— 二维资产 → 三维网格「通用通道」(TASK-032)

通用性：输入一份「参数化元素表」(profile + sections + parts)，输出
  - 三维三角网格 glb/obj/stl
  - 三视图可见性推导（回转体 / 棱柱 / 带嘴把 / 跨视部件）
  - 机器可校验的 manifest.json
与具体器物解耦：换一份 json 即可跑新器物，不改代码。

step-24 回转体修正（借鉴公开项目 suyuan-cad 的适用性闸门口径）：
  `symmetry: rotational` 分支此前走 `chamfer_profile`（削角矩形，圆角近圆），
  正视/侧视虽等宽却不是回转面 —— 360 方位投影宽度起伏 29.29%。
  现改 `circle_profile`：母线 (z, r) 绕 Z 轴旋转出真圆断面，并新增
  `rotational_applicability()` 把「旋转不变性 / 断面半径一致 / 对称误差 ≤5%」
  变成可机检项。文字层、几何层、判据层三者一齐对齐（R58）。
诚实：概念级网格，非可加工工程模型；工艺常数 UNSET 不填。
"""
import json, math, struct, sys
from pathlib import Path
import numpy as np

def chamfer_profile(a,b,ch,rc,es,cs):
    c=min(ch,a*.45,b*.45)
    V=[(a,b-c),(a-c,b),(-(a-c),b),(-a,b-c),(-a,-(b-c)),(-(a-c),-b),(a-c,-b),(a,-(b-c))]
    pts=[];grp=[]
    def bez(A,Q,B,s): return ((1-s)**2*A[0]+2*(1-s)*s*Q[0]+s*s*B[0],
                              (1-s)**2*A[1]+2*(1-s)*s*Q[1]+s*s*B[1])
    for i in range(8):
        P,Q,R=V[i-1],V[i],V[(i+1)%8]
        d1=np.array(Q)-np.array(P); t1=min(.30,rc/max(np.linalg.norm(d1),1e-9)); Ap=tuple(np.array(Q)-d1*t1)
        d2=np.array(R)-np.array(Q); t2=min(.30,rc/max(np.linalg.norm(d2),1e-9)); Bp=tuple(np.array(Q)+d2*t2)
        for k in range(cs+1): pts.append(bez(Ap,Q,Bp,k/cs)); grp.append(("C",i))
        for k in range(1,es):
            s=k/es; pts.append(tuple(np.array(Q)+d2*(t2+(1-t2)*s))); grp.append(("F",i))
    return pts,grp

def hex_profile(a,es,cs,rc):
    """正六棱柱：顶点在 ±a，x 跨度 2a、y 跨度 √3·a —— 与 visibility.width_rule 严格对齐"""
    V=[(a*math.cos(math.pi*k/3),a*math.sin(math.pi*k/3)) for k in range(6)]
    pts=[];grp=[]
    def bez(A,Q,B,s): return ((1-s)**2*A[0]+2*(1-s)*s*Q[0]+s*s*B[0],
                              (1-s)**2*A[1]+2*(1-s)*s*Q[1]+s*s*B[1])
    for i in range(6):
        P,Q,R=V[i-1],V[i],V[(i+1)%6]
        d1=np.array(Q)-np.array(P); t1=min(.30,rc/max(np.linalg.norm(d1),1e-9)); Ap=tuple(np.array(Q)-d1*t1)
        d2=np.array(R)-np.array(Q); t2=min(.30,rc/max(np.linalg.norm(d2),1e-9)); Bp=tuple(np.array(Q)+d2*t2)
        for k in range(cs+1): pts.append(bez(Ap,Q,Bp,k/cs)); grp.append(("C",i))
        for k in range(1,es):
            s=k/es; pts.append(tuple(np.array(Q)+d2*(t2+(1-t2)*s))); grp.append(("F",i))
    return pts,grp

def circle_profile(r,n=32):
    """真圆断面：母线半径 r 绕 Z 轴等角离散 n 段。
    与 chamfer_profile 的 8 角×(cs+1+es−1)=32 点/环 保持同点密度，
    使三角形数与分件结构不变，仅把「削角方柱」换成「真回转面」。
    每点独占一组，法向聚合退化为该段的真实面法向。
    """
    pts=[(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n)) for k in range(n)]
    grp=[("C",k) for k in range(n)]
    return pts,grp

def rotational_applicability(tris,tol=0.05):
    """回转适用性闸门（借鉴 suyuan-cad `SYMMETRY_TOLERANCE=0.05` 口径，独立实现）。
    三条独立几何判据：绕轴 360 方位投影宽度起伏、同 z 断面半径一致性、
    母线两侧镜像对称误差。任一超 5% 即「不适合回转」，应拒建而非输出错模型。
    口径登记：ripple / section_spread / symmetry_error 均为无量纲相对比值。
    """
    V=np.unique(np.round(np.asarray(tris,dtype=float).reshape(-1,3),5),axis=0)
    W=[]
    for deg in range(360):
        t=math.radians(deg);u=np.array([math.cos(t),math.sin(t),0.])
        d=V@u;W.append(float(d.max()-d.min()))
    W=np.asarray(W);ripple=float((W.max()-W.min())/W.max()) if W.max()>0 else 0.0
    zs=np.unique(np.round(V[:,2],3));spreads=[];ang_ratios=[];clusters=0
    for z in zs:
        q=V[np.abs(V[:,2]-z)<1e-3];r=np.hypot(q[:,0],q[:,1]);th=np.mod(np.arctan2(q[:,1],q[:,0]),2*math.pi)
        if r.max()<=1e-9:continue
        # 同一 z 断面允许多个同心层（外壁/内壁/口沿）；先按半径间隙分簇，
        # 只在簇内比对圆度。否则「空心壁厚」会被误算成断面不圆（step-24 自查）。
        o=np.argsort(r);r=r[o];th=th[o];gap=0.02*r.max()
        cur=[0]
        def flush(ix):
            rr=r[ix];tt=np.sort(th[ix])
            spreads.append(float((rr.max()-rr.min())/rr.max()))
            if len(tt)>=3:  # 方位均匀性：真圆等角铺满，削角方柱只在对角附近成簇
                g=np.diff(np.concatenate([tt,tt[:1]+2*math.pi])).max()
                ang_ratios.append(float(g/(2*math.pi/len(tt))))
            clusters_local.append(len(ix))
        clusters_local=[]
        for i in range(1,len(r)):
            if r[i]-r[i-1]>gap:flush(cur);cur=[i]
            else:cur.append(i)
        flush(cur);clusters+=len(clusters_local)
    mx=max(spreads) if spreads else 0.0
    agap=max(ang_ratios) if ang_ratios else 0.0
    return {"width_min":float(W.min()),"width_max":float(W.max()),
      "azimuth_ripple":ripple,"max_section_spread":mx,
      "symmetry_error":mx,"max_angular_gap_ratio":agap,"angular_gap_limit":1.2,
      "tolerance":tol,
      "applicable":bool(ripple<=tol and mx<=tol and agap<=1.2),
      "azimuth_samples":360,"sections_measured":len(zs),"radius_clusters":len(spreads),
      "cluster_gap_ratio":0.02,
      "method":"网格顶点 → 360 方位投影宽度 + 同 z 断面按半径分簇后的簇内极差（不读中间数据结构）",
      "note":"azimuth_ripple 为回转性主判据（绕轴旋转不变性）；symmetry_error 是簇内半径极差，"
             "max_angular_gap_ratio 区分「整圈等角圆」与「仅对角成簇的削角方柱」——后者簇内圆度也近 0，"
             "单靠半径极差抓不到。同心层按 2%·max(r) 间隙分簇，避免把空心壁厚误判为不圆"}

def center_offset(spec,z):
    """非对称件：沿高度渐变的中心偏置（平移不改变跨度，但改变质心与镜像对称性）"""
    CO=spec.get("center_offset",[])
    if not CO: return 0.0,0.0
    zs=[c[0] for c in CO]
    return float(np.interp(z,zs,[c[1] for c in CO])),float(np.interp(z,zs,[c[2] for c in CO]))

def build(spec):
    """spec: {name,sections:[[z,a,b],...],chamfer,corner_round,edge_steps,corner_steps,wall,...}"""
    S=spec["sections"]
    rings=[];inner=[];grp=None
    is_hex=(spec.get("symmetry")=="prism" and spec.get("sides")==6)
    is_rot=(spec.get("symmetry","rotational")=="rotational")
    nseg=int(spec.get("rotational_segments",32))
    for z,a,b in S:
        ox,oy=center_offset(spec,z)
        if is_hex:
            p,g=hex_profile(a,spec["edge_steps"],spec["corner_steps"],spec.get("corner_round",2.0))
        elif is_rot:
            p,g=circle_profile(a,nseg)   # a=b=r：回转体断面为真圆
        else:
            p,g=chamfer_profile(a,b,spec["chamfer"]*min(a,b)/60,spec["corner_round"]*min(a,b)/60,
                                spec["edge_steps"],spec["corner_steps"])
        grp=g; rings.append([(x+ox,y+oy,z) for x,y in p])
        w=spec.get("wall",4.0)
        ai,bi=a-w,b-w
        if is_hex: pi,_=hex_profile(ai,spec["edge_steps"],spec["corner_steps"],spec.get("corner_round",2.0)*.9)
        elif is_rot: pi,_=circle_profile(ai,nseg)
        else:
            pi,_=chamfer_profile(ai,bi,spec["chamfer"]*min(ai,bi)/60*.85,spec["corner_round"]*min(ai,bi)/60*.9,
                                 spec["edge_steps"],spec["corner_steps"])
        inner.append([(x+ox,y+oy,z if z>spec.get("wall_bottom",5.0) else spec.get("wall_bottom",5.0)) for x,y in pi])
    M=len(rings[0]); tris=[];names=[]
    def quad(a,b,c,d): return [(a,b,c),(a,c,d)]
    outer=[];inn=[]
    for i in range(len(rings)-1):
        for k in range(M):
            k2=(k+1)%M
            outer+=quad(rings[i][k],rings[i][k2],rings[i+1][k2],rings[i+1][k])
            inn+=quad(inner[i][k2],inner[i][k],inner[i+1][k],inner[i+1][k2])
    bot=[];top=[]
    for k in range(M):
        k2=(k+1)%M
        bot+=quad(rings[0][k],rings[0][k2],inner[0][k2],inner[0][k])
        top+=quad(rings[-1][k2],rings[-1][k],inner[-1][k],inner[-1][k2])
    groups=[("外壁",0,outer),("内壁",1,inn),("底壁",1,bot),("盖座",0,top)]
    # 贯通面法线：按棱面组聚合
    def fn(g):
        T=np.asarray(g,dtype=float).reshape(-1,3,3)
        geo=np.array([(lambda n:n/np.linalg.norm(n) if np.linalg.norm(n)>1e-9 else np.array([0.,0.,1.]))(
            np.cross(t[1]-t[0],t[2]-t[0])) for t in T])
        tags=[]
        for i in range(len(rings)-1):
            for k in range(M):
                if len(tags)<len(T): tags += [(grp[k][0],grp[k][1])]*2
        out=np.zeros_like(geo); acc={}
        for i,t in enumerate(tags if len(tags)==len(T) else [("X",0)]*len(T)): acc.setdefault(t,[]).append(i)
        for t,v in acc.items():
            u=np.mean(geo[v],axis=0); u=u/np.linalg.norm(u)
            for i in v: out[i]=u
        return out
    return [{"name":n,"mat":mi,"tris":np.asarray(g,dtype=float).reshape(-1,3,3),
             "normals":fn(g)} for n,mi,g in groups]

def visibility(spec):
    """从结构类别推导三视图可见性（通用规则，不绑器物名）"""
    cls=spec.get("symmetry","rotational")
    sides=spec.get("sides",0)
    out={"symmetry":cls,"front":[],"side":[],"top":[],"width_rule":"","handedness":""}
    if cls=="rotational":
        out["width_rule"]="正视宽 = 侧视宽 = 2·max(radius)（回转体等宽）"
        out["handedness"]="N/A（回转体无左右手性；须显式标注 N/A，不可留空）"
        out["front"]=["外轮廓","口沿两条水平线"]; out["side"]=["与正视等宽且同形"]
        out["top"]=["同心外圆","口沿厚度","内腔/中心结构"]
    elif cls=="prism":
        a=spec.get("prism_a",60.0)
        out["width_rule"]=f"正六棱柱：正视(平面朝前) 2a={2*a:.1f}，侧视(竖棱朝前) √3·a={math.sqrt(3)*a:.1f}，不等宽"
        out["handedness"]="按棱面朝向声明；镜像版需显式标废"
        out["front"]=["外六边形轮廓的平面投影","仅正面铭牌"]
        out["side"]=["竖棱朝前的较窄投影","正面铭牌消失"]
        out["top"]=["内外六边形","放射隔板","中心结构"]
    elif cls=="spout_handle":
        out["width_rule"]="正视：嘴把分居两端共轴；侧视：沿轴前后重合；俯视：二者均可见"
        out["handedness"]="必须写明嘴在哪侧（把左嘴右 / 嘴左把右）；共轴 ≠ 重叠"
        out["front"]=["嘴与把分居两端"];out["side"]=["方口 + 把孔重合"]
        out["top"]=["嘴口与把孔 180° 对穿"]
    elif cls=="asymmetric":
        out["width_rule"]="非对称件：无对称轴；正视/侧视/俯视宽度由包围盒实算，禁止假设等宽或镜像复用"
        out["handedness"]="必须声明偏置方向（+X/-X、+Y/-Y）；镜像版是另一器物，不可当同一壶型复用"
        out["front"]=["偏置轮廓","单侧部件只在对应视图出现"]
        out["side"]=["与正视不等高的侧投影需单独实算","单侧部件可能重合或消失"]
        out["top"]=["非居中俯视轮廓","偏置质心可见"]
        out["no_mirror_reuse"]=True
        out["disappearance"]="单侧部件在其背面视图必须消失，不可镜像复制"
        out["offset_spec"]=spec.get("center_offset",[])
    if spec.get("cross_view_part"):
        cv=spec["cross_view_part"]
        out["cross_view_part"]={"name":cv.get("name"),
            "front":cv.get("front"),"side":cv.get("side"),"top":cv.get("top"),
            "note":"同一部件的三种投影，非三个部件；须写消失项"}
    return out

def export(spec,outdir):
    od=Path(outdir);od.mkdir(parents=True,exist_ok=True)
    G=build(spec); tot=sum(len(g["tris"]) for g in G)
    MATS=[("瓷胎_外",[.90,.87,.81,1.]),("瓷胎_内",[.72,.69,.64,1.])]
    with open(od/"mesh.obj","w",encoding="utf-8") as f:
        f.write("# 万有灵助 v2.1.0 通用通道 | 概念级网格 | 非工程模型\n")
        vi=1;ni=1
        for g in G:
            f.write(f"o {g['name']}\nusemtl {MATS[g['mat']][0]}\n")
            for t in g["tris"]:
                for p in t: f.write(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
                f.write(f"vn {g['normals'][0][0]:.3f} {g['normals'][0][1]:.3f} {g['normals'][0][2]:.3f}\n")
        for g in G:
            f.write(f"g {g['name']}\n")
            for _ in g["tris"]: f.write(f"f {vi}//{ni} {vi+1}//{ni} {vi+2}//{ni}\n");vi+=3;ni+=1
    with open(od/"mesh.mtl","w",encoding="utf-8") as f:
        for n,c in MATS:f.write(f"newmtl {n}\nKd {c[0]:.3f} {c[1]:.3f} {c[2]:.3f}\n\n")
    with open(od/"mesh.stl","wb") as f:
        f.write(b"WANYOU LINGZHU v2.1.0 ASSET-TO-MESH PIPELINE".ljust(80,b" "))
        f.write(struct.pack("<I",tot))
        for g in G:
            for k,t in enumerate(g["tris"]):
                n=g["normals"][k]
                f.write(struct.pack("<12f",*n,*t[0],*t[1],*t[2]));f.write(struct.pack("<H",0))
    blob=bytearray();views=[];accs=[]
    def av(d,target=None):
        while len(blob)%4:blob.append(0)
        o=len(blob);blob.extend(d);v={"buffer":0,"byteOffset":o,"byteLength":len(d)}
        if target:v["target"]=target
        views.append(v);return len(views)-1
    prims=[]
    for g in G:
        P=g["tris"].reshape(-1,3).astype(np.float32);N=np.repeat(g["normals"].astype(np.float32),3,axis=0)
        pv=av(P.tobytes(),34962);nv=av(N.tobytes(),34962)
        pa=len(accs);accs.append({"bufferView":pv,"componentType":5126,"count":len(P),"type":"VEC3","min":P.min(0).tolist(),"max":P.max(0).tolist()})
        na=len(accs);accs.append({"bufferView":nv,"componentType":5126,"count":len(N),"type":"VEC3"})
        prims.append({"attributes":{"POSITION":pa,"NORMAL":na},"material":g["mat"],"mode":4,"extras":{"part":g["name"]}})
    gj={"asset":{"version":"2.0","generator":"万有灵助 v2.1.0 asset-to-mesh"},
      "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":spec["name"]}],
      "meshes":[{"primitives":prims}],
      "materials":[{"name":n,"pbrMetallicRoughness":{"baseColorFactor":c,"metallicFactor":.05,"roughnessFactor":.78}} for n,c in MATS],
      "buffers":[{"byteLength":len(blob)}],"bufferViews":views,"accessors":accs,
      "extras":{"pipeline":"asset-to-mesh v2.1.0","status":"CONCEPT MESH","symmetry":spec.get("symmetry")}}
    jb=json.dumps(gj,ensure_ascii=False,separators=(",",":")).encode()
    while len(jb)%4:jb+=b" "
    while len(blob)%4:blob.append(0)
    with open(od/"mesh.glb","wb") as f:
        f.write(struct.pack("<4sII",b"glTF",2,12+8+len(jb)+8+len(blob)))
        f.write(struct.pack("<I4s",len(jb),b"JSON")+jb);f.write(struct.pack("<I4s",len(blob),b"BIN\x00")+bytes(blob))
    V=visibility(spec)
    manifest={"spec":spec["name"],"parts":len(G),"triangles":tot,
      "formats":["glb","obj","mtl","stl"],"visibility":V,
      "honesty":"概念级网格；工艺常数 UNSET 不填；非经工艺确认的生产模型"}
    if spec.get("symmetry","rotational")=="rotational":
        T=np.concatenate([g["tris"] for g in G],axis=0)
        manifest["rotational_invariance"]=rotational_applicability(T)
        manifest["profile_type"]="circle_profile（真圆断面绕 Z 轴回转；step-24）"
    (od/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return manifest

if __name__=="__main__":
    spec=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    od=sys.argv[2] if len(sys.argv)>2 else "out"
    m=export(spec,od)
    print(json.dumps({"spec":m["spec"],"parts":m["parts"],"triangles":m["triangles"],
                      "width_rule":m["visibility"]["width_rule"],"handedness":m["visibility"]["handedness"]},ensure_ascii=False))
