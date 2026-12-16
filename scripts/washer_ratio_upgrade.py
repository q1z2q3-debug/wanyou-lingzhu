# -*- coding: utf-8 -*-
"""step-34 · 水洗长高比升级：按有效正投影真源校正整体 H/D

用户「长高比也不对，深入思考后升级」。

升级性质：**几何修正轮**（不同于 step-33 的纯表现层升级）
  · 旧 spec / 旧网格 / 旧 3D 页 **降历史旁证，不删不改名**；
  · 新建 v2 资产：spec、1024 面网格、3D 数据、可旋转页、量纲台账、对照板、门；
  · 保持 D=350 概念基准、三个形制比、赤道位置比、8 断面、32 段、壁参数、7 引擎 / 技能 / 增长形态 15 / UNSET。

三问自检（loop.md）：
  ledger = G-68 / 本轮「长高比也不对」；
  基准 = step-31 四真源组的渲染三视正视图（0.6049），用户本轮重申 A、新增 B 皆作形制旁证；
  不变清单 = 真源图 / 旧档 / D / 形制比 / 赤道位置 / 线密度 / 阈值 / 引擎 7 / 技能 / 增长形态 15 / UNSET。

复跑：python3 scripts/washer_ratio_upgrade.py
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/washer_ratio_upgrade"; OUT.mkdir(parents=True, exist_ok=True)
MESH = ROOT / "runs/washer_biconical_v2"; MESH.mkdir(parents=True, exist_ok=True)
PROFILE = ROOT / "projects/bodhi-water-washer/ratio_profile"
SPEC2 = ROOT / "specs/washer_biconical_v2_truth.json"

M = json.loads((ROOT / "runs/washer_ratio_truth/measurements.json").read_text(encoding="utf-8"))
OLD = json.loads((ROOT / "specs/washer_biconical_truth.json").read_text(encoding="utf-8"))
D3 = json.loads((ROOT / "runs/washer_3d_data.json").read_text(encoding="utf-8"))
LD = json.loads((ROOT / "runs/line_density_design/experiments.json").read_text(encoding="utf-8"))
SPECTRUM = LD["spectrum"]

truth = M["measurements"]["C_orthographic"]["height_over_equator"]
H_new = M["solution"]["H_new"]
scale = M["solution"]["z_scale"]
sec_old = OLD["sections"]
D = 2*max(q[1] for q in sec_old)

# ---------- S1 新 spec：只竖向缩放 z，r 全部不动 ----------
sec2 = [[round(q[0]*scale, 4), q[1], q[2]] for q in sec_old]
S2 = dict(OLD)
S2["name"] = "舍利子空相水洗（双锥菱形 · 长高比真源校正 · step-34 v2）"
S2["sections"] = sec2
S2["form_truth"] = "step-34：双锥菱形回转体；整体 H/D 由有效正投影真源 0.6049 校正（旧版 0.7143 沿用名义标注，偏高 18.09%）"
S2["geometry_scale"] = {
    "H": H_new, "D": D, "H_over_D": truth, "equator_z": sec2[4][0],
    "equator_frac_from_bottom": round(sec2[4][0]/H_new, 4),
    "source": "runs/washer_form_truth/measurements.json · front_view.height_over_equator（有效正投影真源）",
    "status": "概念级几何尺度；H 由像素比导出，不是名義標註 250",
}
S2["nominal_scale"] = dict(OLD["nominal_scale"])
S2["nominal_scale"]["status"] = (
    "名義標註聲明，非工程尺寸、非 v2 幾何 H；"
    "標註 250/350=0.7143 與有效真源 0.6049 衝突，本輪已按像素校正 H 到 211.715；"
    "足徑 188.754 與標註 200 不自洽仍只登記；UNSET 未填")
S2["derived_from"] = "runs/washer_ratio_truth/measurements.json（A/B 形制旁证 + C 有效正投影读数）"
S2["inherited"] = (
    "沿用 step-31 spec 的全部 r 值、wall/wall_bottom/edge_steps/corner_steps/rotational_segments=32、"
    "8 断面、symmetry=rotational；只把 z 按 0.84686 竖向缩放，保持口/腰 0.6279、足/腰 0.5393、"
    "赤道 0.523·H 与 D=350 不变。旧 spec 降历史旁证，不删不改名。")
S2["supersedes"] = "specs/washer_biconical_truth.json（step-31，降历史旁证）"
SPEC2.write_text(json.dumps(S2, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- S2 调通用通道重出网格 ----------
r = subprocess.run([sys.executable, "scripts/asset_to_mesh_pipeline.py",
                    "specs/washer_biconical_v2_truth.json", "runs/washer_biconical_v2"],
                   cwd=ROOT, capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-800:]
MAN = json.loads((MESH / "manifest.json").read_text(encoding="utf-8"))

# ---------- S3 从新 obj 实测导出 3D 数据（与 build_washer_3d.py 同口径） ----------
lines = (MESH / "mesh.obj").read_text(encoding="utf-8").splitlines()
V = np.array([[float(x) for x in l.split()[1:4]] for l in lines if l.startswith("v ")])
verts = np.unique(np.round(V, 4), axis=0)
idx = {tuple(np.round(v, 4)): i for i, v in enumerate(verts)}
faces = []
for l in lines:
    if l.startswith("f "):
        try: faces.append([idx[tuple(np.round(V[int(t.split("/")[0])-1], 4))] for t in l.split()[1:4]])
        except (KeyError, ValueError): pass
zs = np.unique(np.round(verts[:,2], 3))
rings = []
for z in zs:
    q = verts[np.abs(verts[:,2]-z) < 1e-3]
    rr = np.sqrt(q[:,0]**2 + q[:,1]**2)
    for rv in np.unique(np.round(rr, 1)):
        sel = q[np.abs(rr-rv) < 0.05]
        sel = sel[np.argsort(np.arctan2(sel[:,1], sel[:,0]))]
        rings.append({"z": float(z), "r": float(np.mean(rr[np.abs(rr-rv)<0.05])),
                      "pts": [[round(float(p[0]),4),round(float(p[1]),4),round(float(p[2]),4)] for p in sel]})
rings.sort(key=lambda x:(x["z"],x["r"]))
assert len(verts)==512 and len(faces)==1024 and len(rings)==16
assert all(len(x["pts"])==32 for x in rings)

DATA = dict(D3)
DATA["name"] = "舍利子空相水洗 · 長高比真源校正 v2（0.6049）"
DATA["step"] = "step-34（承接 step-31 形制 / step-33 量綱面板 / R49 真源仲裁 / G-68 長高比校正）"
DATA["spec"] = S2
DATA["ratio_truth"] = M
DATA["spectrum"] = {n:{"ripple":SPECTRUM[str(n)]["azimuth_ripple"],
                       "analytic":SPECTRUM[str(n)]["analytic_1_minus_cos"],
                       "turn":SPECTRUM[str(n)]["turn_angle_deg"]}
                    for n in [6,8,12,16,24,32,48]}
DATA["mesh"] = {"vertices":len(verts), "faces":len(faces), "rings":len(rings),
                "segments_per_ring":32, "z_levels":len(zs), "angles_deg":360/32,
                "form":"biconical_rotational", "max_radius":sec2[4][1],
                "equator_z":sec2[4][0], "height":H_new,
                "H_over_D":truth, "H_over_D_old":M["current_geometry"]["H_over_D"]}
DATA["vertices"] = [[round(float(x),4) for x in v] for v in verts]
DATA["rings"] = rings
DATA["faces"] = faces
DATA["source"] = "runs/washer_biconical_v2/mesh.obj（只讀導出）"
(ROOT / "runs/washer_3d_v2_data.json").write_text(json.dumps(DATA, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- S4 v2 量纲台账（旧台账不改，新增长高比节点） ----------
P = json.loads((PROFILE / "washer_ratio_profile.json").read_text(encoding="utf-8"))
V2 = {
    "version": "step-34", "name": "水洗長高比量綱台賬 v2（幾何修正後）",
    "upgrade_of": "projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json（step-33，舊台賬一字未改）",
    "kind": "長高比口徑顯式分層：名義標註 / 有效正投影真源 / 軸測旁證 / 幾何尺度",
    "nodes": [
        {"id":"V01","value":0.5664,"kind":"axonometric_view_ratio",
         "source":"runs/washer_ratio_truth/measurements.json","field":"measurements.A_axon_wire.view_height_over_width",
         "measure":"圖34 軸測線框 550/971 px（含俯角與口面展開），形制旁證"},
        {"id":"V02","value":0.6494,"kind":"product_view_ratio",
         "source":"runs/washer_ratio_truth/measurements.json","field":"measurements.B_render_product.view_height_over_width",
         "measure":"圖35 渲染實物 850/1309 px（含俯角、口面橢圓與接地陰影），形制旁證"},
        {"id":"V03","value":truth,"kind":"orthographic_h_over_d",
         "source":"runs/washer_form_truth/measurements.json","field":"front_view.height_over_equator",
         "measure":"369/610 px，有效真源正投影讀數，出複刻數值"},
        {"id":"V04","value":0.7143,"kind":"nominal_ratio",
         "source":"runs/washer_form_truth/measurements.json","field":"label_vs_pixel_conflicts[0].label",
         "measure":"名義標註 250/350；舊幾何誤用此值，已校正"},
        {"id":"V05","value":H_new,"kind":"length_mm",
         "source":"specs/washer_biconical_v2_truth.json","field":"geometry_scale.H",
         "measure":"0.6049×350，v2 幾何總高（概念 mm）"},
        {"id":"V06","value":D,"kind":"length_mm",
         "source":"specs/washer_biconical_v2_truth.json","field":"geometry_scale.D",
         "measure":"最大外徑 350，俯視口徑基準，凍結不變"},
        {"id":"V07","value":round(0.7143-truth,4),"kind":"dimensionless",
         "source":"runs/washer_ratio_truth/measurements.json","field":"gap.current_minus_truth",
         "measure":"舊幾何偏高量 0.1094（相對 18.09%）"},
        {"id":"V08","value":scale,"kind":"dimensionless",
         "source":"runs/washer_ratio_truth/measurements.json","field":"solution.z_scale",
         "measure":"z 斷面豎向縮放係數，r 全部不動"},
    ],
    "rules": [
        "四類長高比口徑不可互判：名義標註 / 有效正投影 / 軸測旁證 / 幾何尺度（R55 量綱紀律）",
        "只登記的標註↔像素衝突必須聲明在哪層產物生效：本輪 V04 明確不生效於 v2 幾何，V03 生效",
        "軸測與產品視角圖只作形制旁證，不出正投影複刻數值（step-14 紀律）",
        "不取平均、不靜默混用：三份讀數 0.5664 / 0.6494 / 0.6049 並列登記",
        "整體尺度類比值須進幾何門驗收項（本輪新門）",
    ],
    "dispatch_closed": "G-68 長高比校正",
    "honesty": "H_new 為概念口徑設計值，非工程尺寸；軸測/產品視角讀數彼此不自洽仍只登記；"
               "舊 spec 與舊網格降歷史旁證、不刪不改名；UNSET 未填；概念級非工程圖紙",
}
(PROFILE / "washer_ratio_v2.json").write_text(json.dumps(V2, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- S5 升级记录 ----------
UP = {
    "version":"step-34", "name":"水洗長高比升級（幾何修正輪）",
    "user_directive":"長高比也不對，深入思考後升級",
    "mode":"幾何修正輪：舊檔降歷史旁證不刪不改名，新建 v2 幾何/展示/台賬/門",
    "three_questions":{
        "ledger":"G-68 / 本輪長高比糾正；R19 家族（文字↔幾何）整體尺度漏網；R55 量綱錯配近親",
        "base":"step-31 四真源組的渲染三視正視圖（0.6049）；用戶本輪重申 A、新增 B 皆作形制旁證",
        "invariants":["真源圖","舊 spec / 舊網格 / 舊 3D 頁（降旁證不刪不改名）","D=350",
                      "口/腰 0.6279","足/腰 0.5393","赤道 0.523·H","8 斷面","32 段",
                      "wall/wall_bottom","線密度譜系","既有閾值","引擎 7","技能不增","增長形態 15","UNSET 未填"]},
    "readings":{"A_axon_wire":0.5664,"B_render_product":0.6494,"C_orthographic":truth,
                "nominal_label":0.7143,"old_geometry":0.7143,"v2_geometry":truth},
    "gap":{"absolute":0.1094,"relative_pct":18.09,"direction":"舊幾何偏高"},
    "solution":{"keep":"D=350 + 三個形制比 + 赤道位置比 + 8 斷面 + 32 段 + 壁參數",
                "change":"H 250 → %.4f；z 全部 × %.6f；r 一項未動"%(H_new,scale),
                "H_new":H_new,"z_scale":scale},
    "cognition":M["cognition"],
    "self_audit":{
        "name":"审核脚本自身的判据定义修正（R63 经验第五次）",
        "items":[
            {"where":"washer_ratio_gate R-3","type":"简繁字符串口径",
             "detail":"查繁体「不出正投影復刻數值」而 measurements.role 写简体「复刻数值」",
             "fix":"简繁兼容检查，未改任何被审产物"},
            {"where":"washer_ratio_gate R-14","type":"简繁字符串口径",
             "detail":"查简体「不删不改名」而 upgrade.mode 写繁体「不刪不改名」",
             "fix":"简繁兼容检查；固定基准 diff 本身 forbidden=[]"},
            {"where":"washer_ratio_gate R-19","type":"简繁字符串口径",
             "detail":"查繁体「整體 H」而 cognition.finding 写简体「整体 H」",
             "fix":"简繁兼容检查，并改查 self_audit 结构化字段"},
            {"where":"washer_ratio_measure B 检测","type":"检测对象定义",
             "detail":"初版用 gy 行和取上下界，把口沿下缘当上缘（top=352）；"
                      "且左右梯度搜索窗口把铭牌带算入，宽度偏小",
             "fix":"改 grabCut 主连通域 bbox，铭牌自然分离为次连通域；"
                   "A 图加 x>200 下界排除左缘噪声（equator 645→734）"},
        ],
        "conclusion":"4 处均为判据/检测对象定义修正，与 P5/R63/R67 同族；"
                     "产物几何、读数、阈值、判据数一项未动；没有一次靠放宽过关",
    },
    "new_assets":["specs/washer_biconical_v2_truth.json","runs/washer_biconical_v2/",
                  "runs/washer_3d_v2_data.json","projects/bodhi-water-washer/ratio_profile/washer_ratio_v2.json"],
    "mesh":MAN,
    "honesty":"舊版 H=250 沿用名義標註，本輪按有效正投影真源校正；"
              "軸測/產品視角讀數含俯角與陰影、彼此不自洽，只作形制旁證；"
              "v2 仍為概念級網格、非 NURBS/工程殼體；UNSET 未填；"
              "引擎 7、技能不增、增長形態 15",
}
(OUT / "upgrade.json").write_text(json.dumps(UP, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"spec":str(SPEC2),"mesh_triangles":MAN["triangles"],
                  "rotational_applicable":MAN["rotational_invariance"]["applicable"],
                  "H_new":H_new,"H_over_D":truth,"old_H_over_D":0.7143,
                  "vertices":len(verts),"faces":len(faces),"rings":len(rings),
                  "v2_nodes":len(V2["nodes"])},ensure_ascii=False,indent=1))
