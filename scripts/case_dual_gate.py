# -*- coding: utf-8 -*-
"""step-26 · 已知案例双分析门 14 项（可复跑）
复跑：python3 scripts/case_dual_gate.py
"""
import json, math, subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
C = {}
def add(k, p, **kw): C[k] = {"pass": bool(p), **kw}
def jl(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))

D = jl("runs/case_dual_analysis/experiments.json")
B = D["bodies_3d"]; T = D["triple_table"]; E = D["E5_cross_edges"]
TR = D["truth_2d"]; W6 = D["wire6"]
w, u = B["washer"], B["wuai_proxy"]
BOARD = ROOT / "design/09_已知案例雙分析_無礙壺與水洗.png"

add("C-1 证据/图证齐全", (ROOT / "runs/case_dual_analysis/experiments.json").exists()
    and BOARD.exists() and Image.open(BOARD).size == (1400, 1100)
    and (ROOT / "runs/two_body_experiments/experiments.json").exists()
    and (ROOT / "runs/washer_rotational/mesh.obj").exists(),
    evidence="design/09_已知案例雙分析_無礙壺與水洗.svg/.png")
add("C-2 8 条互证边全过", D["all_edges_pass"] and len(E) == 8
    and all(v["pass"] for v in E.values()), edges="8/8")
add("C-3 完整 360 视角 + 7 引擎",
    all(B[n]["E7_360"]["sphere_directions"] == 360
        and B[n]["E7_360"]["equatorial_azimuths"] == 360
        and len(B[n]["E2_2D"]["ring_width_series"]) == 360
        and len(B[n]["E3_3D"]["sphere360_area_series"]) == 360
        and B[n]["E7_360"]["engines_covered"] == [f"E{i}" for i in range(1, 8)] for n in B)
    and D["engine_count"] == 7, phases=360, engines=7)
add("C-4 Cauchy 真实案例各自自证",
    T["washer"]["cauchy_rel_error"] < 0.03 and T["wuai_proxy"]["cauchy_rel_error"] < 0.03,
    err=[round(T["washer"]["cauchy_rel_error"], 6), round(T["wuai_proxy"]["cauchy_rel_error"], 6)])
add("C-5 回转适用性闸门把两案例分开",
    w["rotational_applicability"]["applicable"] is True
    and u["rotational_applicability"]["applicable"] is False
    and w["E2_2D"]["ring_ripple"] < 0.02 and u["E2_2D"]["ring_ripple"] > 0.05,
    ripple=[round(w["E2_2D"]["ring_ripple"], 6), round(u["E2_2D"]["ring_ripple"], 6)],
    applicable=[True, False])
add("C-6 轴向回转性 ≠ 球面各向同性（本轮核心）",
    w["E2_2D"]["ring_ripple"] < 0.02 and T["washer"]["area_field_ratio"] > 1.20
    and T["washer"]["isoperimetric_quotient"] < 0.90
    and T["sphere"]["area_field_ratio"] < 1.01 and T["sphere"]["isoperimetric_quotient"] > 0.99,
    washer_axial_ripple=round(w["E2_2D"]["ring_ripple"], 6),
    washer_sphere_field=round(T["washer"]["area_field_ratio"], 4),
    sphere_sphere_field=round(T["sphere"]["area_field_ratio"], 4),
    note="球 ②≈0 且 ③≈1；水洗 ②≈0 但 ③=1.2797 —— 三元组两项不可互替")
add("C-7 2D 真源 front/side 不等宽且三栏等宽",
    TR["front_over_side_width"] > 1.10
    and max(TR["column_widths_px"]) - min(TR["column_widths_px"]) <= 6
    and all(v["ink_width_px"] > 300 for v in TR["views"].values()),
    ratio=round(TR["front_over_side_width"], 4), columns=TR["column_widths_px"])
add("C-8 2D 真源与 3D 代理口径分列",
    abs(T["wuai_proxy"]["front_over_side"] - 1.0) < 1e-6
    and "wuai_2d_truth" in T and "不同量纲口径" in T["wuai_2d_truth"]["note"]
    and "不是无碍壶 2D 真源的重建" in u["note"],
    truth2d=round(TR["front_over_side_width"], 4), proxy3d=round(T["wuai_proxy"]["front_over_side"], 4))
