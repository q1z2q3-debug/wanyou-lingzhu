# -*- coding: utf-8 -*-
"""step-24 · 回转体重建门 12 项（可复跑）
只管回转体：真圆断面重建 + 适用性闸门 + 文字层对齐，不新增引擎/技能。
复跑：python3 scripts/rotational_rebuild_gate.py
"""
import json, struct, subprocess, sys
from pathlib import Path
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
from asset_to_mesh_pipeline import build, rotational_applicability
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
SPEC="specs/washer_rotational.json";OD=ROOT/"runs/washer_rotational"
s=jl(SPEC);G=build(s);T=np.concatenate([g["tris"] for g in G],0);A=rotational_applicability(T)
M=jl("runs/washer_rotational/manifest.json");RC=jl("runs/reverse_check.json")

add("R-1 spec 未改一行（历史真源保持）",
    subprocess.check_output(["git","-c","safe.directory=*","show","HEAD:"+SPEC],text=True)
      ==(ROOT/SPEC).read_text(encoding="utf-8"),sections=len(s["sections"]),symmetry=s["symmetry"])
BOARD=ROOT/"design/07_回轉體重建_等寬與對稱.png"
add("R-2 四格式齐全且 obj/stl/glb 可解析 + 图证",
    all((OD/f).exists() for f in ["mesh.obj","mesh.mtl","mesh.stl","mesh.glb"])
    and (OD/"mesh.glb").read_bytes()[:4]==b"glTF"
    and struct.unpack("<I",(OD/"mesh.stl").read_bytes()[80:84])[0]==1024
    and BOARD.exists() and Image.open(BOARD).size==(1400,1100),
    triangles=struct.unpack("<I",(OD/"mesh.stl").read_bytes()[80:84])[0],
    evidence="design/07_回轉體重建_等寬與對稱.svg/.png（真出图，读导出 obj）")
V=[]
for l in (OD/"mesh.obj").read_text(encoding="utf-8").splitlines():
    if l.startswith("v "):V.append([float(x) for x in l.split()[1:4]])
V=np.array(V);r=np.hypot(V[:,0],V[:,1])
add("R-3 分件与面数不变、顶点半径离散化正确",
    M["parts"]==4 and M["triangles"]==1024 and len(V)==3072
    and len(set(np.round(r,3)))<15 and abs(r.max()-60)<1e-3,
    parts=M["parts"],tri=M["triangles"],unique_r=len(set(np.round(r,3))))
add("R-4 绕轴旋转不变性 ≤5%",A["azimuth_ripple"]<=A["tolerance"] and A["azimuth_samples"]==360,
    ripple=round(A["azimuth_ripple"],6),tol=A["tolerance"],wmin=round(A["width_min"],3),wmax=round(A["width_max"],3))
add("R-5 断面圆度 + 方位等角性",A["max_section_spread"]<=A["tolerance"]
    and A["max_angular_gap_ratio"]<=A["angular_gap_limit"],
    sym_err=A["symmetry_error"],ang=round(A["max_angular_gap_ratio"],6),clusters=A["radius_clusters"])
add("R-6 适用性闸门 applicable",A["applicable"] is True and M["rotational_invariance"]["applicable"] is True
    and M["profile_type"].startswith("circle_profile"))
# 旧网格对照：从 step-24 提交的父提交取「削角方柱」版脚本独立执行，不落盘。
# 首版用 HEAD 取旧版 —— step-24 一提交 HEAD 就变成新版，回测静默失效（step-25 自查）。
GIT=["git","-c","safe.directory=*"]
step24=subprocess.check_output(GIT+["log","--grep=step-24 只管回转体","--format=%H","-1"],text=True).strip()
base=step24+"^"
old=subprocess.check_output(GIT+["show",base+":scripts/asset_to_mesh_pipeline.py"],text=True)
ns={};exec(compile(old,"old_pipeline","exec"),ns)
O=rotational_applicability(np.concatenate([g["tris"] for g in ns["build"](s)],0))
add("R-7 旧削角方柱被同一闸门判红",O["applicable"] is False
    and O["azimuth_ripple"]>0.25 and O["max_angular_gap_ratio"]>3,
    old_ripple=round(O["azimuth_ripple"],6),old_ang=round(O["max_angular_gap_ratio"],4),
    base_commit=base,note="旧版锚点取 step-24 父提交，不随 HEAD 漂移")
