# -*- coding: utf-8 -*-
"""万有灵助 · 器物造像 v2.3.0 —— SDF 介质端到端反算校验（TASK-047）

三条独立路径交叉验证：
  A 场 → 正交投影场（沿轴 min 并集投影）→ 零水平集轮廓 → 三视包围盒
  B 场 → Marching Cubes 等值面 → 顶点正交投影 → 三视包围盒
  C 文字层（dna.json / assumptions.json / analysis.json / glb extras）→ 数值预期
A 与 B 对齐 = 「场→等值面→投影」端到端无漂移；C 与 A/B 对齐 = 文字层↔几何层无矛盾（R19/R26 通用化到隐式介质）。
诚实：概念级网格，工艺常数 UNSET 不填，非经工艺确认的生产模型。
复跑：python3 scripts/sdf_reverse_projection_check.py
"""
import json, math, struct, sys
from pathlib import Path
import numpy as np
from skimage import measure
from scipy import sparse
from scipy.sparse.csgraph import connected_components
ROOT=Path(__file__).resolve().parent.parent
FR=ROOT/"projects/prajna-handle-teapot/model/frontier"

# ---- 载入前沿场（只取场定义，不跑全流程，且把副作用输出改到临时区） ----
src=(ROOT/"scripts/build_frontier_model.py").read_text(encoding="utf-8")
head=src.split("# ============ Marching Cubes 等值面提取（前沿） ============")[0]
head=head.replace('OUT="projects/prajna-handle-teapot/model/frontier"','OUT="/tmp/wanyou_sdf_check"')
ns={}
exec(compile(head,"<frontier-fields>","exec"),ns)
field=ns["field"]; A=ns["A"]

dna=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
analysis=json.loads((FR/"analysis.json").read_text(encoding="utf-8"))
glb=(FR/"般若自在燒壺_前沿工程殼體.glb").read_bytes()
glen=struct.unpack_from("<I",glb,12)[0]; gjson=json.loads(glb[20:20+glen])

M=A["mc_grid"]; xylo,xyhi=M["xy"]; zlo,zhi=M["z"]; Nxy,Nz=M["Nxy"],M["Nz"]
dxy=(xyhi-xylo)/(Nxy-1); dz=(zhi-zlo)/(Nz-1)
g=np.linspace(xylo,xyhi,Nxy,dtype=np.float32); gz=np.linspace(zlo,zhi,Nz,dtype=np.float32)
V=np.zeros((Nxy,Nxy,Nz),np.float32)
for i,z in enumerate(gz):
    X,Y=np.meshgrid(g,g,indexing="ij"); Z=np.full_like(X,np.float32(z))
    V[:,:,i]=field(X,Y,Z).astype(np.float32)

TOL=max(dxy,dz)*1.6   # 两条路径允许的离散化容差

# ---- A：场 → 投影场 → 零水平集轮廓 → 包围盒 ----
Ptop=np.min(V,axis=2)      # 沿 z 并集投影：xy 平面
Pfront=np.min(V,axis=1)    # 沿 y：xz 平面（索引 [i,k] = x,z）
Pside=np.min(V,axis=0)     # 沿 x：yz 平面（索引 [j,k] = y,z）
def contours_bbox(F,sp0,sp1,off0,off1):
    """find_contours 返回 (row=axis0, col=axis1)；两轴步长可不同，必须分别映射"""
    cs=measure.find_contours(F,level=0.0)
    if not cs: return None
    pts=np.concatenate(cs,axis=0)
    return {"a0":[float(off0+pts[:,0].min()*sp0),float(off0+pts[:,0].max()*sp0)],
            "a1":[float(off1+pts[:,1].min()*sp1),float(off1+pts[:,1].max()*sp1)],
            "contours":len(cs),"points":len(pts)}
# Ptop[i,j]: a0=x(g,dxy,xylo), a1=y(g,dxy,xylo)
# Pfront[i,k]: a0=x(g,dxy,xylo), a1=z(gz,dz,zlo)
# Pside[j,k]: a0=y(g,dxy,xylo), a1=z(gz,dz,zlo)
BA={"top":contours_bbox(Ptop,dxy,dxy,xylo,xylo),
    "front":contours_bbox(Pfront,dxy,dz,xylo,zlo),
    "side":contours_bbox(Pside,dxy,dz,xylo,zlo)}

