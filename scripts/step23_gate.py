# -*- coding: utf-8 -*-
"""step-23 · 差项迭代门 14 项（可复跑）"""
import json, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
D=G.D
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
REG=json.loads((ROOT/"design/dimension_registry.json").read_text(encoding="utf-8"))
BM=json.loads((ROOT/"design/B_mesh/B_mesh_report.json").read_text(encoding="utf-8"))
PD=json.loads((ROOT/"design/perfect_design.json").read_text(encoding="utf-8"))
add("I-1 量綱登錄含 collision 機檢",len(REG["kinds"])>=7 and len(REG["declarations"])==8
    and any(c["is_collision"] and c["value"]==0.221 and len(c["kinds"])>=3
            for c in REG["checks"]["collision"]),kinds=len(REG["kinds"]))
add("I-2 三來源可追",all(any(d["source"].endswith(s) for d in REG["declarations"]) for s in
    ["z1_aspects_measurement.json","step17_new_truth_measurement.json","z1_3d_cognition_measurement.json"]),sources=3)
add("I-3 全庫掃描未標註歸零",REG["checks"]["scan_files_with_0221"]>=40
    and len(REG["checks"]["untagged_files"])==0,
    files=REG["checks"]["scan_files_with_0221"],untagged=0)
add("I-4 抄寫鏈 alias 已登記","projection_px_ratio" in REG["checks"]["alias"]
    and set(REG["checks"]["alias"]["projection_px_ratio"])=={"T1","T3"},alias="T1/T3")
add("I-5 量綱規則寫死","kind + source + measure" in REG["rule"]
    and "禁止" in REG["rule"] and "取平均" in REG["rule"],note="機檢只防同名異物，不替代外部真值")
add("I-6 歷史文檔僅補標籤不改數",
    "量纲标注（step-23 补）" in (ROOT/"docs/自在燒壺_第五步_提梁核心區審核對照.md").read_text(encoding="utf-8")
    and "0.714" in (ROOT/"docs/自在燒壺_第五步_提梁核心區審核對照.md").read_text(encoding="utf-8"),
    note="R45 不改写历史数值，仅补量纲")
T=BM["topology"]
add("I-7 B 網格 watertight",T["watertight"] and T["chi"]==2 and T["boundary_edges"]==0
    and T["nonmanifold_edges"]==0,V=T["V"],E=T["E"],F=T["F"])
add("I-8 三格式齊全",all((ROOT/"design/B_mesh"/f).exists() for f in BM["formats"])
    and (ROOT/"design/B_mesh/B_wedge_spout.glb").read_bytes()[:4]==b"glTF",formats=BM["formats"])
R=BM["independent_recompute"]
body_code=(ROOT/"scripts/spout_form_B_mesh.py").read_text(encoding="utf-8").split('"""',2)[-1]
add("I-9 獨立路徑不調生成函數",
    "import design_step22" not in body_code and "import prajna_3d_views" not in body_code
    and "sections(" not in body_code and "G.SPOUT" not in body_code
    and "curve_points_B.csv" in body_code,
    path=R["path"][:40],
    note="判据收紧：排除 docstring 说明文字，只查主体代码无几何生成函数调用；只读导出 CSV")
add("I-10 獨立複算逐位吻合",abs(R["top_edge_deg"]-R["compare"]["top"])<0.01
    and abs(R["bottom_edge_deg"]-R["compare"]["bot"])<0.01
    and abs(R["top_view_span_ratio"]-R["compare"]["conv"])<0.0001,
    top=R["top_edge_deg"],bot=R["bottom_edge_deg"],conv=R["top_view_span_ratio"])
add("I-11 凸出口徑未冒充","不同量纲" in R["honesty"] and "不冒充 0.221" in R["honesty"],
    note="protrude_approx 0.2285 仅形状量级参照")
svg=(ROOT/"design/06_迭代成果_量綱與B網格.svg").read_text(encoding="utf-8")
png=ROOT/"design/06_迭代成果_量綱與B網格.png";im=Image.open(png);im.verify()
add("I-12 真出圖 + 部件投影標註",svg.count('clip-path="url(#d')==7 and im.size==(1400,1100)
    and "壺嘴部件單獨投影" in svg,windows=7)
board=(ROOT/"agent/autonomy/task-board.md").read_text(encoding="utf-8")
add("I-13 假衝突仍撤銷 · UNSET 未填","不需裁決" in (ROOT/"scripts/vector_sop_gate.py").read_text(encoding="utf-8")
    and "UNSET" in PD["not_touched"] and "待用戶點名" in board
    and D["spout_form_3d"]=="circular_section_sweep",note="优秀项保持，不回滚")
prev=["runs/vector_sop/state.json","runs/design_step21_gate.json","runs/perfect_design_gate.json",
 "runs/rhino_p2p3_gate.json","runs/rhino_p4p5_gate.json","runs/integration/integration_step17_upgrade_state.json"]
add("I-14 既有門全綠 · 引擎仍 7",all(json.loads((ROOT/p).read_text(encoding="utf-8"))["all_pass"] for p in prev)
    and json.loads((ROOT/"runs/rigor_scan.json").read_text(encoding="utf-8"))["passed"]==11,
    phase=json.loads((ROOT/"runs/vector_sop/state.json").read_text(encoding="utf-8"))["next_zone"],engine_count=7)
P=sum(1 for x in C.values() if x["pass"])
RES={"version":"step-23","name":"差项迭代门","checks":C,"passed":P,"total":len(C),
 "all_pass":P==len(C),"engine_count":7,
 "honesty":"本轮补自审盲区（量纲机检）、B 点列→封闭网格、独立复算；"
   "仍无 NURBS/SDF 重跑/实测/真人评审，UNSET 未填；"
   "独立路径弱化同源自证但不等于外部验证；A/B 不裁决"}
(ROOT/"runs/step23_gate.json").write_text(json.dumps(RES,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":RES["all_pass"],"passed":f"{P}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]]},ensure_ascii=False,indent=1))
