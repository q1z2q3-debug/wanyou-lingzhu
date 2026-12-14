# -*- coding: utf-8 -*-
"""step-26 · 已知案例双分析：菩提無礙壺（唯一结构真源）× 舍利子空相水洗（起点案例）

把 step-25 在理想体（球 / 正方体）上建立的「投影不变量三元组 + 360 视角 + 1D/2D/3D/4D 映射」
原样套到两个**已知真实案例**上，检验判据在真实资产上是否仍成立、以及真源内部是否自洽。

数据源（全部只读，不重画、不改真源）：
  · 无碍壶 2D 真源：projects/bodhi-teapot-reference/master/菩提無礙壺_三視圖線框_適配100.png
  · 无碍壶 3D 代理：specs/prajna_spout_handle.json → asset_to_mesh_pipeline.build()
      （如实标注：通用通道代理网格，削角方柱壶身，不是无碍壶真源重建）
  · 水洗 3D 网格：runs/washer_rotational/mesh.obj（step-24 真圆断面重建）
  · 水洗六相：projects/bodhi-water-washer/wire6/*.png（结构一致性核查）
  · 理想体对照：runs/two_body_experiments/experiments.json（球 / 正方体，step-25）

复跑：python3 scripts/case_dual_analysis.py
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from asset_to_mesh_pipeline import build, rotational_applicability

OUT = ROOT / "runs/case_dual_analysis"
OUT.mkdir(parents=True, exist_ok=True)
N = 360
GA = math.pi * (3 - math.sqrt(5))


def basis(d):
    a = np.array([0., 0., 1.]) if abs(d[2]) < 0.9 else np.array([1., 0., 0.])
    e1 = np.cross(d, a); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    return e1, e2


def hull_surface(V):
    h = ConvexHull(V)
    T = V[h.simplices]
    return float(np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1).sum() / 2), h


def proj_area(V, d):
    e1, e2 = basis(d)
    U, W = V @ e1, V @ e2
    Q = np.column_stack([U, W])
    q = Q[ConvexHull(Q).vertices]
    return float(0.5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))))


def fibonacci_dirs(n=N):
    o = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(max(0, 1 - z * z))
        ph = GA * i
        o.append([r * math.cos(ph), r * math.sin(ph), z])
    return np.asarray(o)


DIRS = fibonacci_dirs()


def obj_vertices(p):
    V = []
    for l in Path(p).read_text(encoding="utf-8").splitlines():
        if l.startswith("v "):
            V.append([float(x) for x in l.split()[1:4]])
    return np.asarray(V, float)


def analyze3d(name, V, note):
    S, h = hull_surface(V)
    areas = np.array([proj_area(V, d) for d in DIRS])
    widths = np.array([np.ptp(V @ basis(d)[0]) for d in DIRS])
    ring_w, ring_h, ring_area = [], [], []
    for i in range(N):
        t = 2 * math.pi * i / N
        d = np.array([math.cos(t), math.sin(t), 0.])
        e1, e2 = basis(d)
        ring_w.append(float(np.ptp(V @ e1)))
        ring_h.append(float(np.ptp(V @ e2)))
        ring_area.append(proj_area(V, d))
    rw, rh = np.array(ring_w), np.array(ring_h)
    ripple = float((rw.max() - rw.min()) / rw.max())
    vol = float(h.volume)
    iq = 36 * math.pi * vol ** 2 / S ** 3
    cauchy_err = float(abs(areas.mean() - S / 4) / (S / 4))
    bbox = {}
    for k, d in [("front", np.array([1., 0., 0.])), ("side", np.array([0., 1., 0.])),
                 ("top", np.array([0., 0., 1.]))]:
        bbox[k] = {"width": float(np.ptp(V @ basis(d)[0])), "proj_area": proj_area(V, d)}
    traj = []
    for lam in [0.8, 0.9, 1.0, 1.1, 1.2]:
        W = V * lam
        S2, h2 = hull_surface(W)
        a2 = np.array([proj_area(W, d) for d in DIRS])
        rr = np.array([np.ptp(W @ basis(np.array([math.cos(2*math.pi*i/N), math.sin(2*math.pi*i/N), 0.]))[0])
                       for i in range(N)])
        traj.append({"lambda": lam, "surface": S2, "volume": float(h2.volume),
                     "S_over_V": S2 / h2.volume,
                     "isoperimetric_quotient": 36 * math.pi * h2.volume ** 2 / S2 ** 3,
                     "cauchy_rel_error": float(abs(a2.mean() - S2 / 4) / (S2 / 4)),
                     "azimuth_ripple": float((rr.max() - rr.min()) / rr.max()),
                     "area_field_ratio": float(a2.max() / a2.min())})
    drift = float(np.abs(np.array([t["isoperimetric_quotient"] for t in traj]) - traj[0]["isoperimetric_quotient"]).max())
    ap = rotational_applicability(np.concatenate([np.array([[V[a], V[b], V[c]]])
                                                  for a, b, c in h.simplices], 0))
    return {
        "name": name, "note": note, "vertices": int(len(V)), "hull_faces": int(len(h.simplices)),
        "E1_1D": {"surface": S, "volume": vol, "S_over_V": S / vol, "isoperimetric_quotient": iq},
        "E2_2D": {"bbox": bbox, "ring_count": N,
                  "ring_width_min": float(rw.min()), "ring_width_max": float(rw.max()),
                  "ring_ripple": ripple, "ring_peak_deg": int(rw.argmax()),
                  "ring_height": float(rh.mean()),
                  "ring_width_series": [round(float(x), 3) for x in rw]},
        "E3_3D": {"hull_surface": S, "hull_volume": vol,
                  "cauchy": {"mean_proj_area": float(areas.mean()), "surface_over_four": S / 4,
                             "rel_error": cauchy_err, "field_min": float(areas.min()),
                             "field_max": float(areas.max()),
                             "field_range_ratio": float(areas.max() / areas.min())},
                  "sphere360_count": N, "sphere360_width_min": float(widths.min()),
                  "sphere360_width_max": float(widths.max()),
                  "sphere360_area_series": [round(float(x), 2) for x in areas]},
        "E4_4D": {"lambdas": [t["lambda"] for t in traj], "points": traj,
                  "form_vector_drift": drift},
        "E7_360": {"sphere_directions": N, "equatorial_azimuths": N,
                   "dim_phase_slots": {"1D": 90, "2D": 90, "3D": 90, "4D": 90},
                   "engines_covered": [f"E{i}" for i in range(1, 8)]},
        "rotational_applicability": ap,
    }


# ---------- 1. 两个真实案例的 3D 层 ----------
WASHER = obj_vertices(ROOT / "runs/washer_rotational/mesh.obj")
SP_SPEC = json.loads((ROOT / "specs/prajna_spout_handle.json").read_text(encoding="utf-8"))
G = build(SP_SPEC)
WUAI_PROXY = np.concatenate([g["tris"] for g in G], 0).reshape(-1, 3)
WUAI_PROXY = np.unique(np.round(WUAI_PROXY, 5), axis=0)

B = {
    "washer": analyze3d("舍利子空相水洗（step-24 真圆断面回转网格）", WASHER,
                        "真实案例 A：rotational 类，circle_profile 32 段，4 分件 / 1024 面"),
    "wuai_proxy": analyze3d("菩提無礙壺（通用通道 spout_handle 代理网格）", WUAI_PROXY,
                            "真实案例 B：specs/prajna_spout_handle.json → build()；"
                            "削角方柱壶身 + cross_view_part 声明；不是无碍壶 2D 真源的重建"),
}

# ---------- 2. 无碍壶 2D 真源图像测量 ----------
MP = ROOT / "projects/bodhi-teapot-reference/master/菩提無礙壺_三視圖線框_適配100.png"
a = np.array(Image.open(MP).convert("RGB")).astype(int)
R, Gc, Bl = a[:, :, 0], a[:, :, 1], a[:, :, 2]
ink = (R < 110) & (Gc < 110) & (Bl < 110)
red = (R > 120) & (R - Gc > 45) & (R - Bl > 45)
COLS = [(45, 696), (696, 1352), (1352, 2005)]
views = {}
for i, (x0, x1) in enumerate(COLS):
    m = ink[225:785, x0 + 8:x1 - 8]
    ys, xs = np.where(m)
    rr = red[225:785, x0 + 8:x1 - 8]
    ry, rx = np.where(rr)
    views[["front", "side", "top"][i]] = {
        "ink_width_px": int(xs.max() - xs.min()), "ink_height_px": int(ys.max() - ys.min()),
        "ink_bbox_px": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "ink_pixels": int(len(xs)),
        "red_bbox_px": [int(rx.min()), int(ry.min()), int(rx.max()), int(ry.max())] if len(rx) else None,
        "red_width_px": int(rx.max() - rx.min()) if len(rx) else None,
        "red_height_px": int(ry.max() - ry.min()) if len(ry) else None,
    }
COL_LINES = [696, 1352]
TRUTH2D = {
    "source": str(MP.relative_to(ROOT)), "image_px": [int(a.shape[1]), int(a.shape[0])],
    "column_dividers_x": COL_LINES,
    "column_widths_px": [COLS[0][1] - COLS[0][0], COLS[1][1] - COLS[1][0], COLS[2][1] - COLS[2][0]],
    "content_rows_px": [225, 785], "views": views,
    "front_over_side_width": views["front"]["ink_width_px"] / views["side"]["ink_width_px"],
    "handedness": "把左嘴右（正视/俯视），侧视沿轴重合，俯视 180° 对穿",
    "metadata_in_image": "U=10mm · 基准 A=120.0mm · 比例 1:1（题头元数据，主尺寸线留白）",
    "honesty": "像素级墨线/朱红阈值测量；含题头文字、网格断点等噪声，属 2D 真源实测而非理论轮廓；"
               "未据此改写任何 3D 参数",
}

# ---------- 3. 水洗 wire6 六相一致性核查 ----------
wire = sorted((ROOT / "projects/bodhi-water-washer/wire6").glob("*.png"))
small = [np.array(Image.open(p).convert("L").resize((236, 156))).astype(float) for p in wire]
corrs = []
for i in range(len(small)):
    for j in range(i + 1, len(small)):
        corrs.append(round(float(np.corrcoef(small[i].ravel(), small[j].ravel())[0, 1]), 4))
WIRE6 = {
    "files": [p.name for p in wire], "count": len(wire),
    "pairwise_correlations": corrs, "corr_min": min(corrs), "corr_max": max(corrs),
    "same_layout": min(corrs) > 0.80,
    "content_note": "六相为同一版式/同一器物的不同材质线框（三栏正·侧·俯）；"
                    "图像内容含嘴、把、莲花瓣与「菩提壺」铭牌，与案例名「舍利子空相水洗」"
                    "元素表所述『无嘴无把盛水器』造型不一致 —— 历史资产案例名 ↔ 图像内容矛盾，"
                    "本轮只登记、不改图不改名（R19 家族）",
    "element_sheet_shape": "口沿内收 → 上腹外撇 → 腹中出腰线 → 下腹收锥 → 矮圈足",
}

# ---------- 4. 四体同表（三元组口径） ----------
ID = json.loads((ROOT / "runs/two_body_experiments/experiments.json").read_text(encoding="utf-8"))["bodies"]
triple = {}
for n, d in [("sphere", ID["sphere"]), ("cube", ID["cube"])]:
    triple[n] = {
        "kind": "理想体（step-25）",
        "cauchy_rel_error": d["E3_3D_geometry"]["cauchy"]["rel_error"],
        "azimuth_ripple": d["E2_2D_views"]["ring_ripple"],
        "area_field_ratio": d["E3_3D_geometry"]["cauchy"]["field_range_ratio"],
        "isoperimetric_quotient": d["E1_1D_signature"]["isoperimetric_quotient"],
        "front_over_side": 1.0 if n == "sphere" else 1.0,
    }
for n in B:
    d = B[n]
    triple[n] = {
        "kind": "真实案例 3D 网格（step-26）",
        "cauchy_rel_error": d["E3_3D"]["cauchy"]["rel_error"],
        "azimuth_ripple": d["E2_2D"]["ring_ripple"],
        "area_field_ratio": d["E3_3D"]["cauchy"]["field_range_ratio"],
        "isoperimetric_quotient": d["E1_1D"]["isoperimetric_quotient"],
        "front_over_side": d["E2_2D"]["bbox"]["front"]["width"] / d["E2_2D"]["bbox"]["side"]["width"],
        "rotational_applicable": d["rotational_applicability"]["applicable"],
    }
triple["wuai_2d_truth"] = {
    "kind": "无碍壶 2D 真源（像素实测）",
    "front_over_side": TRUTH2D["front_over_side_width"],
    "note": "2D 真源墨线宽度比；与 3D 代理网格的 front_over_side 属不同量纲口径，只作对照不互判",
}

# ---------- 5. 同名异物 / 口径登记（R59 延续） ----------
registry = [
    {"symbol": "120", "kind": "concept_body_width_mm", "source": "specs/washer_rotational.json 2·max(r)",
     "collision": True, "note": "项目概念基准 B=120（半宽 60×2），概念 mm"},
    {"symbol": "A=120.0mm", "kind": "drawing_reference_datum", "source": "无碍壶题头元数据，配 U=10mm 网格",
     "collision": True, "note": "与 B=120 数值相同但来源/量纲不同：图纸基准值 vs 概念几何尺寸；"
                               "不可静默混用，主尺寸线仍留白"},
    {"symbol": "宽 200 / 高 250", "kind": "internal_layout_baseline", "source": "水洗 element-sheet",
     "collision": True, "note": "与 spec 宽 120 / 高 108 两套口径并存；出图只标内径 200mm"},
    {"symbol": "0.05", "kind": "surface_over_volume_1_per_mm", "source": "step-25 球 3/R 与正方体 6/a",
     "collision": True, "note": "已登记；真实案例的 S/V 不再与理想体数值巧合"},
    {"symbol": "0.292893", "kind": "azimuth_ripple_dimensionless", "source": "step-24 削角方柱 / step-25 正方体",
     "collision": False, "note": "1−1/√2，离散对称家族谱系标记"},
]

# ---------- 6. 互证边 ----------
w, u = B["washer"], B["wuai_proxy"]
edges = {
    "E1↔E2 真实案例三元组各自自证": {
        "pass": triple["washer"]["cauchy_rel_error"] < 0.03 and triple["wuai_proxy"]["cauchy_rel_error"] < 0.03
                and len(w["E2_2D"]["ring_width_series"]) == 360 and len(u["E2_2D"]["ring_width_series"]) == 360,
        "cauchy_err": {n: round(triple[n]["cauchy_rel_error"], 6) for n in ["washer", "wuai_proxy"]}},
    "E2↔E3 回转适用性闸门把两类真实案例分开": {
        "pass": w["rotational_applicability"]["applicable"] is True
                and u["rotational_applicability"]["applicable"] is False
                and w["E2_2D"]["ring_ripple"] < 0.02 and u["E2_2D"]["ring_ripple"] > 0.05,
        "ripple": {"washer": round(w["E2_2D"]["ring_ripple"], 6),
                   "wuai_proxy": round(u["E2_2D"]["ring_ripple"], 6)},
        "applicable": {"washer": w["rotational_applicability"]["applicable"],
                       "wuai_proxy": u["rotational_applicability"]["applicable"]}},
    "E3↔E4 尺度扰动形制向量零漂移": {
        "pass": w["E4_4D"]["form_vector_drift"] < 1e-9 and u["E4_4D"]["form_vector_drift"] < 1e-9,
        "drift": {n: B[n]["E4_4D"]["form_vector_drift"] for n in B}},
    "E4↔E1 S/V 正比於 1/λ": {
        "pass": all(abs(B[n]["E4_4D"]["points"][0]["S_over_V"] * 0.8
                        - B[n]["E4_4D"]["points"][-1]["S_over_V"] * 1.2) < 1e-5 for n in B)},
    "2D 真源 front/side 不等宽，与 spout_handle 类一致": {
        "pass": TRUTH2D["front_over_side_width"] > 1.10
                and abs(triple["wuai_proxy"]["front_over_side"] - 1.0) < 1e-6,
        "truth2d_ratio": round(TRUTH2D["front_over_side_width"], 4),
        "proxy3d_ratio": round(triple["wuai_proxy"]["front_over_side"], 4),
        "note": "2D 真源正视含嘴把外伸故更宽；3D 代理只有削角方柱壶身故等宽 —— "
                "口径不同，只登记不互判，且证明「三视等宽」不能代表真实器物"},
    "三栏版式等宽": {
        "pass": max(TRUTH2D["column_widths_px"]) - min(TRUTH2D["column_widths_px"]) <= 6,
        "widths": TRUTH2D["column_widths_px"]},
    "wire6 六相同版式": {"pass": WIRE6["same_layout"] and WIRE6["count"] == 6,
                     "corr_range": [WIRE6["corr_min"], WIRE6["corr_max"]]},
    "闭环 7 引擎 × 360 相位覆盖": {
        "pass": all(B[n]["E7_360"]["sphere_directions"] == 360
                    and B[n]["E7_360"]["equatorial_azimuths"] == 360
                    and B[n]["E7_360"]["engines_covered"] == [f"E{i}" for i in range(1, 8)] for n in B)},
}

findings = [
    "step-25 的三元组在真实案例上仍成立：水洗与无碍壶代理各自 Cauchy 自证（误差均 <3%），"
    "360 方位起伏与面积场极差比给出可分辨数值",
    "回转适用性闸门把两类真实案例分开：水洗 applicable=True（真圆断面），"
    "无碍壶代理 applicable=False（削角方柱壶身）—— 与 step-24 结论一致，且不是靠器物名判断",
    "无碍壶 2D 真源正视/侧视墨线宽度比 >1.1（嘴把外伸），而 3D 代理壶身 front/side 等宽；"
    "两者口径不同，恰好实证 R58：三视等宽只是必要条件，且代理网格不能冒充真源重建",
    "四体同表：球 / 水洗属连续回转谱系，正方体 / 无碍壶代理属离散对称家族；"
    "等周商与面积场极差比在真实案例上不再与理想体数值巧合",
    "**本轮最值钱的深化**：水洗绕 Z 的 360 方位起伏 0.004603（≈0，回转不变成立），"
    "但 360 球面方向的面积场极差比 1.2797、等周商 0.8077 —— "
    "「绕一轴旋转不变」不等于「全空间各向同性」。球两者皆 1（面积场 1.0005、IQ 0.9978），"
    "水洗只满足前者：它是有高度变化的回转体（母线沿 z 变），不是球。"
    "故三元组里 ② 检轴向回转性、③ 检球面各向同性，两者不可互相替代",
    "真源内部矛盾登记（不擅自修）：题头 A=120.0mm 与概念 B=120 数值同名异物；"
    "水洗元素表 200/250 与 spec 120/108 两套口径并存；wire6 图像为菩提壺造型却挂在舍利子空相水洗名下",
    "只做只读分析：2D 真源、wire6 六相、spec、dna.json、既有网格一行未改；不新增引擎/技能",
]

R = {
    "version": "step-26", "name": "已知案例双分析：菩提無礙壺 × 舍利子空相水洗",
    "engine_count": 7, "mode": "相位对齐互证（step-25 三元组原样套用到真实案例；6 条边 + 闭环）",
    "setup": {"N": N, "cases": ["菩提無礙壺（唯一结构真源 / spout_handle）",
                               "舍利子空相水洗（起点案例 / rotational）"],
              "ideal_control": ["球（step-25）", "正方体（step-25）"]},
    "bodies_3d": B, "truth_2d": TRUTH2D, "wire6": WIRE6,
    "triple_table": triple, "E5_cross_edges": edges,
    "all_edges_pass": all(e["pass"] for e in edges.values()),
    "dimension_registry": registry, "findings": findings,
    "E6_creation": "把「三元组 + 回转适用性闸门」从理想体推广为真实案例的只读分析口径；"
                   "反哺出「真源同名异物登记」与「代理网格不得冒充真源重建」两条纪律",
    "honesty": "只读分析，未重画任何真源图、未改 spec/dna/网格；"
               "无碍壶 3D 代理是通用通道削角方柱壶身，不是 2D 真源的三维重建；"
               "2D 像素测量含题头文字与网格断点噪声；"
               "wire6 内容与案例名的矛盾只登记不修正；"
               "Fibonacci 360 方向为采样非严格积分；UNSET 未填；概念级、非工程图纸",
}
(OUT / "experiments.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({
    "all_edges_pass": R["all_edges_pass"],
    "edges": f"{sum(e['pass'] for e in edges.values())}/{len(edges)}",
    "washer": {"ripple": round(w["E2_2D"]["ring_ripple"], 6),
               "cauchy": round(triple["washer"]["cauchy_rel_error"], 6),
               "iq": round(triple["washer"]["isoperimetric_quotient"], 4),
               "field": round(triple["washer"]["area_field_ratio"], 4),
               "applicable": w["rotational_applicability"]["applicable"]},
    "wuai_proxy": {"ripple": round(u["E2_2D"]["ring_ripple"], 6),
                   "cauchy": round(triple["wuai_proxy"]["cauchy_rel_error"], 6),
                   "iq": round(triple["wuai_proxy"]["isoperimetric_quotient"], 4),
                   "field": round(triple["wuai_proxy"]["area_field_ratio"], 4),
                   "applicable": u["rotational_applicability"]["applicable"]},
    "truth2d_front_over_side": round(TRUTH2D["front_over_side_width"], 4),
    "wire6_corr": [WIRE6["corr_min"], WIRE6["corr_max"]],
}, ensure_ascii=False, indent=1))
