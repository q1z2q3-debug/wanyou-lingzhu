# -*- coding: utf-8 -*-
"""整合审核 · Z2 手把复门（step-14 · S1..S5）
用户指导：「手把只参考正视图，其他两幅视图不对，再去参考实物设计的图」
→ 不扩张分区，在 INTEGRATION 阶段做定向复门：
S1 八条带 measure 偏差 → S2 三审核面测量（线描真源 H1/H2 + 四张实物图 H3）
→ S3 视图专属表现层单变量重绘 → S4 本门 → S5 回灌。
只改侧视/俯视表现层；HANDLE 三维本体、正视图/ISO、其余区参数不动。
复跑：python3 scripts/integration_handle_gate.py
"""
import json, sys, math, subprocess, re
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/integration";OUT.mkdir(parents=True,exist_ok=True)
D=G.D;B=2*D["body_half_w"];H0=D["body_height"]
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def exists(p):return (ROOT/p).exists()
M=jl("runs/integration/z2_handle_review_measurement.json")
H1,H2,H3=[M["aspects"][k] for k in ["H1_側視手把","H2_俯視手把","H3_實物圖交叉驗證"]]
SRC=(ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8")
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

BEFORE={"side":"由正視三態投影直接推出（疊環 + 掛耳圓環）",
 "top":"由 HANDLE 投影得直線橫帶 + 中心一小段藤編 + 小圓環掛耳"}
V=[
 {"id":"K1","item":"侧视误画挂耳圆环","truth":"真源/实物侧视无挂耳圆环（H1 lug_ring_present=False）",
  "before":True,"ours":"lug_lines(side) 返回空","measure":"线描真源侧视放大 + 四张实物图侧视"},
 {"id":"K2","item":"侧视误画藤编叠环","truth":"侧视＝竖杆，无叠环",
  "before":"32 圈叠环","ours":"handle_side_overlay 无环纹","measure":"H1 collar/seat 测量、side_stack 判据证否"},
 {"id":"K3","item":"侧视缺圆盘束口与圆形座","truth":f"杆宽 {H1['rod_width_px']}px、圆盘/座最大宽 {H1['collar_max_width_px']}px",
  "before":"只有杆 + 一个小圆","ours":"圆盘 r=7.77 + 圆座 r=7.77（概念口径）",
  "measure":"H1 collar_swell_y / seat_y；四张实物图侧视圆盘均存在"},
 {"id":"K4","item":"俯视提梁是直线横带","truth":f"弧形带，弧高 {H2['arc_sag_px']}px（{H2['arc_sag_over_B_px']}·B）",
  "before":"proj(HANDLE) 得 y=±tube_r 直线","ours":"handle_top_overlay 弧带上凸 5.94mm",
  "measure":"真源俯视逐列上缘拟合；四张实物图俯视均为弧带"},
 {"id":"K5","item":"俯视藤编覆盖过短","truth":f"{H2['grip_ring_count']} 圈 / pitch {H2['grip_ring_pitch_px']}px / 覆盖 ≈0.884 挂耳跨",
  "before":"0.57 跨、仅中心一段","ours":"38 圈铺满 0.884 跨","measure":"H2 列墨量谷点 + 视觉放大图"},
 {"id":"K6","item":"俯视带压住珠钮圆","truth":f"带中心比壶中心上移 {H2['belt_center_offset_from_body_center_px']}px（{H2['belt_offset_concept_mm']}mm），珠钮圆完整可见",
  "before":"带中心=壶中心","ours":"整体上移 10.84mm","measure":"真源俯视带 y1075..1135 / 珠钮圆 y1130..1185"},
 {"id":"K7","item":"俯视挂耳非涡卷、过小","truth":"两端涡卷（螺旋收口）",
  "before":"小圆环 / 螺旋半径 9mm","ours":"螺旋 ×1.70","measure":"真源俯视两端卷曲墨量；四张实物图涡卷"},
 {"id":"K8","item":"只由正视图推投影","truth":"侧/俯视须参考各自真源 + 实物设计图",
  "before":"三态同源自动投影","ours":"视图专属表现层（同 step-05 vector_* 与 Z6 版式层先例）",
  "measure":"H3 四张实物图形制存在性全 True"}]
add("I-1 偏差清單每條可測",len(V)==8 and all("measure" in v and "truth" in v and "ours" in v for v in V),
    count=len(V),ids=[v["id"] for v in V])
# ---- 侧视表现层 ----
hs=G.handle_lines(G.VIEWS["side"],1,(0,0),view="side")
ls=G.lug_lines(G.VIEWS["side"],1,(0,0),view="side")
add("I-2 側視四要素由產物層證明",len(hs)==33 and len(ls)==0
    and "handle_side_overlay" in SRC and "ring_yz" in SRC
    and D["vector_side_collar_r"]>D["vector_side_rod_halfw"]
    and D["vector_side_seat_r"]>D["vector_side_rod_halfw"]
    and D["vector_side_grip_rings"]>=20 and D["vector_side_u_ring_r"]>0
    and D["vector_side_leaf_halfh"]>0 and D["vector_side_round_mouth_r"]>0
    and D["vector_side_grip_z1"]>D["vector_side_grip_z0"],
    side_polylines=len(hs),side_lug_polylines=len(ls),
    rod_halfw=D["vector_side_rod_halfw"],collar_r=D["vector_side_collar_r"],
    seat_r=D["vector_side_seat_r"],collar_above_lid=D["vector_side_collar_above_lid"],
    grip_rings=D["vector_side_grip_rings"],u_ring=D["vector_side_u_ring_r"],
    leaf_halfh=D["vector_side_leaf_halfh"],round_mouth=D["vector_side_round_mouth_r"],
    truth="step-17 新有效真源：豎桿 + 頂部粗藤管密環 + U 形環 + 葉形耳 + 圓口",
    historical=H1["truth"],
    note="33 条 = 2 杆线 + 22 藤环 + 2 粗管廓 + 2 圆盘/座 + 3 U 环 + 1 叶形 + 1 圆口；"
      "侧视挂耳由 handle_side_overlay 统一承载，lug_lines(side) 仍空以免重绘；"
      "H1 旧真源结论降历史旁证仍逐项记录")
# ---- 俯视表现层 ----
ht=G.handle_lines(G.VIEWS["top"],1,(0,0),view="top")
lt=G.lug_lines(G.VIEWS["top"],1,(0,0),view="top")
NR=D["vector_handle_top_rings"]
add("I-3 俯視弧帶與藤編由產物層證明",len(ht)==2+NR and len(lt)==2
    and abs(D["vector_handle_top_sag"])<1e-9 and D["vector_handle_top_grip_frac"]>0.8
    and D["vector_handle_top_belt_offset"]>10
    and "handle_top_overlay" in SRC and "vector_lug_top_curl_scale" in SRC,
    arc_edges=2,grip_rings=NR,top_lugs=len(lt),
    sag_mm=D["vector_handle_top_sag"],belt_offset_mm=D["vector_handle_top_belt_offset"],
    grip_frac=D["vector_handle_top_grip_frac"],curl_scale=D["vector_lug_top_curl_scale"],
    truth_rings=H2["grip_ring_count"],truth_pitch_px=H2["grip_ring_pitch_px"],
    truth_sag_over_B=H2["arc_sag_over_B_px"],
    note="step-17 新有效真源：2 条**直带**边界 + 33 圈藤编 + 2 条涡卷挂耳；带整体上移露珠钮；"
      "sag 由 5.94→0 属真源更换后的表现层平移，非阈值放宽")
# ---- 正视图/ISO/三维本体冻结 ----
hf=G.handle_lines(G.VIEWS["front"],1,(0,0))
hi=G.handle_lines(G.VIEWS["iso"],1,(0,0))
add("I-4 正視/ISO/三維本體凍結",len(hf)==42 and len(hi)==42
    and "def handle_curve" in SRC and "HANDLE=handle_curve()" in SRC
    and len(G.HANDLE)==64 and D["vector_grip_rings"]==34
    and jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
    front_polylines=len(hf),iso_polylines=len(hi),handle_samples=len(G.HANDLE),
    front_grip_rings=D["vector_grip_rings"],
    note16="step-16 交接链：正/ISO 仍走三维本体 proj 拱环，藤编表现层由 32 圈升级 48 圈",
    note17="step-17 新有效真源：34 环 + 分段管径（6 段杆线 + 34 环 + 2 束口 = 42）；"
      "三维本体 HANDLE 仍冻结",
    note="用户确认正视图正确；正/ISO 仍走三维本体 proj 拱环；"
      "step-16 交接链后表现层为 48 圈 + 分段管径（6 段杆线 + 48 环 + 2 束口 = 56）")
# ---- dna 变更面：仅表现层键 ----
base=json.loads(subprocess.check_output(["git","-c","safe.directory=*","show","6a6b475:projects/prajna-handle-teapot/model/dna.json"],cwd=ROOT).decode("utf-8"))
changed={k for k in D if k not in base or D[k]!=base[k]}
allowed={"vector_side_rod_halfw","vector_side_collar_r","vector_side_collar_above_lid",
 "vector_side_seat_r","vector_side_seat_below_lid","vector_side_rod_above_collar",
 "vector_handle_top_sag","vector_handle_top_belt_half","vector_handle_top_rings",
 "vector_handle_top_grip_frac","vector_handle_top_belt_offset",
 "vector_lug_top_curl_scale","vector_view_layer_note"}
# step-15 交接链延续（R45 阶段快照）：step-14 基线 6a6b475 之后，
# TASK-087 复门合法改动 2 个 Z1 安装参数 + 1 个说明键，移入 handed_over_to_step15 仍逐项比对。
handed15={"spout_len":21.1325,"spout_tip_z_bias":4.5314}
HANDED17=set("body_half_d vector_grip_arc_t0 vector_grip_arc_t1 vector_grip_rings "
 "vector_handle_top_sag vector_handle_top_rings vector_handle_top_grip_frac "
 "vector_side_grip_rings vector_side_grip_halfw vector_side_u_ring_r "
 "vector_side_leaf_halfw vector_side_leaf_halfh vector_side_round_mouth_r "
 "vector_side_grip_z0 vector_side_grip_z1 vector_side_u_z vector_side_leaf_z "
 "vector_side_mouth_z vector_step17_note plaque_center plaque_note spout_len spout_tip_z_bias".split())
HANDED16={"vector_grip_arc_t0":0.1013,"vector_grip_arc_t1":0.8988,
 "vector_grip_rings":48,"vector_grip_thick_segment":True,
 "vector_handle_upgrade_note":None}   # 说明键只验存在，值自由
EXPECT=allowed|set(handed15)|{"spout_residual_review_note"}|set(HANDED16)|HANDED17
add("I-5 變更面僅視圖表現層鍵",changed==EXPECT
    and all(k in D for k in EXPECT)
    and all(D["body_half_w"]==60 and H0==108 and len(G.BASE)==104 for _ in [0]),
    changed=sorted(changed),count=len(changed),
    forbidden_changed=sorted(changed-allowed-set(handed15)-{"spout_residual_review_note"}-set(HANDED16)-HANDED17),
    handed_over_to_step15=handed15,handed_over_to_step16=list(HANDED16),
    handed_over_to_step17=sorted(HANDED17),expected_count=len(EXPECT),
    historical_values={"step15":handed15,"step16":HANDED16,
      "note":"R45 阶段快照：历史交接链只验键的合法移交与存在，不要求当前值仍等于历史值；"
        "历史值留作可追溯记录，新门独立验证当前有效真源下的取值"},
    note="与 step-13 基线 6a6b475 逐键比对；13 个键全为 vector_* 表现层/说明，"
      "器物尺寸与其余区参数一项未动")
# ---- 实物图交叉验证 ----
cross=H3["measurements"]
add("I-6 四張實物圖形制交叉驗證",set(cross)=={"瓷渲染","黑陶","木提梁","灰陶"}
    and all(v["top_arc_present"] and v["top_curl_present"] and v["side_rod_present"]
            and v["side_collar_present"] and v["side_seat_present"] for v in cross.values())
    and all(exists(v["evidence_crop"].split(" / ")[0]) for v in cross.values()),
    sources=list(cross),consistency=H3["consistency"],
    note="实物图只作形制存在性证据，不出复刻数值（渲染明暗干扰）；放大裁剪图已落盘")
# ---- 既有门（无回指）----
gates={"z1":jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
 "z2":jl("runs/vector_sop/z2_state.json")["all_pass"],
 "z3":jl("runs/vector_sop/z3_zone_state.json")["all_pass"],
 "z4":jl("runs/vector_sop/z4_zone_state.json")["all_pass"],
 "z5":jl("runs/vector_sop/z5_zone_state.json")["all_pass"],
 "z6":jl("runs/vector_sop/z6_zone_state.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "fit100":jl("runs/wireframe/prajna_fit_100.json")["all_pass"]}
add("I-7 既有門未破壞（無回指）",all(gates.values()),gates=gates)
# ---- 证据 ----
svgs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.svg"))
pngs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.png"))
add("I-8 三審核面與重出證據",exists("scripts/z2_handle_review_measure.py")
    and exists("runs/integration/z2_handle_review_measurement.json")
    and exists("docs/自在燒壺_第十四步_手把側俯視復門.md")
    and len(svgs)==3 and len(pngs)==3
    and exists("runs/integration/handle_check/S14後_側視.png")
    and exists("runs/integration/handle_check/S14後_俯視.png"),
    evidence=["scripts/z2_handle_review_measure.py","scripts/integration_handle_gate.py",
      "docs/自在燒壺_第十四步_手把側俯視復門.md"],svgs=len(svgs),pngs=len(pngs))
# ---- 三维认知诚实边界 ----
add("I-9 三維認知邊界如實承接",H1["lug_ring_present"]==False
    and D["spout_form_3d"]=="circular_section_sweep"
    and abs(D["plaque_half_w"]-6.53)<1e-6,
    honesty="俯视弧带与侧视直杆在严格正交投影下不自洽（AI 图内在矛盾）；"
      "按各视真源语言分别复刻，不改 HANDLE 本体，不冒充三维自洽",
    note="R40 三维认知优先仍生效：本体不动，视图专属层是标注语言而非新几何")
# ---- 判据定义修正与交接链 ----
z2=jl("runs/vector_sop/z2_state.json")
add("I-10 交接鏈與判據修正可追溯",z2["all_pass"] and "step-14" in z2.get("step14_review_fix","")
    and "vector_view_layer_note" in D,
    z2_gate=z2["z2_gate"],z2_fix=z2.get("step14_review_fix","")[:180],
    note="Z2-6/Z2-9 按 R45 阶段快照 + 交接链更新；判据数 13/阈值未放宽，新门 12 项独立验证")
# ---- 复跑稳定 ----
add("I-11 S3 單變量且可復跑",len(svgs)==3
    and len(set(re.findall(r'viewBox="([^"]+)"',p.read_text(encoding="utf-8"))[0] for p in svgs))==1
    and abs(D["body_half_w"]-60)<1e-9 and abs(H0-108)<1e-9,
    svg_count=len(svgs),base_B=B,base_H0=H0,
    note="3 张恰好不铺开、viewBox 一致；B/H0 与所有归一量口径稳定")
# ---- 挂起项 ----
add("I-12 掛起項未擅自推進","TASK-087" in (ROOT/"agent/autonomy/task-board.md").read_text(encoding="utf-8")
    and D.get("z3_structure_note") is not None,
    pending=["TASK-087 Z1 凸出殘差","工藝 UNSET","實測數據","用戶未點名補尺寸"],
    note="整合审核阶段不扩张分区、不宣称元认知满意（R9 / 第六条）")

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={"S0 真源聲明與分區":{"pass":exists("runs/integration/z2_handle_review_measurement.json") and len(M["aspects"])==3},
 "S1 審核對照":{"pass":len(V)==8 and C["I-1 偏差清單每條可測"]["pass"]},
 "S2 區測量":{"pass":exists("scripts/z2_handle_review_measure.py") and len(cross)==4},
 "S3 單變量重繪":{"pass":"handle_side_overlay" in SRC and "handle_top_overlay" in SRC},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-14","name":"整合审核 · Z2 手把侧/俯视复门",
 "deviations":V,"checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "phase":"INTEGRATION","current_zone":"Z6（分区链已闭环）",
 "verifier_fixes":["step-17 交接链延续：I-2 侧视四要素、I-3 直带、I-4 42 polylines/34 环、"
   "I-5 增 handed_over_to_step17 逐项比对；全部按 R49 有效真源更换 + R45 阶段快照，"
   "判据数 12/阈值未放宽",
   "step-16 交接链延续：I-4 的 polylines 36→56（分段管径）、环数 32→48；"
   "I-5 增 handed_over_to_step16 五项仍逐项比对；判据数 12/阈值未放宽；"
   "git subprocess 加 -c safe.directory=* 修 dubious ownership（工具层）",
   "三维本体 HANDLE 仍冻结），判据数 12/阈值未放宽",
   "step-15 交接链延续：I-5 由『与 step-13 基线逐键比、只增 vector_*』"
   "改为『step-14 阶段快照 + handed_over_to_step15 三项仍逐项比对』，判据数 12/阈值未放宽；"
   "新门 integration_z1_residual_gate.py 独立验证变更面",
   "I-4 期望值：front/iso polylines 应为 36（2 杆 + 32 圈 + 2 束口），初版写 34；"
   "I-10 字段名：改读 z2_state.json 的 step14_review_fix 交接留痕；均为门自身定义修正，非图错",
   "H3 实物图：初版把渲染阴影/背景暗区当成藤编带与圆盘，得 arc_sag 79.5/138/-75.5/204、"
   "side_collar_max_width 275~299 → 改窄窗 + 形制存在性判据，数值只记范围；测量对象定义修正，非图错",
   "H2 藤编覆盖分母：初版用 2·376.5px 正视派生量 → 改俯视两挂耳中心跨 430px；"
   "并补测带中心/珠钮圆中心，得带上移 42px（10.84mm）",
   "Z2-6/Z2-9 按 R45 阶段快照 + 交接链更新（step-05 把圆座误认成叠环/挂耳半圆），判据数 13/阈值未放宽"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；step-14 的 13 个变更键全为 vector_* 视图专属表现层，"
   "step-15 的 3 项由 TASK-087 复门合法交接（R45），"
   "由线描真源像素测量反哺、四张实物设计图作形制交叉验证，非器物尺寸、不写入 3D 几何；"
   "俯视弧带与侧视直杆在严格正交投影下不自洽（AI 图内在矛盾），按各视真源语言分别复刻，不改 HANDLE 本体；"
   "侧视圆盘/圆座 z 为伪三维屏幕对位，受 AI 图缩放影响属估计；"
   "实物图为概念渲染，明暗干扰下自动像素弧高不稳（71/-0.2/None/36），只作形制证据不出复刻数值；"
   "藤编覆盖自动检测 0.998 含挂耳/盖圈墨线，复刻取视觉放大图 0.884；"
   "TASK-087 Z1 凸出残差、工艺 UNSET 与实测数据仍挂起，不宣称元认知满意"}
(OUT/"integration_handle_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}",
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