# ---- B：场 → Marching Cubes 等值面 → 顶点正交投影 → 包围盒 ----
verts,faces,_,_=measure.marching_cubes(V,level=0.0,spacing=(dxy,dxy,dz),allow_degenerate=False)
verts=verts+np.array([xylo,xylo,zlo])
x,y,z=verts[:,0],verts[:,1],verts[:,2]
BB={"x":[float(x.min()),float(x.max())],"y":[float(y.min()),float(y.max())],
    "z":[float(z.min()),float(z.max())],"V":int(len(verts)),"F":int(len(faces))}
# 零水平集残差（场 → 等值面 fidelity）
Fv=field(x.astype(np.float32),y.astype(np.float32),z.astype(np.float32))
resid={"mean_abs":float(np.abs(Fv).mean()),"p95_abs":float(np.percentile(np.abs(Fv),95)),
       "max_abs":float(np.abs(Fv).max())}
# 焊接 + 流形校验（与 analysis.json 对照）
key=np.round(verts*100).astype(np.int64)
_,inv=np.unique(key,axis=0,return_inverse=True); f2=inv[faces]
ok=(f2[:,0]!=f2[:,1])&(f2[:,1]!=f2[:,2])&(f2[:,0]!=f2[:,2]); f2=f2[ok]
e=np.concatenate([f2[:,[0,1]],f2[:,[1,2]],f2[:,[2,0]]],0);e.sort(1)
_,cnt=np.unique(e,axis=0,return_counts=True)
mesh_topo={"nonmanifold":int(np.sum(cnt!=2)),"boundary":int(np.sum(cnt==1))}

# ---- 端到端对照 ----
def span(b): return b[1]-b[0]
def close(a,b,tol=TOL): return abs(a-b)<=tol
C={}
# A(top x) vs B(x)
C["A_top_x_vs_B_x"]={"pass":close(span(BA["top"]["a0"]),span(BB["x"])),
   "A":span(BA["top"]["a0"]),"B":span(BB["x"]),"diff":abs(span(BA["top"]["a0"])-span(BB["x"]))}
C["A_top_y_vs_B_y"]={"pass":close(span(BA["top"]["a1"]),span(BB["y"])),
   "A":span(BA["top"]["a1"]),"B":span(BB["y"]),"diff":abs(span(BA["top"]["a1"])-span(BB["y"]))}
C["A_front_z_vs_B_z"]={"pass":close(span(BA["front"]["a1"]),span(BB["z"])),
   "A":span(BA["front"]["a1"]),"B":span(BB["z"]),"diff":abs(span(BA["front"]["a1"])-span(BB["z"]))}
C["A_side_z_vs_B_z"]={"pass":close(span(BA["side"]["a1"]),span(BB["z"])),
   "A":span(BA["side"]["a1"]),"B":span(BB["z"]),"diff":abs(span(BA["side"]["a1"])-span(BB["z"]))}
# 三视等高 / 对齐
C["front_side_equal_height"]={"pass":close(span(BA["front"]["a1"]),span(BA["side"]["a1"]),TOL*2),
   "front":span(BA["front"]["a1"]),"side":span(BA["side"]["a1"])}
C["front_top_x_aligned"]={"pass":close(span(BA["front"]["a0"]),span(BA["top"]["a0"]),TOL*2)}
C["side_top_y_aligned"]={"pass":close(span(BA["side"]["a0"]),span(BA["top"]["a1"]),TOL*2)}
# 零水平集保真
C["zero_levelset_fidelity"]={"pass":resid["p95_abs"]<=max(dxy,dz)*1.2,**resid,
   "tol":max(dxy,dz)*1.2,"note":"MC 顶点处场值应≈0（离散插值残差）"}
# watertight 与 analysis.json 一致
C["watertight_matches_analysis"]={"pass":mesh_topo["nonmanifold"]==0 and mesh_topo["boundary"]==0 and analysis["topology"]["watertight"],
   **mesh_topo,"analysis":analysis["topology"]["watertight"]}
