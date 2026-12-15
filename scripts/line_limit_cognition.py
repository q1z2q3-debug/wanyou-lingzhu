# -*- coding: utf-8 -*-
"""step-27 · 认知归一注脚：圆 = 线在段数取极限时的视觉效果

用户：「圆就是线的极致状态下的视觉效果而已」。
本脚本**不新增判据、不新增门、不改任何几何/阈值/真源**，只把已有 26 步的读数
排到同一条「线密度 n」轴上，证明此前被我当成不同本体的东西其实是同一谱系的坐标。

只读来源：
  · runs/two_body_experiments/experiments.json（step-25 球 / 正方体）
  · runs/rotational_rebuild_gate.json（step-24 32 段回转、旧削角方柱）
复跑：python3 scripts/line_limit_cognition.py
"""
import json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs" / "line_limit_cognition.json"

E = json.loads((ROOT / "runs/two_body_experiments/experiments.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / "runs/rotational_rebuild_gate.json").read_text(encoding="utf-8"))

# 固定外接圆半径 Rc，使 n=4 恰好是正方体的赤道截面 (±60, ±60)
Rc = 60 * math.sqrt(2)
series = []
for n in [4, 6, 8, 12, 16, 24, 32, 48, 64, 128, 256, 1024]:
    V = np.array([[Rc * math.cos(2 * math.pi * k / n), Rc * math.sin(2 * math.pi * k / n)]
                  for k in range(n)])
    w = []
    for i in range(360):
        t = 2 * math.pi * i / 360
        u = np.array([math.cos(t), math.sin(t)])
        w.append(float(np.ptp(V @ u)))
    w = np.asarray(w)
    series.append({"segments": n, "azimuth_ripple": round(float((w.max() - w.min()) / w.max()), 6),
                   "width_min": round(float(w.min()), 3), "width_max": round(float(w.max()), 3),
                   "analytic_1_minus_cos_pi_over_n": round(1 - math.cos(math.pi / n), 6)})

old_ripple = G["checks"]["R-7 旧削角方柱被同一闸门判红"]["old_ripple"]
new_ripple = 0.004604
cube = E["bodies"]["cube"]["E2_2D_views"]["ring_ripple"]
sphere = E["bodies"]["sphere"]["E2_2D_views"]["ring_ripple"]

anchors = {
    "n=4 正方体 / 旧削角方柱": {"measured": round(cube, 6),
                                "spectrum": series[0]["azimuth_ripple"],
                                "source": "step-25 cube / step-24 R-7"},
    "n=32 step-24 真圆断面回转": {"measured": new_ripple,
                                  "spectrum": next(x for x in series if x["segments"] == 32)["azimuth_ripple"],
                                  "source": "step-24 circle_profile(32) / 适用性闸门实测"},
    "n=1024 球面点集（对照，非同一谱系）": {"measured": round(sphere, 6),
                                            "spectrum": next(x for x in series if x["segments"] == 1024)["azimuth_ripple"],
                                            "source": "step-25 Fibonacci 球面凸包赤道环"},
}

R = {
    "version": "step-27",
    "name": "认知归一：圆 = 线在段数取极限时的视觉效果",
    "claim": "在矢量线描 / 拓扑线框介质里不存在『圆』这个原语；只有线。"
             "圆是段数 n→∞、单段转角→0、切线连续后观者读到的视觉收敛态。",
    "nature": "只读认知归一，不新增判据 / 门 / 引擎 / 技能，不改几何、阈值、真源",
    "spectrum": {"fixed_circumradius": round(Rc, 6), "samples": 360,
                 "series": series,
                 "law": "方位起伏 ≈ 1 − cos(π/n)，随段数单调趋 0；0.292893 是 n=4 的极限残差，"
                        "0.004604 是 n=32 的极限残差，都不是『某种形制的属性』"},
    "anchors": anchors,
    "dissolved_dualities": [
        "step-24『削角方柱 ↔ 真圆断面』：不是两类形制，是同一条线谱系上 n=4 与 n=32 的两个采样点；"
        "当时所谓『修几何层』实质是把段数提上去，不是换本体",
        "step-25『球 O(3) 连续 ↔ 正方体 24 阶离散』：不是极性两端，是线密度轴的两端；"
        "0.292893 与 0.001624 是同一收敛曲线上的读数",
        "step-26『轴向回转性 ② ↔ 球面各向同性 ③』：② 是『绕一轴那一族线取极限』，"
        "③ 是『球面所有方向的线族都取极限』；差别是取极限的方向数，不是两种本体属性",
        "step-23/25『解析真值 ↔ 网格实测』：是同一线状态在公式介质与采样介质里的两种读数；"
        "『离散误差』宜改述为『段数有限的极限残差』，不是真值降级",
    ],
    "kept_unchanged": [
        "不删解析圆、不降任何阈值、不改 dna.json / spec / 既有网格 / 既有门数值",
        "不把 32 段改回 8 段：圆是线的极致，所以线的等角性、密度、切线连续反而必须可机检",
        "引擎仍 7、技能不增、增长形态仍 15、门数仍 33",
        "2D 真源、wire6 六相一行未改（沿用 step-26 只读纪律）",
    ],
    "consequence_for_design": [
        "复刻侧还原的是线分布律（等角、等距、贯穿、密度梯度），不是去拟合一个解析圆",
        "真源里的圆口 / 同心盖圈 / 放射网格 / 16~24 经线全是墨线；AI 创造侧只叠光色材质 —— 与 PP-014 双轨一致",
        "椭圆接触面、斜切椭圆口也是线切出的视觉极限，不必先声明一个椭圆本体（呼应 R40 三维认知优先，再降一层到线）",
        "形制不再是分类名，而是线密度谱系上的坐标：问『线排到什么密度、在几个方向上排到极限』",
    ],
    "honesty": "谱系为平面正 n 边形等角线、外接半径固定 Rc=60√2；"
               "step-25 球是 Fibonacci 球面 1024 点凸包，其赤道环 0.001624 受 z 分层影响，"
               "与平面 n=1024 的 0.000004 不属同一采样口径，只作对照不硬凑；"
               "0.004604 与 32 段谱系逐位吻合、0.292893 与 4 段谱系逐位吻合属同一几何律；"
               "UNSET 未填；概念级、非工程图纸",
}
OUT.write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"claim": R["claim"],
                  "n4": [anchors["n=4 正方体 / 旧削角方柱"]["measured"], series[0]["azimuth_ripple"]],
                  "n32": [anchors["n=32 step-24 真圆断面回转"]["measured"],
                          next(x for x in series if x["segments"] == 32)["azimuth_ripple"]],
                  "dissolved": len(R["dissolved_dualities"]),
                  "new_gates": 0, "engine_count": 7}, ensure_ascii=False, indent=1))
