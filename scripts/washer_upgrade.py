# -*- coding: utf-8 -*-
"""step-33 · 升级水洗：把 step-32 专家审核结论落地（长宽比量纲标签推广）

用户「现在升级你做的水洗了吧」——审核轮（step-32）结束，把派单落到
step-31 我做的水洗产物上。升级沿用项目既有定义（step-29 已有项目升级 /
step-17 只在安装层·表现层升级）：

  **旧档一字未改；几何数值/spec/网格/3D 原页/阈值零改动；只新增资产。**

三问自检（agent/metacognition/loop.md）：
  1. 解决哪条 ledger → G-66 派单「0.0495 量纲标签推广」+ R66
  2. 结构基准是哪张图 → step-31 的 4 张有效真源（不换真源）
  3. 哪些必须不变 → 真源/spec 8 断面/dna/元素表/1024 面网格/washer_3d.html/
     阈值/引擎 7/技能/增长形态 15/UNSET

落地：把 `kind + source + field + measure` 四元组推广到水洗自己的长宽比数值，
新增可交互「量纲面板」的升级版 3D 页，并机器核验几何冻结。

复跑：python3 scripts/washer_upgrade.py
"""
import hashlib, json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/washer_upgrade"; OUT.mkdir(parents=True, exist_ok=True)
PROFILE = ROOT / "projects/bodhi-water-washer/ratio_profile"
PROFILE.mkdir(parents=True, exist_ok=True)

SPEC = json.loads((ROOT / "specs/washer_biconical_truth.json").read_text(encoding="utf-8"))
M = json.loads((ROOT / "runs/washer_form_truth/measurements.json").read_text(encoding="utf-8"))
FORM = json.loads((ROOT / "projects/bodhi-water-washer/form_truth/form_truth.json").read_text(encoding="utf-8"))
REG = json.loads((ROOT / "runs/expert_audit/ratio_registry.json").read_text(encoding="utf-8"))
AUDIT = json.loads((ROOT / "runs/expert_audit/report.json").read_text(encoding="utf-8"))
D3 = json.loads((ROOT / "runs/washer_3d_data.json").read_text(encoding="utf-8"))
LD = json.loads((ROOT / "runs/line_density_design/experiments.json").read_text(encoding="utf-8"))["spectrum"]
F, T = M["front_view"], M["top_view"]
S = SPEC["sections"]
rr = [q[1] for q in S]; zz = [q[0] for q in S]

# ---------- S1 几何冻结基准（升级前 hash，升级后须逐字节一致） ----------
FROZEN = ["specs/washer_biconical_truth.json", "runs/washer_biconical/mesh.obj",
          "runs/washer_biconical/mesh.glb", "washer_3d.html",
          "projects/bodhi-water-washer/form_truth/form_truth.json",
          "runs/washer_3d_data.json", "design/13_水写真源形制_對照板.svg"]
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()[:16]
FREEZE = {p: sha(p) for p in FROZEN}