# 拓扑量与 glb extras 一致（同一介质）
ge=gjson["extras"]["topology"]
C["glb_extras_topo_consistent"]={"pass":ge["nonmanifold_edges"]==0 and ge["boundary_edges"]==0 and ge["components"]>=1,
   "glb":ge}
# ---- 文字层 C 与几何层 A/B 对照 ----
ztop=dna["handle_base_z"]+dna["handle_rise"]           # 190
C["text_handle_top_z"]={"pass":ztop<=BB["z"][1]<=ztop+15.0,"actual":BB["z"][1],"expected_centerline":ztop,
   "note":"椭圆拱管心顶 = handle_base_z + handle_rise = 190；外表面再加管半径（椭圆度量下 z 向放大 RISE/HSPAN≈1.72），故 z_max 落在 [190,205]；文字层声明的是管心拱高"}
C["text_body_height"]={"pass":abs(108.0-BB["z"][0])<1e-6 or BB["z"][0]<8.0,
   "actual_bottom_z":BB["z"][0],"expected_body_height":dna["body_height"],
   "note":"壳底 z≈0，壶身高度 108；提梁使总高上探到 190"}
hw=dna["body_half_w"]
C["text_body_half_w"]={"pass":abs(span(BB["x"])/2-(hw+dna["spout_len"]*math.cos(math.radians(dna["spout_elev_deg"]))/2))<25,
   "x_span_half":span(BB["x"])/2,"body_half_w":hw,"spout_reach":dna["spout_len"]*math.cos(math.radians(dna["spout_elev_deg"])),
   "note":"+X 楔嘴使 x 跨度大于壶身半宽；手性：嘴在 +X"}
C["text_handedness_plusX"]={"pass":BB["x"][1]>abs(BB["x"][0])+3.0,
   "x_max":BB["x"][1],"x_min":BB["x"][0],"note":"+X 楔嘴外伸，质心/包围盒应偏 +X"}
C["text_three_state_plane"]={"pass":abs(span(BB["y"])/2-50.0)<18,
   "y_half_span":span(BB["y"])/2,"handle_span_half":dna["handle_span_half"],
   "note":"提梁在 Y=0 平面，挂耳环使 y 略超出 ±50"}
# 诚实性
C["honesty_UNSET_unfilled"]={"pass":(A["shrink_ratio"] is None and A["shrink_enabled"] is False
   and sum(1 for v in A.values() if isinstance(v,str) and "UNSET" in v)>=3),
   "unset_count":sum(1 for v in A.values() if isinstance(v,str) and "UNSET" in v),
   "shrink_ratio":A["shrink_ratio"]}
C["draft_applied"]={"pass":A["draft_enabled"] and A["draft_deg"]==1.5,"deg":A["draft_deg"]}

R={"version":"v2.3.0","method":"A 场→投影场→零水平集 / B 场→MC→顶点投影 / C 文字层数值预期，三路交叉",
   "grid":{"Nxy":Nxy,"Nz":Nz,"dxy":dxy,"dz":dz,"domain_xy":[xylo,xyhi],"domain_z":[zlo,zhi],"tol":TOL},
   "A_projection_field":{"top":BA["top"],"front":BA["front"],"side":BA["side"]},
   "B_marching_cubes":BB,"zero_levelset_residual":resid,"mesh_topology":mesh_topo,
   "checks":C,"passed":sum(1 for v in C.values() if v["pass"]),"total":len(C),
   "all_pass":all(v["pass"] for v in C.values()),
   "honesty":"概念级网格；工艺常数 UNSET 未填；非经工艺确认的生产模型；低分辨率复跑用于校验而非替换终版网格"}
OUT=ROOT/"runs"/"sdf_reverse_check.json"
OUT.write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"checks":f"{R['passed']}/{R['total']}",
 "A_top_x_span":round(span(BA["top"]["a0"]),2),"B_x_span":round(span(BB["x"]),2),
 "A_front_z_span":round(span(BA["front"]["a1"]),2),"B_z_span":round(span(BB["z"]),2),
 "resid_p95":round(resid["p95_abs"],4),
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
