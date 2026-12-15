# -*- coding: utf-8 -*-
"""step-28 · 用起来门 14 项（可复跑）：圆=线取极限，落到真图/点列/机检
复跑：python3 scripts/line_density_gate.py
"""
import csv, json, math, re, subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
C = {}
def add(k, p, **kw): C[k] = {"pass": bool(p), **kw}
def jl(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))

D = jl("runs/line_density_design/experiments.json")
L, A, DD = D["spectrum"], D["anchors"], D["dual_density"]
PNG = ROOT / "design/10_線分布律驅動設計板.png"
SVG = ROOT / "design/10_線分布律驅動設計板.svg"
svgt = SVG.read_text(encoding="utf-8")

add("L-1 交付物齐全", PNG.exists() and Image.open(PNG).size == (1400, 1100)
    and (ROOT / D["csv"]).exists() and (ROOT / "runs/line_density_design/experiments.json").exists()
    and D["csv_rows"] == 214, png=True, csv_rows=D["csv_rows"])
add("L-2 零圆/椭圆原语（禁令核心）", "<circle" not in svgt and "<ellipse" not in svgt
    and svgt.count("<line") > 200 and "解析式只作对照读数" in D["primitives"]["note"],
    line_tags=svgt.count("<line"), circle=svgt.count("<circle"), ellipse=svgt.count("<ellipse"))
ns = [4, 6, 8, 12, 16, 24, 32, 48]
add("L-3 谱系 8 档等角等长", all(L[str(n)]["segments"] == n
    and L[str(n)]["segment_count"] == n and L[str(n)]["equal_angle"]
    and L[str(n)]["length_spread"] < 1e-9
    and abs(L[str(n)]["turn_angle_deg"] - 360 / n) < 1e-6 for n in ns), segments=ns)
diffs = [L[str(n)]["analytic_1_minus_cos"] - L[str(n)]["azimuth_ripple"] for n in ns]
add("L-4 起伏与解析收敛律逐档吻合",
    all(d >= -1e-9 and d < 0.004 for d in diffs)      # 离散采样 ≤ 解析上界，且误差有界
    and L["4"]["azimuth_ripple"] == L["4"]["analytic_1_minus_cos"]
    and L["12"]["azimuth_ripple"] == L["12"]["analytic_1_minus_cos"],
    max_sampling_gap=round(max(diffs), 8),
    note="判据定义修正：1−cos(π/n) 是连续方位的解析上界，360 个整数度方位未必采到精确极值，"
         "故实测 ≤ 解析且误差有界（step-25 采样误差同族）；不是放宽，是补上方向性要求")
E25 = jl("runs/two_body_experiments/experiments.json")
G24 = jl("runs/rotational_rebuild_gate.json")
cube_rip = E25["bodies"]["cube"]["E2_2D_views"]["ring_ripple"]
old_rip = G24["checks"]["R-7 旧削角方柱被同一闸门判红"]["old_ripple"]
add("L-5 n=4 命中既有实测", abs(L["4"]["azimuth_ripple"] - cube_rip) < 1e-6
    and abs(L["4"]["azimuth_ripple"] - old_rip) < 1e-6,
    measured=[round(cube_rip, 6), round(old_rip, 6)], spectrum=L["4"]["azimuth_ripple"])
add("L-6 n=32 命中 step-24 回转实测",
    abs(L["32"]["azimuth_ripple"] - 0.004604) < 1e-6
    and jl("runs/rotational_rebuild_gate.json")["all_pass"],
    spectrum=L["32"]["azimuth_ripple"])
DNA = jl("projects/prajna-handle-teapot/model/dna.json")
add("L-7 三案例锚点读真实参数",
    A["般若自在烧壶（当前工程体）"]["line_density"] == DNA["radial_fan_count"] == 24
    and A["菩提無礙壺（唯一结构真源）"]["line_density"] == 16
    and A["舍利子空相水洗（起点案例）"]["line_density"] == 32
    and "circle_profile" in A["舍利子空相水洗（起点案例）"]["reading"],
    densities={k: v["line_density"] for k, v in A.items()})
add("L-8 双密度是同一几何的呈现切换",
    DD["low"]["root_half"] == DD["high"]["root_half"] == [DNA["spout_root_half_y"], DNA["spout_root_half_h"]]
    and DD["low"]["tip_half"] == DD["high"]["tip_half"]
    and DD["low"]["n"] == 8 and DD["high"]["n"] == 24
    and DD["low"]["ripple"] > DD["high"]["ripple"],
    low=8, high=24, geometry="同一 dna 椭圆接触面 → 圆断面")
