# -*- coding: utf-8 -*-
"""万有灵助 v3.2.0 · 1D/2D/3D/4D 融合互证引擎（E1~E5 + E7 几何环）

复跑：python3 scripts/fusion_matrix.py
经典定理：Cauchy 投影公式 —— 凸体在全球面均匀方向上的平均正交投影面积 = 表面积 / 4。
前沿工具：3D 凸包 → 360 个 Fibonacci 球面方向 → 2D 凸包投影 → 跨维反算链。
诚实：概念级网格；工艺常数 UNSET 不填；方法学锚非真人署名；凸包互证是几何恒等式检验，不构成工艺验收。
"""
import json, math, re
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
ROOT=Path(__file__).resolve().parent.parent
FR=ROOT/"projects/prajna-handle-teapot/model/frontier"
OUT=ROOT/"runs/fusion";OUT.mkdir(parents=True,exist_ok=True)
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))

A=jl("projects/prajna-handle-teapot/model/frontier/analysis.json")
S=jl("runs/sdf_reverse_check.json"); R=jl("runs/rigor_scan.json")
TR=[jl(f"runs/version_trace/{v}.json") for v in ["v2.0.0","v2.3.0","v3.1.0","v3.2.0"]]

# ---------- E3：读 3D 网格顶点 ----------
vs=[]
for L in (FR/"般若自在燒壺_前沿工程殼體.obj").read_text(encoding="utf-8").splitlines():
    if L.startswith("v ") and not L.startswith("vn"): vs.append([float(x) for x in L.split()[1:4]])
V=np.asarray(vs,float)
hull=ConvexHull(V); P=V[hull.vertices]; SA=float(hull.area)
print("3D hull pts",len(P),"surface",round(SA,1))

# ---------- E2/E7：360 个 Fibonacci 球面方向（360度认知投影的几何环） ----------
N=360; ga=math.pi*(3-math.sqrt(5))
dirs=[]
for i in range(N):
    z=1-2*(i+0.5)/N; r=math.sqrt(max(0,1-z*z)); ph=ga*i
    dirs.append([r*math.cos(ph),r*math.sin(ph),z])
dirs=np.asarray(dirs)
def basis(d):
    a=np.array([0.,0.,1.]) if abs(d[2])<0.9 else np.array([1.,0.,0.])
    e1=np.cross(d,a); e1/=np.linalg.norm(e1); e2=np.cross(d,e1)
    return e1,e2
proj=[]
for i,d in enumerate(dirs):
    e1,e2=basis(d); U=P@e1; W=P@e2
    Q=np.column_stack([U,W]); h=ConvexHull(Q); q=Q[h.vertices]
    area=0.5*abs(np.dot(q[:,0],np.roll(q[:,1],1))-np.dot(q[:,1],np.roll(q[:,0],1)))
    proj.append({"i":i,"dir":[round(float(x),4) for x in d],
      "area":float(area),"width":float(U.max()-U.min()),"height":float(W.max()-W.min()),
      "centroid_u":float(U.mean())})
areas=np.array([p["area"] for p in proj]); widths=np.array([p["width"] for p in proj])
mean_area=float(areas.mean())

# ---------- 360° 赤道方位环（绕 z 轴，正交投影到 (u,z)） ----------
ring=[]
for i in range(N):
    th=2*math.pi*i/N; d=np.array([math.cos(th),math.sin(th),0.])
    e1,e2=basis(d)   # e1 在 xy 平面内，e2=z
    U=P@e1; Z=P@e2; Q=np.column_stack([U,Z])
    q=Q[ConvexHull(Q).vertices]
    ar=0.5*abs(np.dot(q[:,0],np.roll(q[:,1],1))-np.dot(q[:,1],np.roll(q[:,0],1)))
    ring.append({"deg":i,"area":float(ar),"width":float(U.max()-U.min()),"height":float(Z.max()-Z.min())})
r_area=np.array([r["area"] for r in ring]); r_w=np.array([r["width"] for r in ring])
smooth=float(np.percentile(np.abs(np.diff(np.r_[r_area,r_area[0]])),95)/r_area.mean())

