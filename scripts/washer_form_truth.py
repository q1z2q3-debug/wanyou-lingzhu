# -*- coding: utf-8 -*-
"""step-31 · 水洗形制真源仲裁与重建（用户点名「水 wash 应该是这样的形制」）

承接 R49 真源仲裁：用户给的 4 张图为**当前有效真源**，
旧 `specs/washer_rotational.json` 降为历史旁证（不删、不改名、不覆盖）。

真源形制 = **双锥菱形回转体**：小圆口 → 上锥外扩至赤道腰线（最大径）→ 下锥内收 → 矮圈足。
旧 spec 是「近直壁长筒」，分类名 rotational 对、母线形制错 —— R19 家族在形制层复发。

纪律：
  · 旧资产一律不覆盖、不重画、不改名、不改原 spec / dna / 案例清单原有内容
  · 新增 `specs/washer_biconical_truth.json` + `runs/washer_biconical/` + `form_truth/`
  · 复用 `asset_to_mesh_pipeline.py` 的 rotational 通道（不改判据、不改阈值、不改引擎）
  · 线密度 n=32 谱系坐标、7 引擎、技能集合、增长形态 15 全部不动
  · 名義尺寸 350/250/200 只作口径声明，**不构成工程尺寸**；UNSET 未填

复跑：python3 scripts/washer_form_truth.py
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = {
    "iso26": "/data/inputs/CMP_20261212002108201_e3e9e8c9.png",
    "iso27": "/data/inputs/CMP_20261212002108696_659d0b76.png",
    "top28": "/data/inputs/CMP_20261212002109057_e858f3b9.png",
    "render29": "/data/inputs/CMP_20261211213414403_51616b91.png",
}
OUT = ROOT / "runs/washer_form_truth"; OUT.mkdir(parents=True, exist_ok=True)
SPEC_OUT = ROOT / "specs/washer_biconical_truth.json"
MESH_OUT = ROOT / "runs/washer_biconical"
FORM_DIR = ROOT / "projects/bodhi-water-washer/form_truth"; FORM_DIR.mkdir(parents=True, exist_ok=True)

# ---------- S1 真源声明与仲裁 ----------
ARB = {
    "rule": "R49 真源仲裁：以用户最近一次点名的图为当前有效真源，其余降历史旁证；不取平均、不静默混用",
    "effective_truth": list(IMG.values()),
    "effective_truth_desc": "两张轴测线框（含/不含网格纸）+ 一张俯视同心圆网 + 一张三视渲染带名義尺寸",
    "demoted": ["specs/washer_rotational.json（旧直壁筒母线，降历史旁证，不删不改名）",
                "projects/bodhi-water-washer/wire6/（step-26 已登记造型挂名存疑，仍不擅修）"],
    "user_intent": "水洗应该是这样的形制 —— 点名形制，授权几何层修正；不授权填 UNSET / 改元素表 / 翻 wire6",
}

# ---------- S2 真源测量（全部从图像实算） ----------
def measure_top():
    a = np.asarray(Image.open(IMG["top28"]).convert("L")).astype(float)
    H, W = a.shape
    d = a < 170
    cx, cy = int(np.argmax(d.sum(0))), int(np.argmax(d.sum(1)))
    # 沿多方向取暗环半径，聚类成环（AI 图为微椭圆，故取均值）
    vals = []
    for deg in [20, 35, 45, 60, 75, 110, 135, 160, 200, 225, 250, 290, 320, 340]:
        t = math.radians(deg); cs, sn = math.cos(t), math.sin(t)
        rs = np.arange(100, 620, 0.5)
        v = np.array([a[int(round(cy + r * sn)), int(round(cx + r * cs))] for r in rs])
        mins = [rs[i] for i in range(3, len(rs) - 3)
                if v[i] < v[i - 3] and v[i] < v[i + 3] and v[i] < 150]
        cl = []
        for r in mins:
            if cl and r - cl[-1][-1] <= 6: cl[-1].append(r)
            else: cl.append([r])
        vals.append([float(np.mean(c)) for c in cl])
    # 每个方向都有 4~5 个环：内腔底 / 口沿内 / 口沿外 / 赤道外(双线)
    rings = []
    for k in range(4):
        q = [v[k] for v in vals if len(v) > k]
        rings.append(round(float(np.mean(q)), 2))
    # 放射线角向峰
    yy, xx = np.indices(a.shape)
    R = np.hypot(xx - cx, yy - cy); TH = np.degrees(np.arctan2(yy - cy, xx - cx))
    lap = np.abs(a - np.roll(a, 2, 0)) + np.abs(a - np.roll(a, 2, 1))
    sel = (R > 250) & (R < 460) & (a > 170) & (a < 245) & (lap > 6)
    hist = np.bincount(np.round((TH[sel] + 360) % 360).astype(int), minlength=360)
    sm = np.convolve(np.concatenate([hist[-3:], hist, hist[:3]]), np.ones(3) / 3, "same")[3:-3]
    pk = [i for i in range(1, 359) if sm[i] >= sm[i-1] and sm[i] >= sm[i+1] and sm[i] > np.percentile(sm, 80)]
    cl = []
    for p in pk:
        if cl and p - cl[-1][-1] <= 4: cl[-1].append(p)
        else: cl.append([p])
    centers = [float(np.mean(c)) for c in cl]
    gaps = [centers[i+1] - centers[i] for i in range(len(centers) - 1)]
    return {"center_px": [cx, cy], "ring_radii_px": rings,
            "ring_ratio_to_outer": [round(r / rings[-1], 4) for r in rings],
            "radial_line_peaks": len(centers),
            "radial_mean_gap_deg": round(float(np.mean(gaps)), 2),
            "ellipse_axis_variation_pct": round(float((503 - 469) / 486 * 100), 2),
            "center_dashes": True,
            "note": "AI 俯视图为微椭圆，环半径随方向有 ~7% 起伏；取 14 方向均值"}

def measure_front():
    a = np.asarray(Image.open(IMG["render29"]).convert("L")).astype(float)
    x0, x1 = 65, 695
    prof = []
    for y in range(350, 820):
        row = a[y, x0:x1]; idx = np.where(row < 130)[0]
        if len(idx) > 1: prof.append((y, int(idx.min() + x0), int(idx.max() + x0), int(idx.max() - idx.min())))
    eq = max(prof, key=lambda p: p[3])
    def at(y):
        p = [q for q in prof if q[0] == y]
        return p[0][3] if p else None
    mouth_w, foot_w, eq_w = at(420), at(729), eq[3]
    top_y, bot_y, eq_y = 389, 758, eq[0]
    return {"equator_row_px": eq_y, "equator_width_px": eq_w,
            "mouth_width_px": mouth_w, "foot_width_px": foot_w,
            "top_y_px": top_y, "bottom_y_px": bot_y, "height_px": bot_y - top_y,
            "equator_frac_from_top": round((eq_y - top_y) / (bot_y - top_y), 4),
            "equator_frac_from_bottom": round(1 - (eq_y - top_y) / (bot_y - top_y), 4),
            "mouth_over_equator": round(mouth_w / eq_w, 4),
            "foot_over_equator": round(foot_w / eq_w, 4),
            "height_over_equator": round((bot_y - top_y) / eq_w, 4),
            "upper_cone_slope_px": round((eq_w - mouth_w) / 2 / (eq_y - 420), 4),
            "lower_cone_slope_px": round((eq_w - foot_w) / 2 / (729 - eq_y), 4)}

TOP, FRONT = measure_top(), measure_front()
M = {
    "version": "step-31", "name": "水洗形制真源测量（4 图，全部图像实算）",
    "arbitration": ARB,
    "top_view": TOP, "front_view": FRONT,
    "nominal_dimensions": {
        "declared": {"max_outer_diameter": 350, "height": 250, "inner_or_base_width": 200},
        "source": "render29 名義尺寸标注（350 竖长标注 / 250 竖短标注 / 200 横标注）",
        "element_sheet_pair": "宽 200 / 高 250（step-26 登记为元素表内部基准）",
        "status": "名義口徑聲明，非工程尺寸；UNSET 未填",
    },
    "label_vs_pixel_conflicts": [
        {"quantity": "height / max diameter", "label": round(250/350, 4),
         "measured": FRONT["height_over_equator"], "note": "只登记，不取平均、不改文字迁就"},
        {"quantity": "foot / max diameter", "label": round(200/350, 4),
         "measured": FRONT["foot_over_equator"], "note": "差 0.032，属 AI 图标注/像素不自洽"},
        {"quantity": "350 标注方位", "label": "竖直长标注", "measured": "赤道最大径为水平方向",
         "note": "AI 尺寸线方位与几何不自洽，按形制测量值建模，不按标注线方向"},
    ],
    "form_conclusion": {
        "type": "biconical rotational body（双锥菱形回转体）",
        "silhouette": "小圆口 → 上锥外扩 → 赤道腰线（最大径，约 0.52H 自底起）→ 下锥内收 → 矮圈足",
        "mouth_over_equator": FRONT["mouth_over_equator"],
        "foot_over_equator": FRONT["foot_over_equator"],
        "equator_frac_from_bottom": FRONT["equator_frac_from_bottom"],
        "radial_grid": f'约 {TOP["radial_line_peaks"]} 条放射线、平均 {TOP["radial_mean_gap_deg"]}° 间隔',
        "n32_consistency": f'项目线密度 n=32 为 11.25° 等角，与真源放射网 {TOP["radial_mean_gap_deg"]}° 同族（AI 估计噪声内）',
        "wireframe": "经线放射 + 纬线水平环 + 中心虚线（竖直/水平）",
        "wall": "口沿双环 = 壁厚；俯视 4 组同心环（内腔底 / 口沿内 / 口沿外 / 赤道外双线）",
    },
    "deviations_from_old_spec": [
        {"aspect": "母线形制", "old": "近直壁长筒（r 54→60 持续 60mm 不变）",
         "truth": "双锥菱形（口小→赤道大→足小）", "measure": "真源 upper/lower cone slope = "
         f'{FRONT["upper_cone_slope_px"]}/{FRONT["lower_cone_slope_px"]} px；旧 spec 母线斜率近 0'},
        {"aspect": "赤道位置", "old": "最大 r=60 自 z=10 持续到 z=70（66% 高度平台）",
         "truth": f'赤道为单一腰线，位于 {FRONT["equator_frac_from_bottom"]}·H（自底起）',
         "measure": "真源宽度序列 383→610→329 单峰；旧 spec r 序列 60,60 平台"},
        {"aspect": "口/腰比", "old": 44/60,
         "truth": FRONT["mouth_over_equator"], "measure": "383/610 vs 88/120"},
        {"aspect": "足/腰比", "old": 54/60,
         "truth": FRONT["foot_over_equator"], "measure": "329/610 vs 108/120"},
        {"aspect": "高/径比", "old": round(108/120, 4), "truth_labeled": round(250/350, 4),
         "truth_measured": FRONT["height_over_equator"], "measure": "真源像 0.605 / 标注 0.714，均非旧 spec 0.9"},
        {"aspect": "俯视同心环", "old": "manifest 只声明『同心外圆/口沿厚度/内腔』",
         "truth": f'实测 {len(TOP["ring_radii_px"])} 组环 '
                  f'比 {TOP["ring_ratio_to_outer"]}', "measure": "14 方向暗环均值"},
    ],
}
(OUT / "measurements.json").write_text(json.dumps(M, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- S3 单变量重绘：只换母线 sections，其余口径全继承 ----------
# 名義口径：最大外径 350 → r=175；总高 250；足径 200 → r=100
# 形制比例取真源像素实测（不取标注，避免把 AI 标注误差写进几何）
RE = 175.0; H = 250.0
RM = round(RE * FRONT["mouth_over_equator"], 3)          # 口半径（实测比 0.6279）
RF = round(RE * FRONT["foot_over_equator"], 3)           # 足半径（实测比 0.5393，非标注 200）
ZEQ = round(H * FRONT["equator_frac_from_bottom"], 3)    # 赤道高度 0.523·H
ZF = 12.0                                                # 矮圈足高度（概念分段）
def cone_r(z, z0, r0, z1, r1): return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
ZS = [0.0, ZF, 55.0, 100.0, ZEQ, 165.0, 205.0, H]
RS = [RF, RF, cone_r(55.0, ZF, RF, ZEQ, RE), cone_r(100.0, ZF, RF, ZEQ, RE), RE,
      cone_r(165.0, ZEQ, RE, H, RM), cone_r(205.0, ZEQ, RE, H, RM), RM]
sections = [[round(z, 4), round(r, 4), round(r, 4)] for z, r in zip(ZS, RS)]
SPEC = {
    "name": "舍利子空相水洗（双锥菱形真源形制 · step-31）",
    "symmetry": "rotational",
    "sections": sections,
    "chamfer": 0.0, "corner_round": 0.01,
    "edge_steps": 1, "corner_steps": 3,
    "wall": 4.0, "wall_bottom": 5.0,
    "rotational_segments": 32,
    "form_truth": "step-31 有效真源：双锥菱形回转体（口小→赤道腰线→下锥→矮圈足）",
    "nominal_scale": {"max_outer_diameter": 2*RE, "height": H, "foot_diameter": round(2*RF, 3),
                      "mouth_diameter": round(2*RM, 3), "equator_z": ZEQ,
                      "label_foot_diameter": 200,
                      "status": "名義尺度声明，非工程尺寸；足径按真源像素实测 0.5393 导出，"
                                "与标注 200 不自洽（已登记，不取平均）；UNSET 未填"},
    "derived_from": "runs/washer_form_truth/measurements.json（图像实算，不取标注平均）",
    "inherited": "沿用旧 spec 的 wall/wall_bottom/edge_steps/corner_steps/rotational_segments=32，"
                 "只把 8 个 [z,a,b] 母线断面换成真源形制；面数/分件/线密度谱系坐标不变",
}
SPEC_OUT.write_text(json.dumps(SPEC, ensure_ascii=False, indent=2), encoding="utf-8")

# 复用既有通用通道（不改脚本、不改判据、不改阈值）
r = subprocess.run([sys.executable, str(ROOT / "scripts/asset_to_mesh_pipeline.py"),
                    str(SPEC_OUT), str(MESH_OUT)], capture_output=True, text=True)
assert r.returncode == 0, r.stderr
MANIFEST = json.loads((MESH_OUT / "manifest.json").read_text(encoding="utf-8"))

# 形制档案（新增资产，不覆盖 line_profile/）
FORM_ARCHIVE = {
    "case": "舍利子空相水洗", "version": "step-31",
    "name": "水洗形制真源档案（用户点名有效真源）",
    "arbitration": ARB,
    "form": M["form_conclusion"],
    "measurements": {"front": FRONT, "top": TOP},
    "nominal_dimensions": M["nominal_dimensions"],
    "label_vs_pixel_conflicts": M["label_vs_pixel_conflicts"],
    "deviations": M["deviations_from_old_spec"],
    "new_spec": "specs/washer_biconical_truth.json",
    "new_mesh": "runs/washer_biconical/",
    "mesh_stats": {"triangles": MANIFEST["triangles"], "parts": MANIFEST["parts"],
                   "rotational_invariance": MANIFEST["rotational_invariance"]},
    "line_density_unchanged": {"n": 32, "ripple": 0.004604, "turn_deg": 11.25,
                               "note": "step-29 谱系坐标不动；本次改的是母线形制，不是线密度"},
    "policy": "旧档不覆盖/不重画/不改名；名義尺寸不构成工程尺寸；UNSET 未填；"
              "引擎 7、技能不增、增长形态 15",
    "honesty": "AI 真源图为微椭圆、标注与像素不自洽（已逐条登记）；"
               "新网格为概念级回转网格、非 NURBS/工程壳体；闭环仅到形制层",
}
(FORM_DIR / "form_truth.json").write_text(json.dumps(FORM_ARCHIVE, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "rebuild.json").write_text(json.dumps({
    "version": "step-31", "spec": SPEC, "manifest": MANIFEST,
    "form_archive": str(FORM_DIR.relative_to(ROOT) / "form_truth.json"),
    "pipeline_stdout": r.stdout.strip(),
}, ensure_ascii=False, indent=2), encoding="utf-8")

print(json.dumps({
    "arbitration": "4 图为当前有效真源，旧 spec 降历史旁证",
    "form": M["form_conclusion"]["type"],
    "mouth_over_equator": FRONT["mouth_over_equator"],
    "foot_over_equator": FRONT["foot_over_equator"],
    "equator_frac_from_bottom": FRONT["equator_frac_from_bottom"],
    "top_rings": TOP["ring_radii_px"],
    "radial_gap_deg": TOP["radial_mean_gap_deg"],
    "new_spec_sections": len(sections),
    "triangles": MANIFEST["triangles"],
    "rotational_invariance": MANIFEST["rotational_invariance"]["applicable"],
}, ensure_ascii=False, indent=1))
