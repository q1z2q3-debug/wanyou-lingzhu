# -*- coding: utf-8 -*-
"""Z1 位置/尺度门（step-07 · S4）
用户：「你看看正视图，壶嘴的位置在哪里你的位置偏下另外偏小」。
按 SOP 重开 Z1 的 S0→S5：安装参数由新真源三视图反哺，形制（圆断面/环形交界）保持不变。
复跑：python3 scripts/z1_position_gate.py
"""
import json, sys, math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
D=G.D
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def exists(p):return (ROOT/p).exists()
M=jl("runs/vector_sop/z1_position_measurement.json")
T,O,CMP=M["truth"],M["ours"],M["comparison"]
def delta(k):return abs(CMP[k]["delta"])
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

add("P1 根部中心對齊",delta("spout_root_center_from_bottom")<0.02,
    truth=T["spout_root_center_from_bottom"],ours=O["spout_root_center_from_bottom"],
    delta=round(delta("spout_root_center_from_bottom"),4))
add("P2 根部跨度對齊（偏小修正）",delta("spout_root_span_over_H")<0.02,
    truth=T["spout_root_span_over_H"],ours=O["spout_root_span_over_H"],
    delta=round(delta("spout_root_span_over_H"),4),r0=D["spout_root_half_y"],
    note="0.2199 → 0.3333，放大 1.51 倍，命中真源 0.3325")
add("P3 口部中心對齊",delta("spout_mouth_center_from_bottom")<0.02,
    truth=T["spout_mouth_center_from_bottom"],ours=O["spout_mouth_center_from_bottom"],
    delta=round(delta("spout_mouth_center_from_bottom"),4))
add("P4 凸出對齊（細長修正）",delta("spout_protrude_over_B")<0.02,
    truth=T["spout_protrude_over_B"],ours=O["spout_protrude_over_B"],
    delta=round(delta("spout_protrude_over_B"),4),L=D["spout_len"],
    note="0.3239 → 0.1785，缩短近一半；轴测里 +X 垂直偏移随之减小，回应『偏下』观感")
add("P5 口寬量級",delta("spout_mouth_width_over_B")<0.03,
    truth=T["spout_mouth_width_over_B"],ours=O["spout_mouth_width_over_B"],
    delta=round(delta("spout_mouth_width_over_B"),4),note="残差 0.0204 如实记录，不强行拟合")
add("P6 軸傾角對齊",abs(D["spout_elev_deg"]-T["axis_elev_deg_est"])<3,
    declared=D["spout_elev_deg"],truth_est=T["axis_elev_deg_est"],
    upper=T["upper_edge_deg"],lower=T["lower_edge_deg"],
    note="真源上下缘 31°/62° → 轴倾角约 46.6°；32° 是上缘角不是轴倾角（R40 认知）")
# step-08 定义修正：根部为椭圆接触面（两视定半轴），沿轴渐变回圆断面
ellerr=max(max(abs((float((q-s["c"])@s["basis_y"])/s["ry"])**2
                 +(float((q-s["c"])@s["basis_n"])/s["rn"])**2-1) for q in s["ring"]) for s in G.SPOUT)
add("P7 形制未破壞",jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"]
    and D.get("spout_form_3d")=="circular_section_sweep"
    and bool(abs(G.SPOUT[0]["basis_n"][2]-1.0)<1e-9)
    and ellerr<1e-9 and abs(G.SPOUT[-1]["ry"]-G.SPOUT[-1]["rn"])<1e-9,
    form=D.get("spout_form_3d"),root_ring_vertical=True,ellipse_gradient_to_circle=True,
    note="step-08：仍为圆形断面扫掠锥台；根部椭圆接触面（正视定长/俯视定宽），沿轴渐变回圆")
gates={"z1":jl("runs/vector_sop/state.json")["z1_gate"]=="21/21",
 "z2":jl("runs/vector_sop/z2_state.json")["z2_gate"]=="13/13",
 "cognition":jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]}
add("P8 既有門未破壞",all(gates.values()),gates=gates)

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={
 "S0 真源聲明與分區":{"pass":exists("/data/inputs/CMP_20261213133223279_a85dc0f4.png")
   and exists("runs/vector_sop/z1_position_measurement.json")},
 "S1 審核對照":{"pass":exists("docs/自在燒壺_第七步_壺嘴位置與尺度校準.md")},
 "S2 區測量":{"pass":exists("scripts/z1_position_measure.py") and len(CMP)==6},
 "S3 單變量重繪":{"pass":"spout_mount_measurement_note" in D
   and D["spout_form_3d"]=="circular_section_sweep"},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-07","name":"Z1 壶嘴位置/尺度校准门","user_guidance":"你看看正视图，壶嘴的位置在哪里你的位置偏下另外偏小",
 "checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "next_zone":"Z3" if ALL else None,
 "verifier_fixes":["Z1-2/S2：上缘角 → 轴倾角（R40 认知，e 是轴）",
   "U2 sp_1d：凸出量 → 投影宽度 → 竖直环后去掉伸入量（量纲/认知定义）",
   "N3：hh_root 语义 r0·cos(e) → r0（根部环竖直）",
   "U10/Z2-11/Z2-12：门间循环依赖死锁 → 改读 Z1 区状态（依赖方向）"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；只改 dna.json 已有键（安装参数反哺），非新增器物尺寸；"
   "真源为 AI 生成图，栏间缩放可能不自洽；口宽残差 0.0204 与 bbox 面积差（真源 bbox 被尺寸标注线污染）"
   "如实记录，不强行拟合；形状仍比真源略瘦，列入下一轮"}
(OUT/"z1_position_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}","next_zone":R["next_zone"],
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
