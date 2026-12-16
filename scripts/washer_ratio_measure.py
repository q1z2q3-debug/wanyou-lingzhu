# -*- coding: utf-8 -*-
"""step-34 · 长高比真源像素测量（两张新点名图 + 有效正投影真源）

用户「长高比也不对，深入思考后升级」，附：
  A = CMP_20261212002108696_659d0b76.png（带网格轴测线框，step-31 四真源之一，重申）
  B = CMP_20261216214936252_62c12a66.png（新陶瓷渲染实物，产品展示视角）

纪律：
  · A/B 均**轴测/产品视角**（口面椭圆可见、含俯角），只作形制旁证，
    **不出正投影复刻数值**（step-14 实物图纪律）；
  · 正投影 H/D 的有效读数来自 step-31 四真源组中的渲染三视正视图，
    已落 `runs/washer_form_truth/measurements.json`：height_over_equator = 0.6049；
  · 三份读数并列登记，不取平均、不静默混用（R49 / step-23 量纲纪律）。

复跑：python3 scripts/washer_ratio_measure.py
"""
import json, math
import numpy as np, cv2
from PIL import Image
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/washer_ratio_truth"; OUT.mkdir(parents=True, exist_ok=True)
A = Path("/data/inputs/CMP_20261212002108696_659d0b76.png")
B = Path("/data/inputs/CMP_20261216214936252_62c12a66.png")

# ---------- A：轴测线框（深墨线，网格为浅灰 g≈215-240） ----------
a = np.array(Image.open(A).convert("L")).astype(float)
d = a < 190
rows = []
for y in range(400, 1080):
    xs = np.where(d[y])[0]
    xs = xs[(xs < 1250) & (xs > 200) & (np.abs(xs - 717) > 6)]  # 去水印区 / 去左缘噪声 / 去中轴虚线
    if len(xs) >= 4:
        rows.append((y, int(xs.min()), int(xs.max()), int(xs.max()-xs.min())))
wide = max(rows, key=lambda q: q[3])
# 口沿上缘：第一行出现暗线（口顶弧），足底：最后一行有足够宽度的暗线
top = rows[0][0]
bottom = max(y for y, x0, x1, w in rows if w > 200)
A_res = {
    "file": A.name, "kind": "axonometric_wireframe_px",
    "detector": "g<190 深墨线；x 窗口 200..1250，排除 x≈717 中轴虚线与水印；y 窗口 400..1080",
    "top_y_px": top, "equator_row_px": wide[0], "bottom_y_px": bottom,
    "equator_width_px": wide[3], "view_height_px": bottom - top,
    "view_height_over_width": round((bottom-top)/wide[3], 4),
    "equator_frac_from_top": round((wide[0]-top)/(bottom-top), 4),
    "role": "形制旁证（轴测，含俯角与口面展开），不出正投影复刻数值",
}

# ---------- B：陶瓷渲染实物（grabCut 主连通域，排除黑铭牌干扰） ----------
b0 = np.array(Image.open(B).convert("L")).astype(float)
im_bgr = cv2.imread(str(B))
g = cv2.cvtColor(im_bgr, cv2.COLOR_BGR2GRAY)
mask = np.zeros(g.shape, np.uint8)
bgd = np.zeros((1,65), np.float64); fgd = np.zeros((1,65), np.float64)
cv2.grabCut(im_bgr, mask, (360,160,1350,880), bgd, fgd, 8, cv2.GC_INIT_WITH_RECT)
m = np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD), 1, 0).astype("uint8")
n, lab, stats, cent = cv2.connectedComponentsWithStats(m, 8)
big = sorted(stats[1:].tolist(), key=lambda s:-s[4])[0]
x0, y0, bw, bh, area = big
# 赤道 = 主连通域内逐行宽度最大的行
widest = max(range(y0, y0+bh), key=lambda y: (lab[y]==np.argmax(stats[1:,4])+1).sum())
B_res = {
    "file": B.name, "kind": "rendered_product_px",
    "detector": "grabCut 矩形初始化 (360,160,1350,880) + 最大连通域 bbox；"
                "黑铭牌带 x 960..1110 自然分离为次连通域，不污染主轮廓",
    "bbox": [x0, y0, bw, bh], "component_area_px": int(area),
    "top_y_px": y0, "equator_row_px": widest, "bottom_y_px": y0+bh,
    "equator_width_px": bw, "view_height_px": bh,
    "view_height_over_width": round(bh/bw, 4),
    "equator_frac_from_top": round((widest-y0)/bh, 4),
    "plaque_present": True, "plaque_text": "諸法空相",
    "role": "形制旁证（产品展示视角，含俯角、口面椭圆与接地阴影），不出正投影复刻数值",
}

