# -*- coding: utf-8 -*-
"""step-25 · 双实验门 14 项（可复跑）
球 × 正方体 · 完整 360 视角 + 1D/2D/3D/4D 映射关系；只深化既有技能，不新增引擎/技能。
复跑：python3 scripts/two_body_gate.py
"""
import json, math, subprocess, sys
from pathlib import Path
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/two_body_experiments"
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
E=jl("runs/two_body_experiments/experiments.json");B=E["bodies"];s,c=B["sphere"],B["cube"]
BOARD=ROOT/"design/08_雙實驗_球體與正方體.png"

def obj_verts(p):
    return [l for l in (OUT/p).read_text(encoding="utf-8").splitlines() if l.startswith("v ")]

add("T-1 两体网格与图证齐全",
    all((OUT/f"{n}.obj").exists() for n in B) and len(obj_verts("sphere.obj"))==1024
    and len(obj_verts("cube.obj"))==8 and BOARD.exists() and Image.open(BOARD).size==(1400,1100),
    sphere_verts=len(obj_verts("sphere.obj")),cube_verts=len(obj_verts("cube.obj")),
    evidence="design/08_雙實驗_球體與正方體.svg/.png（真出图）")
add("T-2 解析真值与网格实测是两条独立路径",
    all("discretization" in B[n] and "analytic" in B[n] for n in B)
    and all(B[n]["discretization"]["surface_rel_error"]<0.005 for n in B)
    and "不可用网格值冒充解析恒等式" in s["discretization"]["note"],
    sphere_surface_err=round(s["discretization"]["surface_rel_error"],6),
    cube_field_ratio_sampling_err=round(c["discretization"]["field_ratio_rel_error"],6),
    note="首版把解析同形与网格值混作同一测量对象，2 条边误判红 → 修判据定义，几何与阈值未动")
add("T-3 7 条互证边全过",E["all_edges_pass"] and len(E["E5_cross_edges"])==7
    and all(v["pass"] for v in E["E5_cross_edges"].values()),edges="7/7")
add("T-4 完整 360 视角",
    all(B[n]["E7_360_cognitive"]["sphere_directions"]==360
        and B[n]["E7_360_cognitive"]["equatorial_azimuths"]==360
        and B[n]["E7_360_cognitive"]["dim_phase_slots"]=={"1D":90,"2D":90,"3D":90,"4D":90}
        and B[n]["E7_360_cognitive"]["engines_covered"]==[f"E{i}" for i in range(1,8)] for n in B),
    sphere_dirs=360,azimuths=360,dim_phase_slots=360,engines=7)
# 1D
sv_s=s["analytic"]["S"]/s["analytic"]["V"];sv_c=c["analytic"]["S"]/c["analytic"]["V"]
add("T-5 1D：S/V 同名异物、等周商才判形制",
    abs(sv_s-sv_c)<1e-9 and abs(sv_s-0.05)<1e-9
    and abs(s["E1_1D_signature"]["isoperimetric_quotient"]-1)<0.005
    and abs(c["E1_1D_signature"]["isoperimetric_quotient"]-math.pi/6)<0.005,
    shared=sv_s,iq_sphere=round(s["E1_1D_signature"]["isoperimetric_quotient"],6),
    iq_cube=round(c["E1_1D_signature"]["isoperimetric_quotient"],6))
# 2D
bb_s=s["E2_2D_views"]["bbox"]["front"];bb_c=c["E2_2D_views"]["bbox"]["front"]
add("T-6 2D：三视包围盒同形但投影面积分开",
    abs(bb_s["width"]-bb_c["width"])/120<0.005
    and abs(bb_c["proj_area"]-14400)<1e-6
    and abs(bb_s["proj_area"]-math.pi*3600)/bb_s["proj_area"]<0.005,
    bbox_analytic=120.0,area_sphere=round(bb_s["proj_area"],2),area_cube=bb_c["proj_area"])
# 3D
cs=s["E3_3D_geometry"]["cauchy"];cc=c["E3_3D_geometry"]["cauchy"]
add("T-7 3D：Cauchy 各自自证 + 面积场极差",
    cs["rel_error"]<0.03 and cc["rel_error"]<0.03
    and cs["field_range_ratio"]<1.01 and cc["analytic_field_range_ratio"]>1.7
    and cc["field_range_ratio"]>1.6,
    cauchy_err=[round(cs["rel_error"],6),round(cc["rel_error"],6)],
    field_ratio_grid=[round(cs["field_range_ratio"],4),round(cc["field_range_ratio"],4)],
    analytic_field_ratio_cube=round(cc["analytic_field_range_ratio"],6),
    note="网格 1.6862 vs 解析 √3=1.732051：Fibonacci 360 方向未采到精确体对角，登记为采样误差")
