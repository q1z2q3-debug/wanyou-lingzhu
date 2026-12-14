# -*- coding: utf-8 -*-
"""Z1 三维认知门（step-06 · S4）
用户指导：交界处环形、壶嘴圆形断面；二维不同角度都是同一三维体的投影面。
按 SOP 重开 Z1 的 S1→S5：本门验证「三维本体形制」而非二维拟合。
复跑：python3 scripts/z1_3d_cognition_gate.py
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
M=jl("runs/vector_sop/z1_3d_cognition_measurement.json")
C1,C2,C3=M["aspects"]["C1_根部環形"],M["aspects"]["C2_壺嘴圓形斷面"],M["aspects"]["C3_三視同源投影"]
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

# N1 椭圆接触面 + 沿轴渐变回圆断面（step-08 用户指导）
# 每个断面在 (basis_y, basis_n) 度量下是椭圆 ((dy/ry)^2+(dn/rn)^2=1)；
# 根部 ry≠rn（长由正视、宽由俯视），末端 ry=rn（圆断面，R40）。
ell_err=0.0
for s in G.SPOUT:
    Y=s["basis_y"];BN=s["basis_n"]
    for q in s["ring"]:
        v=q-s["c"]
        ell_err=max(ell_err,abs((float(v@Y)/s["ry"])**2+(float(v@BN)/s["rn"])**2-1))
add("N1 橢圓接觸面 + 漸變回圓斷面",ell_err<1e-9
    and abs(G.SPOUT[0]["ry"]-G.SPOUT[0]["rn"])>3
    and abs(G.SPOUT[-1]["ry"]-G.SPOUT[-1]["rn"])<1e-9
    and all(len(s["ring"])==D["radial_fan_count"] for s in G.SPOUT),
    max_ellipse_error=round(float(ell_err),10),points_per_ring=D["radial_fan_count"],
    root_ry=round(G.SPOUT[0]["ry"],3),root_rn=round(G.SPOUT[0]["rn"],3),
    tip_ry=round(G.SPOUT[-1]["ry"],3),tip_rn=round(G.SPOUT[-1]["rn"],3),
    note="step-08：正視定長(Z)、俯視定寬(Y) → 根部為橢圓；沿軸兩半軸收斂到相等＝圓斷面（壺嘴是圓形）")

# N2 环形根部：领圈外环与根部环同源、由 blend 导出
fan0=G.FAN[0];start=np.array(fan0[0]);root=np.array(fan0[1])
T=G.SPOUT[0]["axis"];r0=G.SPOUT[0]["r"];c0=G.SPOUT[0]["c"]
pred_c=c0-D["spout_root_blend_len"]*T;pred_r=r0/D["spout_root_blend"]
# step-08 定义修正（第二次）：领圈是**椭圆环**，须用整圈点测两半轴，
# 旧判据误取 FAN[0][0]（单条经线起点，角度 0）与 FAN[0][1]（根部环单点），属测量对象定义错误。
mer=[L for L in G.FAN if len(L)==len(G.SPOUT)+2]
Y0=G.SPOUT[0]["basis_y"];BN0=G.SPOUT[0]["basis_n"]
cb=c0-D["spout_root_blend_len"]*G.SPOUT[0]["axis"]
collar=[L[0] for L in mer];root_ring=[L[1] for L in mer]
ry_hit=max(abs(float((q-cb)@Y0)) for q in collar)
rn_hit=max(abs(float((q-cb)@BN0)) for q in collar)
rry_hit=max(abs(float((q-c0)@Y0)) for q in root_ring)
rrn_hit=max(abs(float((q-c0)@BN0)) for q in root_ring)
add("N2 交界處為橢圓環",C1["v_converge_from_R37"] and len(mer)==D["radial_fan_count"]
    and abs(ry_hit-D["spout_root_half_y"]/D["spout_root_blend"])<1e-6
    and abs(rn_hit-D["spout_root_half_h"]/D["spout_root_blend"])<1e-6
    and abs(rry_hit-G.SPOUT[0]["ry"])<1e-6 and abs(rrn_hit-G.SPOUT[0]["rn"])<1e-6,
    collar_ry=round(ry_hit,3),collar_rn=round(rn_hit,3),
    root_ry=round(rry_hit,3),root_rn=round(rrn_hit,3),
    blend=D["spout_root_blend"],blen=D["spout_root_blend_len"],
    v_converge_from_R37=C1["v_converge_from_R37"],
    note="圆形断面与 +X 肩棱面相交成椭圆领圈；两半轴各放大 1/blend；整圈点校验")

# step-08 判据定义修正：接触面椭圆的两半轴由**两视各自独立定**，
# 不再是 hh≈hy·cos(e)（那是断面垂直于轴时圆在 Z 向读数的旧认知）。
eM=jl("runs/vector_sop/z1_ellipse_measurement.json")["aspects"]
e1,e2=eM["E1_正視定長"],eM["E2_俯視定寬"]
long_err=abs(D["spout_root_half_h"]-e1["half_long_concept_mm"])
short_err=abs(D["spout_root_half_y"]-e2["half_short_concept_mm"])
add("N3 兩視分別定橢圓半軸",long_err<0.1 and short_err<0.1
    and abs(D["spout_tip_half_y"]-D["spout_tip_half_h"])<1e-9,
    half_long_from_front=e1["half_long_concept_mm"],ours_rn=D["spout_root_half_h"],long_err=round(long_err,4),
    half_short_from_top=e2["half_short_concept_mm"],ours_ry=D["spout_root_half_y"],short_err=round(short_err,4),
    axis_ratio=round(D["spout_root_half_y"]/D["spout_root_half_h"],4),
    tip_is_circle=bool(abs(D["spout_tip_half_y"]-D["spout_tip_half_h"])<1e-9),
    note="step-08：正視定長(Z 半軸)、俯視定寬(Y 半軸)；末端 ry=rn 回到圓斷面；閾值 0.1mm")

# N4 口部圆形（渲染真源同心圆环）
add("N4 真源口部圓形",C2["circular_mouth"] and C2["concentric_rings"]>=2,
    angular_coverage=C2["angular_coverage_12_sectors"],concentric_rings=C2["concentric_rings"],
    note="真源俯视口部圆形开口 + 同心圆环（管壁/内腔），非方形/楔形口")

# N5 三视为同一三维体的不同投影面
views=["front","top","iso"]
lines={v:G.spout_lines(G.VIEWS[v],1,(0,0),view=v) for v in views}
side=G.spout_lines(G.VIEWS["side"],1,(0,0),view="side")
add("N5 同一三維源 · 三投影面",all(len(lines[v])>=8 for v in views) and side==[]
    and all(len(G.SPOUT)==D["radial_sections"]+1 for _ in [0]),
    visible_line_counts={v:len(lines[v]) for v in views},side_lines=0,
    single_source="四台相机共用同一 SPOUT 几何 + 同一 proj；无分支私画",
    note="正视/俯视/轴测外轮廓不同，但都是同一圆形断面几何的投影；侧视沿轴被壶身遮挡而消失")

# N6 拓扑有迹可循：24 经线贯穿 领圈→根部→各断面→口环；纬线为闭合圆环
nf=D["radial_fan_count"]
merid=[L for L in G.FAN if len(L)==len(G.SPOUT)+2]
lat=[L for L in G.FAN if len(L)==D["radial_fan_count"]+1]
lat_closed=all(np.linalg.norm(L[0]-L[-1])<1e-6 for L in lat)
add("N6 放射拓撲可循跡",len(merid)==nf and len(lat)==len(G.SPOUT) and lat_closed,
    meridians=len(merid),points_per_meridian=len(merid[0]) if merid else 0,
    latitude_rings=len(lat),latitude_closed=bool(lat_closed),
    note="每条经线：领圈外环 → 根部环 → 8 断面圆环 → 斜切椭圆口环；纬线是闭合圆环非四边形")

# N7 不为二维拟合改写三维参数（用户指导的核心纪律）
dna=jl("projects/prajna-handle-teapot/model/dna.json")
PU=jl("runs/proportion/proportion_unity.json")
gap=abs(PU["truth_2d"]["spout_over_body"]-PU["projection_2d"]["front"]["parts"]["Z1_壺嘴"]["w_over_body"])
add("N7 不為投影擬合改形制",dna.get("spout_form_3d")=="circular_section_sweep"
    and len(dna.get("spout_3d_cognition_note",""))>50 and gap>0.0,
    truth_2d_gap=round(float(gap),4),
    note="二维对照差距如实保留进诚实边界；不把圆形本体削成棱台去凑二维图，也不改参数拟合")

# 既有门未破坏
gates={"z1_sop":jl("runs/vector_sop/state.json")["z1_gate"]=="21/21",
 "z2":jl("runs/vector_sop/z2_state.json")["z2_gate"]=="13/13",
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "proportion":PU["all_pass"],"rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]}
add("N8 既有門未破壞",all(gates.values()),gates=gates)

P=sum(1 for v in C.values() if v["pass"]);T=len(C)
R={"version":"step-06","name":"Z1 三维认知门 · 环形交界 / 圆形断面 / 单一三维源投影",
 "user_guidance":"三维认知壶嘴的形制，然后映射到交界处的形状是环形，壶嘴是圆形。"
   "所以拓扑图画出来是有迹可循的三维认知，二维不同角度看上去虽不一样，"
   "但都是三维的不同角度的投影。都是三维的一个投影面。",
 "checks":C,"passed":P,"total":T,"all_pass":P==T,
 "verifier_fix":"step-08 N2 二次修正：旧判据误取 FAN[0][0]/[0][1]（单条经线起点与根部单点）"
   "测『椭圆两半轴』→ 改取整圈 24 点分别取 Y/BN 投影极值；测量对象定义错误，非图错；"
   "step-08：N1 由『所有断面真圆』精化为『根部椭圆接触面 + 沿轴渐变回圆断面』，"
   "N2 领圈改椭圆两半轴、N3 由 hh≈hy·cos(e) 改为『两视分别定半轴』；"
   "均为用户新指导确立的认知细化，判据数与误差阈值 1e-9/0.1mm 未放宽；"
   "step-07：根部环由『垂直于轴』精化为『与 +X 棱面共面竖直』（断面平面沿轴渐变，仍是真圆）；"
   "N3 的 hh_root 语义由 r0·cos(e) 改为 r0，阈值未变",
 "sop":{"S0":bool(exists("runs/vector_sop/z1_3d_cognition_measurement.json")),
   "S1":"偏差：R36 从单张二维投影反推三维形制（楔形四棱台）",
   "S2":"三审核面 C1/C2/C3 真源测量（本文件同源）",
   "S3":"只改 spout_points / spout_fan / junction_through_lines / spout_lines + dna 认知口径登记",
   "S4":f"{P}/{T}","S5":"全门复跑 + 回灌"},
 "honesty":"概念级线框非工程图纸；UNSET 未填；未新增器物尺寸；"
   "真源渲染图口部半径峰为边缘统计估计；"
   "圆形断面使正视外轮廓角度/占比与真源 AI 图的差距如实保留，不用二维拟合改写三维形制；"
   "斜切椭圆口是斜切平面切圆管的结果，不破坏断面圆形"}
(OUT/"z1_3d_cognition_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{T}",
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
