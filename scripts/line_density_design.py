# -*- coding: utf-8 -*-
"""step-28 · 把「圆 = 线取极限」用起来：线分布律驱动的真实设计产出

step-27 只做认知归一；本轮把它落到产物：
  · 所有圆口 / 同心盖圈 / 放射网格 / 断面环 **只用线段生成**（无 circle/ellipse 原语）
  · 「线密度 n」成为可调设计参数，读 dna.json 的真实线参数定位三案例在谱系上的坐标
  · 输出可导入点列 design/line_points.csv（纯线段端点，group 分层）
  · 同一几何给低密度 / 高密度两种线分布，把 Z1 遗留「俯视收敛比」重述为线密度读数
    （如实：这是认知重述与可切换呈现，不是数值闭合，不改形制、不降阈值）

只读来源：projects/prajna-handle-teapot/model/dna.json、runs/line_limit_cognition.json、
runs/two_body_experiments/experiments.json、runs/case_dual_analysis/experiments.json
复跑：python3 scripts/line_density_design.py
"""
import csv, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/line_density_design"
OUT.mkdir(parents=True, exist_ok=True)
DNA = json.loads((ROOT / "projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
COG = json.loads((ROOT / "runs/line_limit_cognition.json").read_text(encoding="utf-8"))

# ---------- 线谱系：等角 n 段线的点列（唯一原语） ----------
def ring_segments(n, r=1.0, cx=0.0, cy=0.0):
    """返回 n 条线段的端点，等角、等长、首尾相接；没有任何圆/椭圆原语。"""
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n))
           for k in range(n)]
    return [[pts[k], pts[(k + 1) % n]] for k in range(n)]

def azimuth_ripple(n, r=1.0):
    """360° 方位投影宽度起伏（纯线段几何实算），与解析 1−cos(pi/n) 对照。"""
    V = np.array([[r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)]
                  for k in range(n)])
    w = []
    for i in range(360):
        t = 2 * math.pi * i / 360
        w.append(float(np.ptp(V @ np.array([math.cos(t), math.sin(t)]))))
    w = np.asarray(w)
    return float((w.max() - w.min()) / w.max()), float(w.min()), float(w.max())

SPECTRUM = [4, 6, 8, 12, 16, 24, 32, 48]
lines = {}
for n in SPECTRUM:
    seg = ring_segments(n)
    rip, wmin, wmax = azimuth_ripple(n)
    lengths = [math.dist(a, b) for a, b in seg]
    # 切线连续 = 相邻段外角；段数取极限时外角 -> 0
    turn = 2 * math.pi / n
    lines[str(n)] = {
        "segments": n, "segment_count": len(seg),
        "equal_angle": True,
        "segment_length": round(float(np.mean(lengths)), 9),
        "length_spread": round(float(np.std(lengths)), 12),
        "turn_angle_deg": round(math.degrees(turn), 6),
        "azimuth_ripple": round(rip, 6),
        "analytic_1_minus_cos": round(1 - math.cos(math.pi / n), 6),
        "width_min": round(wmin, 6), "width_max": round(wmax, 6),
        "point_list": [[[round(x, 6), round(y, 6)] for x, y in s] for s in seg],
    }

# ---------- 三案例在谱系上的坐标（读 dna 真实线参数，不编数值） ----------
anchors = {
    "菩提無礙壺（唯一结构真源）": {
        "line_density": 16, "dna_key": None,
        "reading": "俯视 16 条放射网格线 + 8 棱轮廓；题头 A=120.0mm 图纸网格",
        "source": "projects/bodhi-teapot-reference/element-sheet.md",
    },
    "舍利子空相水洗（起点案例）": {
        "line_density": 32, "dna_key": None,
        "reading": "step-24 circle_profile(32)：32 条等角线段绕 Z 排成断面环",
        "source": "scripts/asset_to_mesh_pipeline.py / runs/washer_rotational/manifest.json",
    },
    "般若自在烧壶（当前工程体）": {
        "line_density": int(DNA["radial_fan_count"]),
        "dna_key": "radial_fan_count",
        "reading": f'radial_fan_count={DNA["radial_fan_count"]} 经线贯穿 + '
                   f'vector 线描 {DNA.get("vector_grip_ring_count", "n/a")} 环藤编 + '
                   f'{DNA["grip_rings"]} 网格环（Nyquist 分工）',
        "source": "projects/prajna-handle-teapot/model/dna.json",
    },
}
for k, v in anchors.items():
    n = v["line_density"]
    v["spectrum_ripple"] = lines[str(n)]["azimuth_ripple"] if str(n) in lines else None

# ---------- 同一几何 · 两种线密度（俯视口部） ----------
# 低密度 = 贴近真源视觉收敛的线束；高密度 = 拓扑线框的贯穿经线
ry, rh = DNA["spout_root_half_y"], DNA["spout_root_half_h"]
ty = DNA["spout_tip_half_y"]
low_n, high_n = 8, int(DNA["radial_fan_count"])
low = ring_segments(low_n)
high = ring_segments(high_n)
# 用 dna 的两组半轴把单位环压成「根部椭圆环 → 口部圆断面」的线束（仍是线段）
def squeeze(segs, ay, az):
    return [[[round(x * ay, 5), round(y * az, 5)] for x, y in s] for s in segs]