# 4D
add("T-8 4D：尺度扰动形制零漂移 + S/V ∝ 1/λ",
    all(B[n]["E4_4D_trajectory"]["form_vector_drift"]<1e-9 for n in B)
    and len(s["E4_4D_trajectory"]["lambdas"])==5
    and abs(s["E4_4D_trajectory"]["points"][0]["S_over_V"]*0.8
            -s["E4_4D_trajectory"]["points"][-1]["S_over_V"]*1.2)<1e-6,
    drift=s["E4_4D_trajectory"]["form_vector_drift"],lambdas=s["E4_4D_trajectory"]["lambdas"])
# 360 环
rs=s["E2_2D_views"]["ring_ripple"];rc=c["E2_2D_views"]["ring_ripple"]
add("T-9 360 方位起伏分离极性",rs<0.02 and abs(rc-(1-1/math.sqrt(2)))<1e-5
    and c["E2_2D_views"]["ring_peak_deg"] in (45,135,225,315),
    sphere=round(rs,6),cube=round(rc,6),analytic_cube=round(1-1/math.sqrt(2),6),
    note="与 step-24 旧削角方柱 0.292893 同族（√2−1 谱系）")
reg=E["dimension_registry"]
add("T-10 量纲/语义登记含同名异物",len(reg)>=4
    and sum(1 for r in reg if r.get("collision"))==2
    and any(r["symbol"]=="0.05" and r["kind"].startswith("surface_over_volume") for r in reg)
    and any(r["symbol"].startswith("120×120×120") for r in reg),
    collisions=2,entries=len(reg))
sk=(ROOT/"skills/projection-visibility/SKILL.md").read_text(encoding="utf-8")
add("T-11 技能深化：投影不变量三元组落地",
    "投影不变量三元组" in sk and "三视包围盒" in sk and "Cauchy" in sk
    and "等周商" in sk and "投影面积场" in sk and "step-25" in sk,
    skill="skills/projection-visibility/SKILL.md",
    note="升级既有技能而非新建：禁令 + 三元组判据 + 双实验实证表")
tracked=set(subprocess.check_output(
    ["git","-c","safe.directory=*","ls-tree","-r","--name-only","HEAD","skills/"],text=True).splitlines())
now={p.relative_to(ROOT).as_posix() for p in (ROOT/"skills").glob("*/SKILL.md")}
eng=(ROOT/"agent/self-improvement/engine.md").read_text(encoding="utf-8")
add("T-12 引擎/技能/增长形态不膨胀",now=={p for p in tracked if p.endswith("SKILL.md")}
    and "## 4.0 增长形态总表" in eng and "| 16 |" not in eng
    and E["engine_count"]==7,engines=7,skills=len(now),growth_forms=15)
gates=["runs/reverse_check.json","runs/sdf_reverse_check.json","runs/fusion/fusion_matrix.json",
 "runs/fusion/cognitive_projection.json","runs/step23_gate.json","runs/rotational_rebuild_gate.json",
 "runs/rigor_scan.json"]
add("T-13 既有门全绿",all(jl(p)["all_pass"] for p in gates[:6])
    and jl(gates[6])["passed"]==jl(gates[6])["total"],
    note="含 step-24 反算门 26/26、回转体重建门 12/12")
add("T-14 诚实边界","UNSET" in E["honesty"] and "非解析曲面" in E["honesty"]
    and "采样" in E["honesty"] and "经典群论" in E["honesty"]
    and len(E["findings"])>=6,
    note="球为 1024 点离散凸包；对称群阶为群论结论非网格实算；UNSET 未填")
P=sum(1 for x in C.values() if x["pass"])
R={"version":"step-25","name":"双实验门（球 × 正方体 · 360 视角 · 1D2D3D4D）",
 "checks":C,"passed":P,"total":len(C),"all_pass":P==len(C),
 "key_numbers":{"azimuth_ripple":[round(rs,6),round(rc,6)],
   "isoperimetric_quotient":[round(s["E1_1D_signature"]["isoperimetric_quotient"],6),
     round(c["E1_1D_signature"]["isoperimetric_quotient"],6)],
   "cauchy_rel_error":[round(cs["rel_error"],6),round(cc["rel_error"],6)],
   "area_field_ratio_grid":[round(cs["field_range_ratio"],4),round(cc["field_range_ratio"],4)]},
 "honesty":"概念级凸包网格；球为 1024 点离散近似；Fibonacci 360 方向为采样非严格积分；"
   "解析真值与网格实测分别判定；对称群阶为经典群论结论；UNSET 未填；"
   "只深化既有 projection-visibility 技能，引擎仍 7、技能不增、增长形态仍 15"}
(ROOT/"runs/two_body_gate.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]],"key":R["key_numbers"]},ensure_ascii=False,indent=1))