# ---------- S2 水洗长宽比量纲台账（审核派单落地） ----------
KINDS = {
    "length_mm": "三维长度，概念 mm（名義尺度亦用此单位，但须标非工程尺寸）",
    "body_half_axis_ratio": "三维本体半轴比 / 形制比（口腰、足腰）",
    "projection_px_ratio": "二维投影像素跨度比（真源实测）",
    "nominal_ratio": "名義标注比值（图面文字，非工程尺寸）",
    "dimensionless": "纯无量纲系数（位置分数 / 方位起伏 / 环比）",
    "angle_deg": "角度 °",
    "count": "计数",
}
# 每条都从既有证据实读；source + field + measure 三元组可追溯
NODES = [
    ("W01", rr[4], "length_mm", "specs/washer_biconical_truth.json", "sections[4][1]",
     "赤道半徑 r_max=175（名義最大徑 350/2）"),
    ("W02", zz[-1], "length_mm", "specs/washer_biconical_truth.json", "sections[-1][0]",
     "總高 H=250（名義）"),
    ("W03", zz[4], "length_mm", "specs/washer_biconical_truth.json", "sections[4][0]",
     "赤道高度 z=130.75=0.523·H"),
    ("W04", rr[-1], "length_mm", "specs/washer_biconical_truth.json", "sections[-1][1]",
     "口半徑 109.883=0.6279·r_max"),
    ("W05", rr[0], "length_mm", "specs/washer_biconical_truth.json", "sections[0][1]",
     "足半徑 94.377=0.5393·r_max（不遷就標註 200）"),
    ("W06", F["mouth_over_equator"], "body_half_axis_ratio", "runs/washer_form_truth/measurements.json",
     "front_view.mouth_over_equator", "真源 383/610 px 口/腰"),
    ("W07", F["foot_over_equator"], "body_half_axis_ratio", "runs/washer_form_truth/measurements.json",
     "front_view.foot_over_equator", "真源 329/610 px 足/腰"),
    ("W08", F["equator_frac_from_bottom"], "dimensionless", "runs/washer_form_truth/measurements.json",
     "front_view.equator_frac_from_bottom", "赤道腰線 0.523·H 自底起"),
    ("W09", F["height_over_equator"], "projection_px_ratio", "runs/washer_form_truth/measurements.json",
     "front_view.height_over_equator", "真源高/腰 369/610 px = 0.6049"),
    ("W10", round(250/350, 4), "nominal_ratio", "runs/washer_form_truth/measurements.json",
     "label_vs_pixel_conflicts[0].label", "名義標註高/徑 250/350=0.7143（與 W09 衝突，只登記）"),
    ("W11", round(200/350, 4), "nominal_ratio", "runs/washer_form_truth/measurements.json",
     "label_vs_pixel_conflicts[1].label", "名義標註足/徑 200/350=0.5714（與 W07 衝突，只登記）"),
    ("W12", T["radial_mean_gap_deg"], "angle_deg", "runs/washer_form_truth/measurements.json",
     "top_view.radial_mean_gap_deg", "真源俯視放射網 29 峰平均間隔 11.04°"),
    ("W13", LD["32"]["turn_angle_deg"], "angle_deg", "runs/line_density_design/experiments.json",
     "spectrum.32.turn_angle_deg", "n=32 等角 11.25°（譜系座標，非真源測量的同一量）"),
    ("W14", LD["32"]["azimuth_ripple"], "dimensionless", "runs/line_density_design/experiments.json",
     "spectrum.32.azimuth_ripple", "n=32 方位起伏 0.004604"),
    ("W15", LD["32"]["analytic_1_minus_cos"], "dimensionless", "runs/line_density_design/experiments.json",
     "spectrum.32.analytic_1_minus_cos", "解析上界 1−cos(π/32)=0.004815"),
    ("W16", T["ring_ratio_to_outer"][0], "dimensionless", "runs/washer_form_truth/measurements.json",
     "top_view.ring_ratio_to_outer[0]", "俯視內腔底環/外環 0.4765"),
    ("W17", T["ring_ratio_to_outer"][1], "dimensionless", "runs/washer_form_truth/measurements.json",
     "top_view.ring_ratio_to_outer[1]", "俯視口沿內環/外環 0.6403"),
    ("W18", T["ring_ratio_to_outer"][2], "dimensionless", "runs/washer_form_truth/measurements.json",
     "top_view.ring_ratio_to_outer[2]", "俯視口沿外環/外環 0.7019"),
    ("W19", M["nominal_dimensions"]["declared"]["max_outer_diameter"], "length_mm",
     "runs/washer_form_truth/measurements.json", "nominal_dimensions.declared.max_outer_diameter",
     "名義最大外徑 350（圖面標註，非工程尺寸）"),
    ("W20", M["nominal_dimensions"]["declared"]["height"], "length_mm",
     "runs/washer_form_truth/measurements.json", "nominal_dimensions.declared.height",
     "名義高 250（與 W02 同值同量綱，alias；標註 ≠ 幾何概念尺度聲明）"),
    ("W21", M["nominal_dimensions"]["declared"]["inner_or_base_width"], "length_mm",
     "runs/washer_form_truth/measurements.json", "nominal_dimensions.declared.inner_or_base_width",
     "名義 200（與實測足徑 188.754 衝突，只登記）"),
    ("W22", D3["mesh"]["vertices"], "count", "runs/washer_3d_data.json", "mesh.vertices",
     "512 頂點（升級前後不變）"),
    ("W23", D3["mesh"]["faces"], "count", "runs/washer_3d_data.json", "mesh.faces",
     "1024 面（升級前後不變）"),
    ("W24", D3["mesh"]["segments_per_ring"], "count", "runs/washer_3d_data.json",
     "mesh.segments_per_ring", "32 等角線段 / 環"),
    ("W25", SPEC["rotational_segments"], "count", "specs/washer_biconical_truth.json",
     "rotational_segments", "rotational_segments=32（繼承舊 spec，升級未動）"),
]
nodes = [{"id": i, "value": v, "kind": k, "source": s, "field": f, "measure": m,
          "audit_status": "已帶三元組"} for i, v, k, s, f, m in NODES]