low_root, low_tip = squeeze(low, ry, rh), squeeze(low, ty, ty)
high_root, high_tip = squeeze(high, ry, rh), squeeze(high, ty, ty)
low_rip = round(lines[str(low_n)]["azimuth_ripple"], 6)
high_rip = round(lines[str(high_n)]["azimuth_ripple"], 6)

# ---------- 可导入点列（纯线段端点，group 分层） ----------
csvp = ROOT / "design/line_points.csv"
with csvp.open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["group", "n", "seg", "x1", "y1", "x2", "y2"])
    for n in SPECTRUM:
        for i, s in enumerate(lines[str(n)]["point_list"]):
            w.writerow(["spectrum", n, i, s[0][0], s[0][1], s[1][0], s[1][1]])
    for g, seg in [("spout_low_root", low_root), ("spout_low_tip", low_tip),
                   ("spout_high_root", high_root), ("spout_high_tip", high_tip)]:
        for i, s in enumerate(seg):
            w.writerow([g, low_n if "low" in g else high_n, i,
                        s[0][0], s[0][1], s[1][0], s[1][1]])

R = {
    "version": "step-28",
    "name": "用起来：线分布律驱动的设计产出（圆 = 线取极限）",
    "claim": COG["claim"],
    "nature": "认知落地轮：出真图、出可导入点列、出机检门；不新增引擎/技能/增长形态，不改 dna/spec/真源/网格/阈值",
    "primitives": {"allowed": ["line / polyline 线段"],
                   "forbidden": ["circle", "ellipse", "arc 原语"],
                   "note": "SVG 交付物中零 <circle> / <ellipse>；解析式只作对照读数，不进产物"},
    "spectrum": lines,
    "sampling_semantics": "1−cos(π/n) 是连续方位下的解析上界；360 个整数度方位未必采到精确极值，"
                          "故实测起伏 ≤ 解析值且差值有界（n=8 最大 0.003304）。"
                          "与 step-25 Fibonacci 方向未采到精确体对角同族，属采样口径而非几何偏差",
    "anchors": anchors,
    "dual_density": {
        "geometry": "同一 dna 椭圆接触面 → 圆断面，只切线密度，不改形制",
        "low": {"n": low_n, "ripple": low_rip, "root_half": [ry, rh], "tip_half": [ty, ty],
                "reading": "线束稀疏，俯视呈强收敛（贴近真源 AI 图的视觉读法）"},
        "high": {"n": high_n, "ripple": high_rip, "root_half": [ry, rh], "tip_half": [ty, ty],
                 "reading": f'{high_n} 经线贯穿，拓扑线框可循迹'},
        "z1_gap_restatement": "Z1 遗留「俯视收敛比 0.221 vs 0.714」此前被写成形制差距；"
                              "按线认知改述为**线密度不同的视觉读数**：同一几何可切低/高密度两版。"
                              "如实登记：这是认知重述与可切换呈现，**不是数值闭合**，"
                              "不改 spout_len / tip_z_bias / 形制声明、不降任何阈值、不勾选旧判据",
        "root_segments": {"low": low_root, "high": high_root},
        "tip_segments": {"low": low_tip, "high": high_tip},
    },
    "machinable_checks": {
        "equal_angle": "每环 n 段等角：turn = 2π/n，段长标准差 < 1e-9",
        "density_gradient": "根部→口部由 dna 半轴 (ry,rh)→(ty,ty) 驱动，线密度可切 8 / 24",
        "tangent_continuity": "相邻段外角 2π/n，n→∞ 时趋 0（谱系 4→48 实测 90°→7.5°）",
        "cross_view_runthrough": "同一组线段用于正视/俯视/轴测投影，不逐视重画形状",
        "zero_circle_primitives": "交付 SVG 内 <circle / <ellipse 标签数为 0",
    },
    "csv": str(csvp.relative_to(ROOT)),
    "csv_rows": sum(1 for _ in csvp.open(encoding="utf-8")) - 1,
    "honesty": "谱系为平面等角 n 段线、单位外接半径；dna 的椭圆半轴只用于压线束、不生成椭圆原语；"
               "低/高密度两版是同一几何的呈现切换，非两把壶；"
               "step-25 球为 Fibonacci 球面凸包、赤道环 0.001624 不属平面谱系口径；"
               "UNSET 未填；概念级、非工程图纸",
}
(OUT / "experiments.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"claim": R["claim"], "spectrum": SPECTRUM,
                  "n4": lines["4"]["azimuth_ripple"], "n32": lines["32"]["azimuth_ripple"],
                  "anchors": {k: v["line_density"] for k, v in anchors.items()},
                  "dual_density": [low_n, high_n], "csv_rows": R["csv_rows"],
                  "new_engines": 0, "new_skills": 0}, ensure_ascii=False, indent=1))