add("C-9 4D 尺度扰动形制零漂移 + S/V ∝ 1/λ",
    all(B[n]["E4_4D"]["form_vector_drift"] < 1e-9 for n in B)
    and all(abs(B[n]["E4_4D"]["points"][0]["S_over_V"] * 0.8
                - B[n]["E4_4D"]["points"][-1]["S_over_V"] * 1.2) < 1e-5 for n in B),
    lambdas=w["E4_4D"]["lambdas"])
add("C-10 真源同名异物登记", len(D["dimension_registry"]) >= 5
    and sum(1 for r in D["dimension_registry"] if r.get("collision")) >= 4
    and any(r["symbol"] == "A=120.0mm" for r in D["dimension_registry"])
    and any("宽 200 / 高 250" in r["symbol"] for r in D["dimension_registry"]))
add("C-11 wire6 六相同版式且内容矛盾如实登记",
    W6["same_layout"] and W6["count"] == 6 and W6["corr_min"] > 0.80
    and "不一致" in W6["content_note"] and "不改图不改名" in W6["content_note"],
    corr=[W6["corr_min"], W6["corr_max"]])
sk = (ROOT / "skills/projection-visibility/SKILL.md").read_text(encoding="utf-8")
add("C-12 技能再深化：轴向/球面分工",
    "轴向回转性" in sk and "球面各向同性" in sk and "step-26" in sk
    and "舍利子空相水洗" in sk and "代理网格" in sk,
    skill="skills/projection-visibility/SKILL.md")
tracked = set(subprocess.check_output(
    ["git", "-c", "safe.directory=*", "ls-tree", "-r", "--name-only", "HEAD", "skills/"], text=True).splitlines())
now = {p.relative_to(ROOT).as_posix() for p in (ROOT / "skills").glob("*/SKILL.md")}
eng = (ROOT / "agent/self-improvement/engine.md").read_text(encoding="utf-8")
add("C-13 引擎/技能/增长形态不膨胀",
    now == {p for p in tracked if p.endswith("SKILL.md")}
    and "## 4.0 增长形态总表" in eng and "| 16 |" not in eng
    and D["engine_count"] == 7, engines=7, skills=len(now), growth_forms=15)
gates = ["runs/reverse_check.json", "runs/sdf_reverse_check.json", "runs/fusion/fusion_matrix.json",
         "runs/fusion/cognitive_projection.json", "runs/step23_gate.json",
         "runs/rotational_rebuild_gate.json", "runs/two_body_gate.json", "runs/rigor_scan.json"]
add("C-14 既有门全绿且诚实边界完整",
    all(jl(p)["all_pass"] for p in gates[:7])
    and jl(gates[7])["passed"] == jl(gates[7])["total"]
    and "UNSET" in D["honesty"] and "只读分析" in D["honesty"]
    and len(D["findings"]) >= 7,
    note="含 step-24 12/12、step-25 14/14、反算门 26/26")

P = sum(1 for x in C.values() if x["pass"])
R = {"version": "step-26", "name": "已知案例双分析门（無礙壺 × 水洗）",
     "checks": C, "passed": P, "total": len(C), "all_pass": P == len(C),
     "key_numbers": {"washer": {"axial_ripple": round(w["E2_2D"]["ring_ripple"], 6),
                                "sphere_field_ratio": round(T["washer"]["area_field_ratio"], 4),
                                "iq": round(T["washer"]["isoperimetric_quotient"], 4),
                                "cauchy": round(T["washer"]["cauchy_rel_error"], 6)},
                     "wuai_proxy": {"axial_ripple": round(u["E2_2D"]["ring_ripple"], 6),
                                    "sphere_field_ratio": round(T["wuai_proxy"]["area_field_ratio"], 4),
                                    "iq": round(T["wuai_proxy"]["isoperimetric_quotient"], 4),
                                    "cauchy": round(T["wuai_proxy"]["cauchy_rel_error"], 6)},
                     "truth2d_front_over_side": round(TR["front_over_side_width"], 4),
                     "wire6_corr": [W6["corr_min"], W6["corr_max"]]},
     "honesty": "只读分析；2D 像素测量含噪声；无碍壶 3D 代理不是真源重建；"
                "wire6 内容与案例名矛盾只登记；Fibonacci 360 方向为采样；UNSET 未填；"
                "引擎 7、技能不增、增长形态 15"}
(ROOT / "runs/case_dual_gate.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"all_pass": R["all_pass"], "passed": f"{P}/{len(C)}",
                  "failed": [k for k, x in C.items() if not x["pass"]],
                  "key": R["key_numbers"]}, ensure_ascii=False, indent=1))
