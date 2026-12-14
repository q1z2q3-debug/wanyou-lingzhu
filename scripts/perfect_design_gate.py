# -*- coding: utf-8 -*-
"""step-22 · 完美设计门 14 项（可复跑）"""
import csv, json, math, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
import numpy as np
D=G.D
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
R=json.loads((ROOT/"design/perfect_design.json").read_text(encoding="utf-8"))
T=json.loads((ROOT/"design/design_truth.json").read_text(encoding="utf-8"))
A=R["forms"]["A"];B=R["forms"]["B"];TR=R["truth"];DC=R["dimension_clarification"]

add("P-1 量綱澄清三來源",len(DC["sources"])==3
    and DC["sources"][0]["kind"]=="俯视投影墨线跨度比"
    and DC["sources"][1]["kind"]=="正视凸出/身宽比"
    and DC["sources"][2]["kind"]=="抄写值",sources=3)
m=DC["sources"][0]["measure"]
add("P-2 0.221 真源為墨線跨度 95→21px","95" in m and "21" in m
    and abs(DC["sources"][0]["value"]-0.221)<1e-9
    and abs(DC["ours"]["value"]-0.6)<0.001,
    truth_span=m,ours_kind=DC["ours"]["kind"])
add("P-3 假衝突被推翻","假冲突" in DC["verdict"] and "不是几何错误" in DC["verdict"]
    and "不需裁決" in (ROOT/"scripts/vector_sop_gate.py").read_text(encoding="utf-8"),
    note="判据定义修正：verdict 用『不是几何错误』；旧结论『贴合 0.221 需破坏 R40 形制』已从文字层撤销")
g=(ROOT/"scripts/vector_sop_gate.py").read_text(encoding="utf-8")
add("P-4 判據與閾值未放寬",
    'add("Z1-18 俯視收斂方向",D["spout_tip_half_y"]<D["spout_root_half_y"]' in g
    and 'add("Z1-3 楔形收斂",ba>ta>0' in g
    and 'abs(axis_deg-D["spout_elev_deg"])<3' in g,
    note="只改文字层，21 项判据与 3° 阈值未动")
add("P-5 A 圓形斷面自洽",A["tip_circle"] and abs(A["top_edge_deg"]-31.8)<0.5
    and abs(A["bottom_edge_deg"]-58.1)<2.5 and abs(A["axis_deg"]-46)<0.6
    and abs(A["protrude_over_B"]-0.221)<0.001,
    top=A["top_edge_deg"],bot=A["bottom_edge_deg"],conv=A["top_view_converge"])
add("P-6 B 楔形斷面自洽",not B["tip_circle"] and abs(B["top_edge_deg"]-31.8)<0.5
    and abs(B["bottom_edge_deg"]-58.1)<2.5 and abs(B["axis_deg"]-46)<0.6
    and B["meridians"]==4,
    top=B["top_edge_deg"],bot=B["bottom_edge_deg"],conv=B["top_view_converge"])
add("P-7 B 俯視收斂精確命中 0.221",abs(B["top_view_converge"]-0.221)<0.0001
    and abs(B["protrude_over_B"]-0.221)<0.02,
    conv=B["top_view_converge"],prot=B["protrude_over_B"])
add("P-8 求解值可溯源",abs(R["solved"]["B_ry1"]-0.221*13.333)<0.001
    and 2<R["solved"]["B_rn1"]<12 and "单变量" in R["solved"]["solver"],
    ry1=R["solved"]["B_ry1"],rn1=R["solved"]["B_rn1"])
add("P-9 同安裝參數可切換",D["spout_len"]==30.9272 and D["spout_tip_z_bias"]==3.3178
    and D["spout_elev_deg"]==46 and R["engine"]["modes"]==["A_circular_sweep","B_wedge_faceted"]
    and "proj" in R["engine"]["shared"],modes=2)
svg=(ROOT/"design/05_完美設計_雙形制對照板.svg").read_text(encoding="utf-8")
png=ROOT/"design/05_完美設計_雙形制對照板.png"
im=Image.open(png);im.verify()
add("P-10 真出圖 SVG + PNG",svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    and im.size==(1400,1100) and png.stat().st_size>100000,
    bytes=png.stat().st_size,windows=svg.count('clip-path="url(#c'))
add("P-11 四窗口 + 收斂律曲線",svg.count('clip-path="url(#c')==4
    and "俯視投影收斂律" in svg and "A 0.600" in svg and "B 0.221" in svg
    and "量綱澄清（本輪突破）" in svg,windows=4)
with open(ROOT/"design/curve_points_B.csv",encoding="utf-8") as f:rows=list(csv.DictReader(f))
gr=set(r["group"] for r in rows)
add("P-12 B 可導入點列",len(rows)==104 and gr=={"B_wedge_section","B_wedge_meridian","B_wedge_lat"},
    rows=len(rows),groups=sorted(gr))
board=(ROOT/"agent/autonomy/task-board.md").read_text(encoding="utf-8")
add("P-13 不裁決 · UNSET 未填",D["spout_form_3d"]=="circular_section_sweep"
    and "待用戶點名" in board and "UNSET" in R["not_touched"]
    and "不裁决" in R["not_touched"]["TASK-093"],
    note="A/B 均合法，形制选择保留给用户")
prev=["runs/vector_sop/state.json","runs/design_step21_gate.json","runs/rhino_p2p3_gate.json",
 "runs/rhino_p4p5_gate.json","runs/integration/integration_step17_upgrade_state.json"]
add("P-14 既有門全綠 · 引擎仍 7",all(json.loads((ROOT/p).read_text(encoding="utf-8"))["all_pass"] for p in prev)
    and json.loads((ROOT/"runs/rigor_scan.json").read_text(encoding="utf-8"))["passed"]==11
    and R["not_touched"]["engine_count"]==7,
    phase=json.loads((ROOT/"runs/vector_sop/state.json").read_text(encoding="utf-8"))["next_zone"])
P=sum(1 for x in C.values() if x["pass"])
RES={"version":"step-22","name":"完美设计门","checks":C,"passed":P,"total":len(C),
 "all_pass":P==len(C),"engine_count":7,
 "honesty":"『完美设计』= 设计空间闭合（两形制可产出/切换/检验/导出），非字面 100% 工程复刻；"
   "真值侧 UNSET 仍待人类接入；B 分支为概念级矢量几何，SDF/工程壳体未重跑；"
   "A/B 形制不裁决（TASK-093 两分支皆合法）"}
(ROOT/"runs/perfect_design_gate.json").write_text(json.dumps(RES,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":RES["all_pass"],"passed":f"{P}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]]},ensure_ascii=False,indent=1))
