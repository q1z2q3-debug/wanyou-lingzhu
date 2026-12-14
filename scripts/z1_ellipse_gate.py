# -*- coding: utf-8 -*-
"""Z1 椭圆接触面门（step-08 · S4）
用户：「壶嘴接触壶体的面应该是椭圆，正视图可以确定椭圆的长，
俯视图可以确定椭圆的宽。同样结合正视图和俯视图能够定接触面椭圆的位置」。
按 SOP 重开 Z1：三审核面 E1(正视定长) / E2(俯视定宽) / E3(两视合定位置)。
门间依赖遵守 R41（只读无回指的下游状态）。
复跑：python3 scripts/z1_ellipse_gate.py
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
M=jl("runs/vector_sop/z1_ellipse_measurement.json")
E1,E2,E3=M["aspects"]["E1_正視定長"],M["aspects"]["E2_俯視定寬"],M["aspects"]["E3_兩視合定位置"]
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
s0=G.SPOUT[0];s1=G.SPOUT[-1]

add("Q1 長由正視圖定",abs(s0["rn"]-E1["half_long_concept_mm"])<0.1
    and abs(s0["rn"]-D["spout_root_half_h"])<1e-9,
    truth=E1["half_long_concept_mm"],ours=round(float(s0["rn"]),3),
    err=round(abs(float(s0["rn"])-E1["half_long_concept_mm"]),4),
    truth_px=E1["ellipse_long_px"],note="正视根部弧 127px / 382px·H0/2 → Z 半轴")
add("Q2 寬由俯視圖定",abs(s0["ry"]-E2["half_short_concept_mm"])<0.1
    and abs(s0["ry"]-D["spout_root_half_y"])<1e-9,
    truth=E2["half_short_concept_mm"],ours=round(float(s0["ry"]),3),
    err=round(abs(float(s0["ry"])-E2["half_short_concept_mm"]),4),
    truth_px=E2["ellipse_short_px"],note="俯视接触面 108px / 486px·B/2 → Y 半轴")
ratio=s0["ry"]/s0["rn"]
add("Q3 長寬不等（確為橢圓非圓）",ratio<0.95 and abs(ratio-E2["axis_ratio_concept"])<0.01,
    ours=round(float(ratio),4),truth=E2["axis_ratio_concept"],
    truth_px_ratio=E2["axis_ratio_px"],
    note="概念口径 0.7427、像素口径 0.8504；两视栏间缩放不自洽，按各自归一（诚实边界）")
ctr=E3["center_concept_mm"]
add("Q4 位置由兩視合定",abs(s0["c"][0]-ctr["x"])<0.01
    and abs(s0["c"][1]-0)<0.01 and abs(s0["c"][2]-ctr["z"])<0.1,
    ours=[round(float(v),3) for v in s0["c"]],truth=ctr,
    y_offset_recorded=E3["top_gives"]["y_offset_concept_mm"],
    note="正视定 (x,z)、俯视定 y；俯视 +1.235mm 偏移属 AI 图误差，按对称取 y=0 并如实记录")
add("Q5 橢圓位於 +X 肩棱面（YZ 平面）",bool(abs(s0["basis_n"][2]-1.0)<1e-9)
    and abs(s0["c"][0]-D["body_half_w"])<1e-9,
    basis_n=[round(float(v),4) for v in s0["basis_n"]],
    note="椭圆平面法向 = +X（basis_n=Z 表示环平面为 YZ），与削角八棱身直棱面共面")
add("Q6 沿軸漸變回圓斷面",abs(s1["ry"]-s1["rn"])<1e-9
    and all(abs(x["ry"]-x["rn"])>0 for x in G.SPOUT[:-1])
    and "gradient_to_circle" in jl("runs/wireframe/prajna_step02.json")["geometry_extra"]["junction_ellipse"],
    root_ratio=round(float(ratio),4),tip_ratio=1.0,
    note="接触面是椭圆，壶嘴本体仍是圆形断面（R40）；两半轴沿轴收敛到相等")
# 三视同源：同一几何 + 同一 proj；侧视消失是遮挡
views=["front","top","iso"]
ln={v:len(G.spout_lines(G.VIEWS[v],1,(0,0),view=v)) for v in views}
add("Q7 三視同一三維源",all(ln[v]>=8 for v in views)
    and G.spout_lines(G.VIEWS["side"],1,(0,0),view="side")==[]
    and jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
    visible_counts=ln,side_lines=0,
    note="椭圆的长/宽/位置都定义在同一三维几何上，正视与俯视各看到一个半轴，不是两张各自画的图")
gates={"z1":jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
 "z2":jl("runs/vector_sop/z2_state.json")["all_pass"],
 "cognition":jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"],
 "position":jl("runs/vector_sop/z1_position_state.json")["all_pass"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]}
add("Q8 既有門未破壞（無回指）",all(gates.values()),gates=gates)

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={
 "S0 真源聲明與分區":{"pass":exists("/data/inputs/CMP_20261213133223279_a85dc0f4.png")
   and exists("runs/vector_sop/z1_ellipse_measurement.json") and "junction_ellipse_note" in D},
 "S1 審核對照":{"pass":exists("docs/自在燒壺_第八步_橢圓接觸面兩視合定.md")},
 "S2 區測量":{"pass":exists("scripts/z1_ellipse_measure.py") and len(M["aspects"])==3},
 "S3 單變量重繪":{"pass":D.get("spout_form_3d")=="circular_section_sweep"
   and abs(s0["ry"]-s0["rn"])>3},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-08","name":"Z1 椭圆接触面门 · 正视定长 / 俯视定宽 / 两视合定位置",
 "user_guidance":M["user_guidance"],"checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "next_zone":"Z3" if ALL else None,
 "verifier_fixes":["认知门 N1：所有断面真圆 → 根部椭圆 + 沿轴渐变回圆",
   "认知门 N2：领圈改椭圆两半轴；二次修正误取单条经线起点 → 整圈 24 点取投影极值",
   "认知门 N3 / 位置门 P7：hh≈hy·cos(e) → 两视分别独立定半轴（阈值未放宽）"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；只改 dna.json 已有键（两半轴语义由两视定），"
   "非新增器物尺寸；真源为 AI 生成图，正/俯视栏间缩放不自洽（3.54 vs 4.05 px/mm），"
   "长宽按各自口径归一；俯视中心 +1.235mm 偏移按对称设计取 0 并如实记录；"
   "椭圆为理想曲面交线示意，非 NURBS/布尔精确求交"}
(OUT/"z1_ellipse_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}","next_zone":R["next_zone"],
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