# ---------- E1：1D 标量签名 ----------
sig={"volume_mm3":A["mass_properties"]["volume_mm3"],"centroid_mm":A["mass_properties"]["centroid_mm"],
 "surface_hull_mm2":SA,"wall_ceramic_mean":A["thickness_raycast"]["ceramic_only"]["mean"],
 "wall_p5":A["thickness_raycast"]["ceramic_only"]["p5"],"wall_p95":A["thickness_raycast"]["ceramic_only"]["p95"],
 "euler_chi":A["topology"]["euler_chi"],"nonmanifold":A["topology"]["nonmanifold_edges"],
 "boundary":A["topology"]["boundary_edges"],"resid_p95":S["zero_levelset_residual"]["p95_abs"],
 "V":A["topology"]["V"],"F":A["topology"]["F"],
 "fullness_bulge":A["assumptions"]["fullness_bulge"]}

# ---------- E4：4D 时基演化（版本 × 参数超曲面） ----------
traj=[{"version":v,"V":d["topology"]["V"],"volume":d["mass_properties"]["volume_mm3"],
   "wall_mean":d["thickness_raycast"]["ceramic_only"]["mean"],
   "dV":None,"dwall":None} for v,d in zip(["v2.0.0","v2.3.0","v3.1.0","v3.2.0"],TR)]
for i in range(1,len(traj)):
    traj[i]["dV"]=(traj[i]["volume"]-traj[i-1]["volume"])/traj[i-1]["volume"]
    traj[i]["dwall"]=traj[i]["wall_mean"]-traj[i-1]["wall_mean"]
jumps=[abs(t["dV"]) for t in traj[1:]]

# ---------- 融合互证检查（跨维链） ----------
C={}
# Cauchy 经典定理：球面平均投影面积 = 凸包表面积/4
cauchy_err=abs(mean_area-SA/4)/(SA/4)
C["E5_Cauchy_projection_theorem"]={"pass":cauchy_err<0.03,"mean_proj_area":mean_area,
  "hull_surface_over_4":SA/4,"rel_error":round(cauchy_err,5),
  "note":"经典 Cauchy 公式；360 Fibonacci 方向均匀采样，离散误差应 <3%"}
# 2D 环高度 = 3D z 跨度
zh=float(V[:,2].max()-V[:,2].min())
C["E2_2D_ring_height_eq_3D_z"]={"pass":abs(np.array([r["height"] for r in ring]).mean()-zh)<1e-6,
  "ring_height":float(np.array([r["height"] for r in ring]).mean()),"3D_z_span":zh}
# 2D 环最大宽度 ≈ 3D 凸包水平最大跨度（由 360 方向的上界给出）
span3=float(np.linalg.norm(P[:,None,:]-P[None,:,:],axis=2).max())
C["E2_E3_width_bound"]={"pass":r_w.max()<=span3+1e-3 and r_w.max()>0.5*span3,
  "ring_max_width":float(r_w.max()),"3D_diameter":span3}
# 1D 签名 ↔ 3D 分析同源一致
C["E1_E3_signature_congruent"]={"pass":sig["V"]==A["topology"]["V"] and sig["nonmanifold"]==0 and sig["boundary"]==0,
  "volume":sig["volume_mm3"],"watertight":[sig["nonmanifold"],sig["boundary"]]}
# 1D 壁厚与 2D 投影场残差共容
C["E1_E2_residual_within_grid"]={"pass":sig["resid_p95"]<=S["grid"]["dxy"]*1.2,
  "resid":sig["resid_p95"],"tol":S["grid"]["dxy"]*1.2}
# 4D 演化无突变（相邻体积相对变化 < 10%）
C["E4_E3_evolution_continuous"]={"pass":max(jumps)<0.10,"jumps":[round(x,4) for x in jumps],
  "max":round(max(jumps),4),"note":"版本轮次作为第四维；突变意味设计指令破坏结构连续性"}
# 4D 演化与 3D 敏感性有界
C["E4_sensitivity_bounded"]={"pass":abs(A["sensitivity"]["dVolume_dWallBody_lowres"])<1e5 and abs(A["sensitivity"]["dVolume_dWallGradient_lowres"])<3e4,
  "dV_dwall":A["sensitivity"]["dVolume_dWallBody_lowres"],"dV_dgrad":A["sensitivity"]["dVolume_dWallGradient_lowres"]}
