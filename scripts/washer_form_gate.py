# -*- coding: utf-8 -*-
"""step-31 · 水洗形制真源仲裁与重建门 16 项（可复跑）
复跑：python3 scripts/washer_form_gate.py
"""
import json, math, re, subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
C = {}
def add(k, p, **kw): C[k] = {"pass": bool(p), **kw}
def jl(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def git(*a): return subprocess.check_output(["git", "-c", "safe.directory=*", *a], text=True)

M = jl("runs/washer_form_truth/measurements.json")
RB = jl("runs/washer_form_truth/rebuild.json")
NEW = jl("specs/washer_biconical_truth.json")
OLD = jl("specs/washer_rotational.json")
FORM = jl("projects/bodhi-water-washer/form_truth/form_truth.json")
LD = jl("runs/line_density_design/experiments.json")["spectrum"]
D3 = jl("runs/washer_3d_data.json")
RT = jl("runs/washer_3d_runtime.json")
H3 = (ROOT / "washer_3d.html").read_text(encoding="utf-8")
BOARD = ROOT / "design/13_水写真源形制_對照板.svg"
BS = BOARD.read_text(encoding="utf-8")
F, T = M["front_view"], M["top_view"]

add("F-1 交付物齐全",
    all((ROOT / p).exists() for p in ["runs/washer_form_truth/measurements.json",
        "runs/washer_form_truth/rebuild.json", "specs/washer_biconical_truth.json",
        "runs/washer_biconical/mesh.obj", "runs/washer_biconical/manifest.json",
        "projects/bodhi-water-washer/form_truth/form_truth.json",
        "design/13_水写真源形制_對照板.svg", "design/13_水写真源形制_對照板.png"])
    and Image.open(ROOT / "design/13_水写真源形制_對照板.png").size == (1400, 1100),
    board_lines=BS.count("<line"))
arb = M["arbitration"]
add("F-2 R49 真源仲裁成立", "R49" in arb["rule"] and len(arb["effective_truth"]) == 4
    and len(arb["demoted"]) == 2 and "不删不改名" in arb["demoted"][0]
    and "不取平均" in arb["rule"] and "点名形制" in arb["user_intent"],
    truth_count=4, demoted=2)
BASE = "8c0265c"   # step-30 最终提交（固定基准，与提交状态无关）
status = {l[3:].strip().strip('"') for l in git("status", "--porcelain").splitlines() if l.strip()}
changed = set(git("diff", "--name-only", BASE).splitlines()) | status
forbidden = [p for p in changed if p in ("specs/washer_rotational.json", "projects/prajna-handle-teapot/model/dna.json")
             or p.startswith("projects/bodhi-water-washer/wire6/")
             or p.startswith("runs/washer_rotational/")]
add("F-3 旧档一字未改（固定基准 diff + 工作区状态）", not forbidden
    and (ROOT / "specs/washer_biconical_truth.json").exists()
    and (ROOT / "projects/bodhi-water-washer/form_truth/form_truth.json").exists()
    and "scripts/washer_form_truth.py" in changed,
    base=BASE, forbidden=forbidden,
    note="判据定义修正：原查 HEAD 文件树，未提交的新资产不在树内必然失败；"
         "改为固定基准 diff + 工作区状态并集，同时仍禁止旧档路径出现在变更集")
add("F-4 偏差清单每条带 measure", len(M["deviations_from_old_spec"]) == 6
    and all("measure" in d and d["measure"] for d in M["deviations_from_old_spec"])
    and all("aspect" in d and "old" in d for d in M["deviations_from_old_spec"]))
add("F-5 真源测量键值自洽（可复跑）",
    abs(F["mouth_over_equator"] - F["mouth_width_px"]/F["equator_width_px"]) < 5e-4
    and abs(F["foot_over_equator"] - F["foot_width_px"]/F["equator_width_px"]) < 5e-4
    and abs(F["equator_frac_from_bottom"] - (1-F["equator_frac_from_top"])) < 5e-4
    and len(T["ring_radii_px"]) == 4 and T["center_dashes"]
    and T["radial_line_peaks"] >= 24,
    mouth=F["mouth_width_px"], equator=F["equator_width_px"], foot=F["foot_width_px"],
    rings=T["ring_radii_px"], radial_gap=T["radial_mean_gap_deg"])
S = NEW["sections"]
add("F-6 新 spec 结构/继承口径", len(S) == 8 and NEW["symmetry"] == "rotational"
    and NEW["rotational_segments"] == 32 and NEW["wall"] == OLD["wall"] == 4.0
    and NEW["wall_bottom"] == OLD["wall_bottom"] == 5.0
    and NEW["chamfer"] == OLD["chamfer"] == 0.0
    and all(a == b for _, a, b in S), sections=8, segments=32)
rr = [q[1] for q in S]; zz = [q[0] for q in S]
peak = rr.index(max(rr))
add("F-7 母线单峰双锥（旧 spec 为平台）",
    all(rr[i] <= rr[i+1] for i in range(peak)) and all(rr[i] >= rr[i+1] for i in range(peak, 7))
    and rr[0] == rr[1]                       # 矮圈足短圆柱
    and max(rr) / min(rr) > 1.6
    and (lambda o: o[2] == o[3] == max(o))([q[1] for q in OLD["sections"]]),
    peak_index=peak, radii=[round(x, 3) for x in rr],
    note="旧 spec 最大半径在 z=10..70 形成 60mm 平台；新 spec 为单峰腰线")
RE = rr[peak]; RMg, RFg = rr[-1], rr[0]; ZEQ = zz[peak]; Ht = zz[-1]
add("F-8 三项形制比例命中真源实测",
    abs(RMg/RE - F["mouth_over_equator"]) < 0.002
    and abs(RFg/RE - F["foot_over_equator"]) < 0.002
    and abs(ZEQ/Ht - F["equator_frac_from_bottom"]) < 0.002,
    mouth_over_eq=round(RMg/RE, 4), foot_over_eq=round(RFg/RE, 4),
    equator_frac=round(ZEQ/Ht, 4),
    truth=[F["mouth_over_equator"], F["foot_over_equator"], F["equator_frac_from_bottom"]])
def collinear(i0, i1):
    z0, r0 = zz[i0], rr[i0]; z1, r1 = zz[i1], rr[i1]
    return all(abs(rr[i] - (r0 + (r1-r0)*(zz[i]-z0)/(z1-z0))) < 1e-3 for i in range(i0, i1+1))
add("F-9 上下锥线性（无折鼓/无平台）", collinear(1, peak) and collinear(peak, 7)
    and (rr[peak]-rr[1])/(zz[peak]-zz[1]) > 0.6
    and (rr[peak]-rr[7])/(zz[7]-zz[peak]) > 0.5)
man = RB["manifest"]
add("F-10 新网格同源且旋转不变",
    man["triangles"] == 1024 and man["parts"] == 4
    and man["rotational_invariance"]["applicable"]
    and man["rotational_invariance"]["azimuth_ripple"] < 0.05
    and man["profile_type"].startswith("circle_profile"),
    triangles=man["triangles"], ripple=man["rotational_invariance"]["azimuth_ripple"])
add("F-11 可旋转 HTML 已切换真源形制",
    D3["source"].startswith("runs/washer_biconical/mesh.obj")
    and "step-31" in D3["step"] and "biconical" in D3["form_truth"]["type"]
    and D3["mesh"]["form"] == "biconical_rotational"
    and abs(D3["mesh"]["max_radius"] - RE) < 1e-6
    and D3["vertices"].__len__() == 512 and len(D3["faces"]) == 1024
    and "真源雙錐菱形形制" in H3 and "STEP 31" in H3
    and "0.6279" in H3 and "0.5393" in H3 and "11.04" in H3,
    source=D3["source"], vertices=512, faces=1024)
add("F-12 交互产物仍真跑通过", RT["all_pass"] and RT["drag_changed_yaw"]
    and RT["canvas_drawn"] and RT["segments_monotonic"]
    and RT["rot_orthonormal"] and RT["z_is_vertical"]
    and RT["nval_after_slider"].startswith("n=6"),
    yaw=RT["yaw_readout"], segments_n32=RT["segments_n32"])
add("F-13 零圆/椭圆原语（对照板 + 3D 页）",
    "<circle" not in BS and "<ellipse" not in BS and BS.count("<line") > 150
    and "<circle" not in H3 and "<ellipse" not in H3 and "ctx.arc(" not in H3,
    board_lines=BS.count("<line"))
skills = set(git("ls-tree", "-r", "--name-only", "HEAD", "skills/").splitlines())
now = {p.relative_to(ROOT).as_posix() for p in (ROOT / "skills").glob("*/SKILL.md")}
eng = (ROOT / "agent/self-improvement/engine.md").read_text(encoding="utf-8")
add("F-14 谱系坐标与体系不膨胀",
    LD["32"]["azimuth_ripple"] == 0.004604 and LD["32"]["turn_angle_deg"] == 11.25
    and abs(T["radial_mean_gap_deg"] - LD["32"]["turn_angle_deg"]) < 1.0
    and now == {p for p in skills if p.endswith("SKILL.md")}
    and "| 16 |" not in eng and FORM["line_density_unchanged"]["n"] == 32,
    n=32, truth_radial_gap=T["radial_mean_gap_deg"], engines=7, skills=len(now), growth_forms=15)
nd = M["nominal_dimensions"]["declared"]
add("F-15 名義口径冲突只登记 / UNSET 未填",
    len(M["label_vs_pixel_conflicts"]) == 3
    and nd == {"max_outer_diameter": 350, "height": 250, "inner_or_base_width": 200}
    and all("只登记" in c["note"] or "不自洽" in c["note"] or "不取平均" in c["note"]
            for c in M["label_vs_pixel_conflicts"])
    and "UNSET 未填" in FORM["policy"] and "不构成工程尺寸" in FORM["policy"]
    and NEW["nominal_scale"]["label_foot_diameter"] == 200
    and abs(NEW["nominal_scale"]["foot_diameter"] - 200) > 5,
    note="足径按实测 0.5393 导出为 188.756，不迁就标注 200")
gates = ["runs/washer_3d_gate.json", "runs/project_upgrade_gate.json",
         "runs/line_density_gate.json", "runs/rotational_rebuild_gate.json",
         "runs/case_dual_gate.json", "runs/rigor_scan.json"]
add("F-16 既有门全绿且诚实边界完整",
    all(jl(g)["all_pass"] for g in gates[:5])
    and jl(gates[5])["passed"] == jl(gates[5])["total"]
    and "非 NURBS" in FORM["honesty"] and "AI 真源图" in FORM["honesty"])

P = sum(1 for x in C.values() if x["pass"])
R = {"version": "step-31", "name": "水洗形制真源仲裁与重建门",
     "checks": C, "passed": P, "total": len(C), "all_pass": P == len(C),
     "key_numbers": {"truth_images": 4, "form": "biconical_rotational",
                     "mouth_over_equator": F["mouth_over_equator"],
                     "foot_over_equator": F["foot_over_equator"],
                     "equator_frac_from_bottom": F["equator_frac_from_bottom"],
                     "top_rings_px": T["ring_radii_px"], "radial_gap_deg": T["radial_mean_gap_deg"],
                     "sections": 8, "triangles": 1024, "n": 32,
                     "nominal": nd, "fit_foot_diameter": round(2*RFg, 3)},
     "honesty": "AI 真源为微椭圆、环半径方向起伏 ~7%，标注与像素不自洽已逐条登记；"
                "形制按像素实测比例建模、不取标注平均；新网格为概念级回转网格非 NURBS；"
                "旧 spec 降历史旁证不删不改名；wire6 等既有矛盾只登记；UNSET 未填；"
                "引擎 7、技能不增、增长形态 15"}
(ROOT / "runs/washer_form_gate.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"all_pass": R["all_pass"], "passed": f"{P}/{len(C)}",
                  "failed": [k for k, x in C.items() if not x["pass"]],
                  "key": R["key_numbers"]}, ensure_ascii=False, indent=1))