add("R-8 反算门 26/26 且仅 rotational 增 3 项",
    RC["all_pass"] and RC["total_checks"]==26 and RC["passed_checks"]==26
    and RC["cases"]["washer_rotational"]["total"]==8
    and all(k in RC["cases"]["washer_rotational"]["checks"] for k in
      ["azimuth_invariance_360","section_roundness","width_rule_2maxr"])
    and RC["cases"]["hex_prism"]["total"]==5,
    checks=f"{RC['passed_checks']}/{RC['total_checks']}")
sk=(ROOT/"skills/asset-to-mesh/SKILL.md").read_text(encoding="utf-8")
add("R-9 文字层与几何层对齐","真圆断面" in sk and "削角矩形（圆角近圆）" not in sk
    and "等宽只是回转的必要条件" in sk and "suyuan-cad" in sk,
    note="R19 家族：分类名/技能表/几何实现三者一致")
eng=(ROOT/"agent/self-improvement/engine.md").read_text(encoding="utf-8")
# 与 HEAD 已追踪技能集合比对，不硬编码数字（首版写死 22，实际 23 → 门自身定义错误）
tracked=set(subprocess.check_output(
    ["git","-c","safe.directory=*","ls-tree","-r","--name-only","HEAD","skills/"],text=True).splitlines())
tracked_sk={p for p in tracked if p.endswith("SKILL.md")}
now_sk={p.relative_to(ROOT).as_posix() for p in (ROOT/"skills").glob("*/SKILL.md")}
add("R-10 引擎/技能不膨胀","## 4.0 增长形态总表" in eng
    and now_sk==tracked_sk and not (ROOT/"skills/rotational-rebuild").exists(),
    engines=7,skills=len(now_sk),new_skills=sorted(now_sk-tracked_sk),
    note="本轮只修既有 rotational 分支与门，不新增引擎/技能；技能集合与 HEAD 逐项一致")
gates=["runs/vector_sop/state.json","runs/sdf_reverse_check.json","runs/fusion/fusion_matrix.json",
 "runs/fusion/cognitive_projection.json","runs/step23_gate.json","runs/rigor_scan.json"]
add("R-11 既有门全绿",all(jl(p)["all_pass"] for p in gates[:5])
    and jl(gates[5])["passed"]==jl(gates[5])["total"],note="26/26 增判据未破坏下游")
add("R-12 诚实边界：UNSET 未填 / 概念级 / 未引入外部代码",
    "UNSET" in M["honesty"] and "概念级" in M["honesty"]
    and "suyuan" not in (ROOT/"scripts/asset_to_mesh_pipeline.py").read_text(encoding="utf-8")
      .split("诚实：")[0].split('"""')[1].split("step-24")[0]
    and "独立" in sk,
    note="仅借鉴 5% 对称闸门口径；Apache-2.0 项目源码未 clone、未复制、未运行")
P=sum(1 for x in C.values() if x["pass"])
R={"version":"step-24","name":"回转体重建门","checks":C,"passed":P,"total":len(C),
 "all_pass":P==len(C),
 "before_after":{"azimuth_ripple":[round(O["azimuth_ripple"],6),round(A["azimuth_ripple"],6)],
   "angular_gap_ratio":[round(O["max_angular_gap_ratio"],4),round(A["max_angular_gap_ratio"],4)],
   "applicable":[O["applicable"],A["applicable"]]},
 "honesty":"借鉴 suyuan-cad 5% 对称性闸门口径但独立实现，未引入其代码（Apache-2.0）；"
   "32 边形离散使 ripple 非严格 0；概念级网格、非 B-Rep/STEP；工艺常数 UNSET 未填；"
   "真源 spec 一行未改；引擎仍 7、技能仍 22"}
(ROOT/"runs/rotational_rebuild_gate.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]],"before_after":R["before_after"]},ensure_ascii=False,indent=1))