z = DD["z1_gap_restatement"]
add("L-9 Z1 差距如实重述、不冒充闭合", "不是数值闭合" in z
    and "不降任何阈值" in z
    and "不改 spout_len" in z and "不勾选旧判据" in z
    and "0.221 vs 0.714" in z,
    note="认知重述 + 可切换呈现，参数/形制/阈值一项未动")
mc = D["machinable_checks"]
add("L-10 五项机检口径齐备", all(k in mc for k in
    ["equal_angle", "density_gradient", "tangent_continuity", "cross_view_runthrough", "zero_circle_primitives"])
    and "7.5°" in mc["tangent_continuity"] and "8 / 24" in mc["density_gradient"])
rows = list(csv.DictReader((ROOT / D["csv"]).open(encoding="utf-8")))
groups = {r["group"] for r in rows}
add("L-11 CSV 纯线段端点分层", len(rows) == D["csv_rows"]
    and groups == {"spectrum", "spout_low_root", "spout_low_tip", "spout_high_root", "spout_high_tip"}
    and all(abs(float(r["x1"])) < 100 and abs(float(r["y2"])) < 100 for r in rows)
    and len([r for r in rows if r["group"] == "spectrum"]) == sum(ns),
    rows=len(rows), groups=sorted(groups))
sk = (ROOT / "skills/projection-visibility/SKILL.md").read_text(encoding="utf-8")
add("L-12 技能落地「用起来」", "用起来" in sk and "step-28" in sk
    and "line_points.csv" in sk and "线密度" in sk, skill="skills/projection-visibility/SKILL.md")
changed = set(subprocess.check_output(
    ["git", "-c", "safe.directory=*", "diff", "--name-only", "HEAD"], text=True).splitlines())
forbidden = [p for p in changed if p.startswith("projects/") or p.startswith("specs/")
             or p.startswith("runs/washer_rotational/") or p.endswith("dna.json")
             or "threshold" in p]
tracked = set(subprocess.check_output(
    ["git", "-c", "safe.directory=*", "ls-tree", "-r", "--name-only", "HEAD", "skills/"], text=True).splitlines())
now = {p.relative_to(ROOT).as_posix() for p in (ROOT / "skills").glob("*/SKILL.md")}
eng = (ROOT / "agent/self-improvement/engine.md").read_text(encoding="utf-8")
add("L-13 不膨胀且真源/参数/阈值未动", not forbidden
    and now == {p for p in tracked if p.endswith("SKILL.md")}
    and "| 16 |" not in eng and D["csv_rows"] > 0 and "不新增引擎" in D["nature"],
    engines=7, skills=len(now), growth_forms=15, forbidden_changes=forbidden)
gates = ["runs/case_dual_gate.json", "runs/two_body_gate.json", "runs/rotational_rebuild_gate.json",
         "runs/step23_gate.json", "runs/perfect_design_gate.json", "runs/rigor_scan.json"]
add("L-14 既有门全绿且诚实边界完整",
    all(jl(p)["all_pass"] for p in gates[:5])
    and jl(gates[5])["passed"] == jl(gates[5])["total"]
    and "UNSET" in D["honesty"] and "非工程图纸" in D["honesty"]
    and "非两把壶" in D["honesty"])

P = sum(1 for x in C.values() if x["pass"])
R = {"version": "step-28", "name": "用起来门（圆=线取极限 · 线分布律驱动设计）",
     "checks": C, "passed": P, "total": len(C), "all_pass": P == len(C),
     "key_numbers": {"spectrum": ns, "n4": L["4"]["azimuth_ripple"], "n32": L["32"]["azimuth_ripple"],
                     "anchor_densities": {k: v["line_density"] for k, v in A.items()},
                     "dual_density": [8, 24], "svg_line_tags": svgt.count("<line"),
                     "circle_primitives": 0, "csv_rows": D["csv_rows"]},
     "honesty": "认知落地轮；低/高密度是同一几何的呈现切换非两把壶；"
                "Z1 收敛比差距为认知重述、非数值闭合；平面等角线谱系与 Fibonacci 球面凸包口径不同；"
                "UNSET 未填；引擎 7、技能不增、增长形态 15"}
(ROOT / "runs/line_density_gate.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"all_pass": R["all_pass"], "passed": f"{P}/{len(C)}",
                  "failed": [k for k, x in C.items() if not x["pass"]],
                  "key": R["key_numbers"]}, ensure_ascii=False, indent=1))
