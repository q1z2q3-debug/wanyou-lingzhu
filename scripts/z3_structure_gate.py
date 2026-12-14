# -*- coding: utf-8 -*-
"""Z3 壶身结构确定门（step-09 · S0/S1/S2 收口）
用户：「先把壶身的结构确定」→ 按 SOP 本轮**只确定结构，不重绘**：
S0 真源声明与分区 → S1 审核对照（偏差清单）→ S2 真源测量（三审核面）→ 本门收口。
S3 单变量重绘**未启动**，下一轮从 S3 起步，不继承本轮的通过状态。
门间依赖守 R41（只读无回指下游状态）。
复跑：python3 scripts/z3_structure_gate.py
"""
import json, sys, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def exists(p):return (ROOT/p).exists()
D=jl("projects/prajna-handle-teapot/model/dna.json")
M=jl("runs/vector_sop/z3_body_measurement.json")
B1,B2,B3=[M["aspects"][k] for k in ["B1_平面輪廓","B2_高度分層","B3_三視同源與分件錨點"]]
B=2*D["body_half_w"];H0=D["body_height"]
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

# 偏差清单：每条必须带 measure（SOP 铁律「不许写不太像」）
V=[
 {"id":"V1","item":"肩段高度占比","truth":B2["shoulder_height_over_H"],
  "ours":round((H0-D["shoulder_z"])/H0,4),
  "measure":"(410-317)/381 vs (108-96)/108"},
 {"id":"V2","item":"肩部收窄（盖宽/身宽）","truth":B2["cap_over_body_width"],
  "ours":round(1-D["shoulder_taper_ratio"],4),
  "measure":"252/487 vs 1-shoulder_taper_ratio(0.10)"},
 {"id":"V3","item":"顶点圆角是否实现","truth":B1["corner_round_est_px"]/B1["width_px"]*B,
  "ours":0.0,
  "measure":"corner_round/corner_steps 在 chamfer_outline 中未被使用（声明即须使用，R27 家族）"},
 {"id":"V4","item":"削角量 ch","truth":B1["chamfer_over_B_px"]*B,
  "ours":D["chamfer"],"measure":"run/B=0.1656·B vs chamfer=16"},
 {"id":"V5","item":"腹部微鼓","truth":B2["straight_wall_bulge_est"],
  "ours":0.038,"measure":"直壁外棱逐行采样 vs fullness_bulge"},
 {"id":"V6","item":"肩段棱线语言","truth":B2["shoulder_slope"]["dx_per_dy"],
  "ours":"uniform_scale","measure":"真源肩段内棱为独立斜线（dx/dy≈-1.20）；我方整圈统一缩放"},
 {"id":"V7","item":"盖座/珠钮半径","truth":[round(r/B1["width_px"]*B,2) for r in [26.5,138.0,151.5]],
  "ours":[D["knob_r"],D["lid_seat_r"]],"measure":"俯视同心圆半径归一 vs knob_r/lid_seat_r"},
 {"id":"V8","item":"三栏缩放自洽性","truth":[487,417,465],"ours":1.0,
  "measure":"正视/侧视/俯视 B 之比 0.8563 / 0.955（AI 图栏间误差，按各自归一）"}]
add("T1 偏差清單每條可測",len(V)==8 and all("measure" in v and "truth" in v and "ours" in v for v in V),
    count=len(V),ids=[v["id"] for v in V])
add("T2 平面輪廓錨點齊",len(B1["top_view_outer_bbox"])==4 and B1["top_straight_edge_x"]
    and B1["chamfer_over_B_px"] and B1["corner_round_est_px"] and B1["chamfer_slope"],
    bbox=B1["top_view_outer_bbox"],chamfer_over_B=B1["chamfer_over_B_px"],
    corner_round_mm=round(B1["corner_round_est_px"]/B1["width_px"]*B,2))
add("T3 高度分層錨點齊",B2["cap_line_x"] and B2["shoulder_height_over_H"]>0.2
    and B2["straight_wall_height_over_H"]>0.7 and B2["cap_over_body_width"]<0.6,
    shoulder_over_H=B2["shoulder_height_over_H"],straight_over_H=B2["straight_wall_height_over_H"],
    cap_over_body=B2["cap_over_body_width"],
    shoulder_deg=B2["shoulder_slope"]["deg_from_horizontal"])
add("T4 三視同源錨點齊",B3["side_cap_line_x"] and B3["side_inner_edge_x"]
    and B3["front_vs_side_width_ratio"] and len(B3["top_concentric_radii_h_v"])==2
    and len(B3["component_anchors"])==4,
    front_vs_side=B3["front_vs_side_width_ratio"],
    anchors=list(B3["component_anchors"].keys()))
add("T5 結構判定與 R40/R42 一致",jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"]
    and jl("runs/vector_sop/z1_ellipse_state.json")["all_pass"]
    and "同一" in B3["same_3d_source"],
    note="三视为同一三维壶身的不同投影面；平面轮廓由俯视定、高度分层由正视定（R42 反向用法）")