# ---------- C：有效正投影真源读数（step-31 四真源组） ----------
M = json.loads((ROOT / "runs/washer_form_truth/measurements.json").read_text(encoding="utf-8"))
F = M["front_view"]
C_res = {
    "source": "runs/washer_form_truth/measurements.json · front_view（step-31 四真源组的渲染三视正视图）",
    "kind": "orthographic_px_ratio",
    "height_px": F["height_px"], "equator_width_px": F["equator_width_px"],
    "height_over_equator": F["height_over_equator"],
    "mouth_over_equator": F["mouth_over_equator"],
    "foot_over_equator": F["foot_over_equator"],
    "equator_frac_from_bottom": F["equator_frac_from_bottom"],
    "role": "有效真源的正投影读数，可出复刻数值（R49 仲裁）",
}

# ---------- 当前几何与偏差 ----------
S = json.loads((ROOT / "specs/washer_biconical_truth.json").read_text(encoding="utf-8"))
sec = S["sections"]
H_old, R_max = sec[-1][0], max(q[1] for q in sec)
D = 2*R_max
cur = round(H_old/D, 4)
truth = C_res["height_over_equator"]
gap = round(cur - truth, 4)
H_new = round(truth*D, 4)
scale = round(H_new/H_old, 6)

R = {
    "version": "step-34", "name": "水洗长高比真源测量与仲裁",
    "user_directive": "长高比也不对，深入思考后升级",
    "arbitration": {
        "rule": "R49：有效真源的正投影读数出复刻数值；轴测/产品视角图只作形制旁证，"
                "不出复刻数值；三份读数并列登记，不取平均、不静默混用",
        "effective": "step-31 四真源组的渲染三视正视图（0.6049）",
        "reaffirmed": [A.name],
        "new_form_evidence": [B.name],
        "note": "用户本轮重新点名 A（step-31 真源之一）并新增 B；两者均非严格正投影，"
                "故不替换有效正投影读数，而是用它校正整体 H/D",
    },
    "measurements": {"A_axon_wire": A_res, "B_render_product": B_res, "C_orthographic": C_res},
    "current_geometry": {"spec": "specs/washer_biconical_truth.json", "H": H_old, "D": D,
                         "H_over_D": cur, "source_of_H": "名义标注 250（350/250 口径）"},
    "gap": {"nominal_H_over_D": round(250/350, 4), "effective_H_over_D": truth,
            "current_minus_truth": gap, "relative_pct": round(gap/truth*100, 2),
            "direction": "当前偏高（H/D 大于有效真源）"},
    "solution": {"keep": "D=350 概念基准（俯视口径 / 名义最大外径）与三个形制比、赤道位置比",
                 "change": "H: 250 → %.4f（= 0.6049 × 350）；全部 z 断面按 %.6f 竖向缩放" % (H_new, scale),
                 "H_new": H_new, "z_scale": scale,
                 "unchanged_ratios": ["mouth_over_equator 0.6279", "foot_over_equator 0.5393",
                                      "equator_frac_from_bottom 0.523"]},
    "cognition": {
        "finding": "step-31 声明『形制按实测比例建模、不取标注平均』，三个形制比确实由像素导出，"
                   "但整体 H 沿用了名义标注 250 —— 冲突只登记在 label_vs_pixel_conflicts，"
                   "没有落实到几何层。属 R19 家族（文字↔几何）在『标注口径↔像素口径』"
                   "整体尺度上的漏网，也是 R55 量纲错配的近亲。",
        "why_missed": "step-31 的门只查单峰性、口/腰、足/腰、赤道位置与旋转不变性，"
                      "没有一条判据查整体 H/D；审核轮 step-32 把 0.6049 登记为 W09、"
                      "0.7143 登记为 W10，但只标『冲突只登记』，未把它们绑定到几何产物。",
        "new_rule": "任何『只登记』的标注↔像素冲突，必须同时声明它在哪一层的产物里生效或明确不生效；"
                    "整体尺度类比值须进几何门的验收项",
    },
    "honesty": "A/B 的视高/视宽为轴测与产品视角读数，含俯角、口面展开与投影阴影，"
               "彼此不自洽，实测口径绑定 measurements.A_axon_wire.view_height_over_width 与 "
               "measurements.B_render_product.view_height_over_width（逐字段实读，不硬编码数值以免过期）；"
               "不与正投影读数取平均；像素检测有阈值与窗口设定；UNSET 未填；概念级非工程图纸",
}
(OUT / "measurements.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"A_view_H_over_W": A_res["view_height_over_width"],
                  "B_view_H_over_W": B_res["view_height_over_width"],
                  "C_effective_H_over_D": truth, "current_H_over_D": cur,
                  "gap": gap, "relative_pct": R["gap"]["relative_pct"],
                  "H_new": H_new, "z_scale": scale}, ensure_ascii=False, indent=1))