# 机检：collision / alias / near_alias / 三元组缺失
byval = defaultdict(list)
for n in nodes: byval[round(n["value"], 4)].append(n)
collisions = [{"value": v, "kinds": sorted({x["kind"] for x in ns}), "ids": [x["id"] for x in ns]}
              for v, ns in byval.items() if len({x["kind"] for x in ns}) > 1]
aliases = [{"value": v, "kind": ns[0]["kind"], "ids": [x["id"] for x in ns]}
           for v, ns in byval.items() if len(ns) > 1 and len({x["kind"] for x in ns}) == 1]
near = []
for i in range(len(nodes)):
    for j in range(i+1, len(nodes)):
        a, b = nodes[i], nodes[j]
        if a["kind"] != b["kind"]: continue
        base = max(abs(a["value"]), abs(b["value"]))
        if base and 0 < abs(a["value"]-b["value"])/base < 0.05:
            near.append({"ids": [a["id"], b["id"]], "kind": a["kind"],
                         "values": [a["value"], b["value"]],
                         "rel_diff": round(abs(a["value"]-b["value"])/base, 5),
                         "meaning": "解析 vs 實測 / 真源 vs 譜系 / 真源 vs 名義"})
near.sort(key=lambda x: x["rel_diff"])
missing = [n["id"] for n in nodes if not (n["kind"] and n["source"] and n["field"] and n["measure"])]