# step-10 阶段推进定义修正：本门是 step-09 的 S0/S1/S2 收口，
# T6 原断言「S3 未启动」是**当时状态**；S3 已交接后改为「结构判定已交接给 S3」。
add("T6 結構判定已交接 S3",exists("docs/自在燒壺_第九步_壺身結構確定.md")
    and exists("docs/自在燒壺_第十步_壺身單變量重繪.md")
    and D.get("spout_root_half_y")==13.333 and D.get("spout_root_half_h")==17.953
    and "z3_structure_note" in D and "S3" in D["z3_structure_note"],
    phase="step-09 快照（当时零重绘）→ step-10 S3 已交接",
    note="判据数/阈值未变；只读 dna/文档等无回指证据，不读 Z3 区门状态（R41 无环）")
gates={"z1":jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
 "z2":jl("runs/vector_sop/z2_state.json")["all_pass"],
 "cognition":jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"],
 "position":jl("runs/vector_sop/z1_position_state.json")["all_pass"],
 "ellipse":jl("runs/vector_sop/z1_ellipse_state.json")["all_pass"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]}
add("T7 既有門未破壞（無回指）",all(gates.values()),gates=gates)
add("T8 證據可跑",exists("scripts/z3_body_measure.py")
    and exists("runs/vector_sop/z3_body_measurement.json")
    and exists("scripts/z3_structure_gate.py"),
    evidence=["scripts/z3_body_measure.py","runs/vector_sop/z3_body_measurement.json",
              "docs/自在燒壺_第九步_壺身結構確定.md"])

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={"S0 真源聲明與分區":{"pass":exists("/data/inputs/CMP_20261213133223279_a85dc0f4.png")
    and len(M["aspects"])==3},
 "S1 審核對照":{"pass":len(V)==8 and C["T1 偏差清單每條可測"]["pass"]},
 "S2 區測量":{"pass":exists("scripts/z3_body_measure.py") and exists("runs/vector_sop/crops_z3body/正視_壺身.png")},
 "S3 單變量重繪":{"pass":False,"status":"pending","note":"用户要求『先确定结构』，本轮不重绘"},
 "S4 區審核門":{"pass":False,"status":"pending","checks":"待 S3 后由 z3_zone_gate 执行"},
 "S5 回灌":{"pass":False,"status":"pending"}}
R={"version":"step-09","name":"Z3 壶身结构确定门（S0/S1/S2 收口，S3 待命）",
 "user_guidance":M["user_guidance"],
 "structure_spec":{
  "平面輪廓":"削角矩形 + 顶点圆角（4 直边面 + 4 斜棱面 + 8 圆角）；俯视 bbox 465×486px；中心 (729,1154)",
  "高度分層":"直壁八棱柱 0.7559·H + 斜收肩四棱台 0.2441·H + 盖座/珠钮",
  "肩斜稜面":"dx/dy≈-1.20（约 40° 从水平）；盖沿宽/身宽=0.5175",
  "內稜":"正視 166.5 / 527；側視 907.5 / 1265",
  "同心圓":"俯视珠钮≈6.84mm、盖圈≈35.6/39.1mm（归一 B=120）",
  "分件錨點":B3["component_anchors"],
  "歸一基準":{"B_concept_mm":B,"H0_concept_mm":H0}},
 "deviations":V,"checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"phase":"S3_handed_over","current_zone":"Z3","next_step":"Z4（由 z3_zone_state.json 承接）",
 "verifier_fix":"step-10：T6 由『S3 未启动』改为『结构判定已交接 S3』（阶段推进的状态断言更新）；"
   "二次修正：初版读 Z3 区门 all_pass 与 Z3-10 构成循环依赖 → 改读 dna/文档等无回指证据（R41）；判据数/阈值未变",
 "verifier_fixes":["B1 外轮廓初版全窗极值把提梁横带/嘴部/水印算入 → 改四条直边最长连续段",
   "B2 盖沿初版叠 7 行求和被珠钮/挂耳切断 → 改单行最长连续段 [251,503]",
   "B2 肩斜线初版拟合到挂耳外缘（近水平）→ 改逐行取外轮廓最右墨点拟合 x(y)",
   "B3 侧视盖沿被提梁竖杆切成两段 → 合并两段取左右极值 [972,1201]"],
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；不写回参数、不重绘；"
   "真源为 AI 生成图，三栏像素缩放不自洽（正视 487 / 侧视 417 / 俯视 465），按各自 B/H 归一；"
   "圆角半径、斜角为像素估计，非工程测量；椭圆接触面/圆形断面等 Z1 结论本轮不动；"
   "UNSET 未填；概念级线框非工程图纸"}
(OUT/"z3_structure_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}","phase":R["phase"],
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