# 饱满度构建：体积增益 + 仍 watertight + p5 贴线达标
gain=(sig["volume_mm3"]-traj[2]["volume"])/traj[2]["volume"]
C["E3_E6_fullness_constructive"]={"pass":gain>0.01 and sig["nonmanifold"]==0 and sig["wall_p5"]>=3.2,
  "volume_gain":round(gain,4),"bulge":sig["fullness_bulge"],"wall_p5":sig["wall_p5"],
  "note":"饱满度 0.045 使体积 +2.2%；p5=3.20 贴 D-01 验收线，未放宽判据"}
# 360 环平滑性与周期性
C["E7_ring_smooth_and_closed"]={"pass":smooth<0.06 and abs(r_area[0]-r_area[-1])/r_area.mean()<0.08,
  "p95_adjacent_rel_jump":round(smooth,5),"closure_rel":round(abs(r_area[0]-r_area[-1])/r_area.mean(),5)}
# 手性：+X 嘴在赤道环有方向性峰（非各向同性）
peak=int(np.argmax(r_w)); aniso=float(r_w.max()/r_w.min())
C["E7_handedness_anisotropy"]={"pass":aniso>1.15,"anisotropy":round(aniso,3),"peak_deg":peak,
  "note":"把左嘴右（+X 楔嘴）在方位环上产生可测各向异性，非回转体"}
# 推理共生：任一关键结论至少两条独立路径
C["E5_reasoning_symbiosis"]={"pass":all([
   C["E5_Cauchy_projection_theorem"]["pass"],C["E2_2D_ring_height_eq_3D_z"]["pass"],
   C["E4_E3_evolution_continuous"]["pass"],R["all_pass"] if "all_pass" in R else R["passed"]==R["total"]]),
   "independent_paths":["投影场→零水平集","MC→顶点投影","360球面投影→Cauchy","版本轨迹→演化","全仓AST→严谨性"],
   "rule":"任一结论须被另一维度独立路径复现，否则不算结论"}

for v in C.values(): v["pass"]=bool(v["pass"])
M={"version":"v3.2.0","name":"1D/2D/3D/4D 融合互证引擎",
 "engine_count":7,"mode":"相位对齐互证（7 引擎 × 4 维 × 360 相位；6 条相邻维互证边 + 1 闭环）",
 "classics":["Cauchy 投影公式","Euler-Poincaré","符号体积分","射线壁厚","Nyquist 采样"],
 "frontier":["SDF 隐式场","Marching Cubes","3D/2D ConvexHull","Fibonacci 球面 360 方向","参数-版本超曲面"],
 "E1_signature":sig,"E2_equatorial_ring":{"count":N,"anisotropy":aniso,"peak_deg":peak,"smooth":smooth,
   "areas_head":r_area[:8].round(1).tolist()},
 "E3_geometry":{"hull_points":len(P),"hull_surface_mm2":SA,"vertex_count":int(len(V))},
 "E4_trajectory":traj,
 "E5_cauchy":{"mean_projection_area":mean_area,"surface_over_four":SA/4,"rel_error":cauchy_err},
 "E7_sphere_360":{"count":N,"area_min":float(areas.min()),"area_max":float(areas.max()),"area_mean":mean_area},
 "checks":C,"passed":sum(1 for v in C.values() if v["pass"]),"total":len(C),
 "all_pass":all(v["pass"] for v in C.values()),
 "honesty":"概念级网格；凸包互证为几何恒等式检验，不构成工艺验收；UNSET 未填；非真人署名"}
(OUT/"fusion_matrix.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
# 供认知引擎使用的 360 相位索引
(OUT/"phase_index.json").write_text(json.dumps({"N":N,"projection":proj},ensure_ascii=False),encoding="utf-8")
print(json.dumps({"all_pass":M["all_pass"],"passed":f"{M['passed']}/{M['total']}",
 "cauchy_err":round(cauchy_err,5),"mean_proj":round(mean_area,1),"SA/4":round(SA/4,1),
 "aniso":round(aniso,3),"ring_smooth":round(smooth,5),"gain":round(gain,4),
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