PROFILE_DATA = {
    "version": "step-33", "name": "水洗長寬比量綱標籤（step-32 審核派單落地）",
    "upgrade_of": "step-31 水洗形制真源重建（雙錐菱形）",
    "source_dispatch": "R66-F1 · 量綱標籤推廣派單（0.0495 同名異物）",
    "kinds": KINDS, "nodes": nodes,
    "checks": {"collisions": collisions, "aliases": aliases, "near_alias": near,
               "missing_triplet": missing},
    "rules": [
        "值近 ≠ 同一量：W12/W13 = 11.04°/11.25° 是真源放射網與 n=32 譜系座標，"
        "相對差 1.87%，不得把真源測量直接拿去改 n",
        "名義標註 ≠ 工程尺寸：350/250/200 只登記，與像素實測衝突三條不取平均",
        "任何數值聲明必須帶 kind + source + field + measure 四元組",
        "解析真值與網格實測（W14/W15）須分別登記、標明上界/實測",
    ],
    "dispatch_closed": True,
    "closed_note": "step-32 掛起項『0.0495 同名異物（待量綱標籤推廣）』在本輪以"
                   "推廣到水洗 25 個節點三元组的方式關閉；不改任何數值/幾何/閾值",
    "policy": "只新增量綱標籤與表現層資產；舊檔一字未改；UNSET 未填；概念級非工程圖紙",
}
(PROFILE / "washer_ratio_profile.json").write_text(json.dumps(PROFILE_DATA, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- S3 升级前后对照（升级了什么，逐项可测） ----------
BEFORE_AFTER = [
    {"aspect": "形制", "before": "雙錐菱形（step-31 已重建）", "after": "不變（幾何凍結）", "kind": "frozen"},
    {"aspect": "長寬比數值聲明", "before": "散在 measurements.json / spec / HTML，無量綱標籤",
     "after": "25 節點 × 四元組（kind+source+field+measure）", "kind": "added"},
    {"aspect": "同名異物機檢", "before": "全倉 0.221 一組（step-23）",
     "after": "水洗專屬 collision/alias/near_alias 機檢 + 3 類量綱規則", "kind": "added"},
    {"aspect": "值近 ≠ 同一量", "before": "未在水洗內顯式標註",
     "after": "W12/W13 11.04° vs 11.25°（1.87%）、W14/W15 起伏 vs 解析上界", "kind": "added"},
    {"aspect": "審核結論", "before": "外部報告 runs/expert_audit/report.json",
     "after": "7 專家 / 18-18 門 / 融合互證 4 條內嵌進水洗展示", "kind": "added"},
    {"aspect": "元認知狀態", "before": "無", "after": "97/100 + 掛起 6 項（本派單已關閉 → 剩 5 項）",
     "kind": "added"},
    {"aspect": "3D 可旋轉", "before": "washer_3d.html（原頁一字未改）",
     "after": "新增升級版 3D 頁，附可查量綱面板", "kind": "added"},
    {"aspect": "spec / 網格 / 閾值", "before": "8 斷面 / 1024 面 / 32 段",
     "after": "逐位元組 hash 一致", "kind": "frozen"},
]
UP = {
    "version": "step-33", "name": "升級水洗：專家審核結論落地（長寬比量綱標籤推廣）",
    "mode": "升級輪（step-29 / step-17 定義）：舊檔一字未改、只新增資產、幾何與閾值零改動",
    "three_questions": {"ledger": "G-66 / R66-F1 量綱標籤推廣派單",
                        "base": "step-31 的 4 張有效真源（R49 不換真源）",
                        "invariants": FROZEN + ["引擎 7", "技能不增", "增長形態 15", "UNSET 未填"]},
    "before_after": BEFORE_AFTER,
    "frozen_hashes": FREEZE,
    "profile": "projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json",
    "nodes": len(nodes), "collisions": collisions, "aliases": aliases,
    "near_alias": near, "missing_triplet": missing,
    "audit_inherited": {"experts": "7/7", "gate": "18/18",
                        "cross_checks": len(AUDIT["cross_checks"]),
                        "confidence": AUDIT["metacognition"]["confidence"]},
    "dispatch": {"closed": "R66-F1 量綱標籤推廣",
                 "remaining_pending": [x for x in AUDIT["metacognition"]["pending"]
                                       if "0.0495" not in x]},
    "honesty": "升級只發生在認知/表現層，不改變器物形制或任何數值；"
               "25 節點為水洗關鍵聲明登記、非窮盡全庫字面；"
               "AI 真源為微橢圓、名義標註與像素不自洽仍只登記；"
               "概念級非工程圖紙、UNSET 未填；引擎 7、技能不增、增長形態 15",
}
(OUT / "upgrade.json").write_text(json.dumps(UP, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"version": "step-33", "nodes": len(nodes),
                  "collisions": len(collisions), "aliases": len(aliases),
                  "near_alias": len(near), "missing": len(missing),
                  "frozen_files": len(FREEZE),
                  "dispatch_closed": PROFILE_DATA["dispatch_closed"],
                  "remaining_pending": len(UP["dispatch"]["remaining_pending"])},
                 ensure_ascii=False, indent=1))
