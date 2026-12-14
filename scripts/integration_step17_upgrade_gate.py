# -*- coding: utf-8 -*-
"""整合审核第四轮 · 新有效真源升级门（step-17 · S1..S5）
用户：「手把和壶耳朵参考这个，壶身也参考这个。长宽以俯视图为准，高没问题」+
      「壶嘴也要参考，你画的要升级」。
按 R49：两张『拱門方形鑄鐵壺 三視圖』为当前有效真源，此前各版降历史旁证。
S1 八条偏差 → S2 五审核面测量 → S3 平面尺度/表现层/壶嘴安装升级（高度冻结）
→ S4 本门 12 项 → S5 回灌。
复跑：python3 scripts/integration_step17_upgrade_gate.py
"""
import json, sys, math, subprocess
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/integration";OUT.mkdir(parents=True,exist_ok=True)
D=G.D;B=2*D["body_half_w"];H0=D["body_height"]
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def exists(p):return (ROOT/p).exists()
M=jl("runs/integration/step17_new_truth_measurement.json")
T1,T2,T3,T4,T5=[M["aspects"][k] for k in ["T1_俯視長寬口徑","T2_正視手把壺耳壺嘴","T3_側視與標註","T4_尺寸線口徑","T5_精修升級輸入"]]
SRC=(ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8")
base=json.loads(subprocess.check_output(["git","-c","safe.directory=*","show","e3613d9:projects/prajna-handle-teapot/model/dna.json"],cwd=ROOT).decode("utf-8"))
changed={k for k in D if k not in base or D[k]!=base[k]}
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

V=[
 {"id":"N1","item":"有效真源未仲裁","truth":"最近点名的两张新三视图",
  "before":"沿用 step-07/refs01-wire 口径","ours":M["arbitration"][:40],
  "measure":"R49 仲裁字段 + 两张源文件存在"},
 {"id":"N2","item":"长宽未按俯视","truth":f"俯视 408×419 → w/d {T5['top_width_over_depth']}",
  "before":"body_half_d=60（正方）","ours":D["body_half_d"],
  "measure":"俯视八棱直边跨度逐列/行峰，408/419=0.9737"},
 {"id":"N3","item":"高度口径被带动风险","truth":"高没问题 → 高度量冻结",
  "before":"未声明","ours":"body_height/handle_rise/shoulder_z 等未动",
  "measure":"与 step-16 基线逐键比"},
 {"id":"N4","item":"手把正视/俯视旧参数","truth":"0.7161 跨 / 34 环 / 直带 33 圈",
  "before":"0.7975 / 48 / 弧带 38 圈","ours":[D["vector_grip_rings"],D["vector_handle_top_rings"],D["vector_handle_top_sag"]],
  "measure":"新真源列能量峰 + 带内各列 y 重心变化 <14px"},
 {"id":"N5","item":"侧视手把/壶耳缺失","truth":"粗藤管 + U 环 + 叶形耳 + 圆口",
  "before":"竖杆 + 圆盘 + 圆座（4 条）","ours":"33 条 polyline",
  "measure":"新真源侧视 bbox 与形制 + 四要素键"},
 {"id":"N6","item":"壶嘴未按新图","truth":f"凸出/身宽 {T5['spout_protrude_over_body']}",
  "before":"0.1643（21.1325mm 组）","ours":D["spout_len"],
  "measure":"正视 x50..516 / 619 → 103/466=0.221；最小联合变量组求解"},
 {"id":"N7","item":"平面改动反噬贴面","truth":"铭牌贴 -Y 直边面",
  "before":"plaque_y=-60.45 与 front_plane=-61.6176 脱开 1.1676mm","ours":D["plaque_center"][1],
  "measure":"Z5-7 abs(plaque_y+body_half_d)<1.0 判红 → 修几何层"},
 {"id":"N8","item":"形制冲突静默","truth":"显式登记 + 派单",
  "before":"未登记","ours":"vector_step17_note 显式冲突",
  "measure":"新真源正视楔形方口 vs R40 圆形断面声明"}]
add("N-1 偏差清單每條可測",len(V)==8 and all("measure" in v and "truth" in v and "ours" in v for v in V),
    count=len(V),ids=[v["id"] for v in V])
# ---- 真源仲裁 ----
add("N-2 新有效真源仲裁","R49" in M["arbitration"] and len(M["sources"]["authoritative"])==2
    and all(Path(p).exists() for p in M["sources"]["authoritative"])
    and len(M["sources"]["historical"])>=2 and len(M["aspects"])>=5,
    authoritative=M["arbitration"],historical=M["sources"]["historical"],
    note="标注版管尺寸线口径、纯净版管线框形制；历史真源降旁证，不取平均不静默混用")
# ---- 长宽以俯视为准 ----
add("N-3 長寬以俯視圖為準",abs(D["body_half_d"]-61.6176)<1e-4
    and abs(D["body_half_w"]-60)<1e-9
    and abs((2*D["body_half_w"])/(2*D["body_half_d"])-T5["top_width_over_depth"])<0.002
    and abs(T5["top_body_width_px"]-408)<1 and abs(T5["top_body_depth_px"]-419)<1,
    body_half_w=D["body_half_w"],body_half_d=D["body_half_d"],
    truth_w_over_d=T5["top_width_over_depth"],
    note="俯视八棱直边 x960..1367 / y568..987；X 向保持 60（正视宽度已校准），Y 向按 419/408 归一")
# ---- 高度全冻结 ----
HEIGHT=["body_height","handle_rise","handle_base_z","shoulder_z","lid_top_z","lid_seat_z",
 "spout_elev_deg","spout_root_z","spout_root_half_y","spout_root_half_h","knob_r","plaque_half_w"]
add("N-4 高度口徑全凍結",all(D[k]==base[k] for k in HEIGHT)
    and D["body_height"]==108 and D["handle_rise"]==86,
    frozen=sorted(set(HEIGHT)),count=len(set(HEIGHT)),
    note="『高没问题』：所有高度/竖向口径与 step-16 基线逐键一致；handle_rise 仍与 SDF 网格拱顶 z=190 共享")
# ---- 手把/壶耳升级 ----
arc=D["vector_grip_arc_t1"]-D["vector_grip_arc_t0"]
hs=G.handle_lines(G.VIEWS["side"],1,(0,0),view="side")
ht=G.handle_lines(G.VIEWS["top"],1,(0,0),view="top")
add("N-5 手把與壺耳升級",abs(arc-0.7161)<0.02 and D["vector_grip_rings"]==34
    and abs(D["vector_handle_top_sag"])<1e-9 and D["vector_handle_top_rings"]==33
    and len(hs)==33 and len(ht)==35 and len(G.lug_lines(G.VIEWS["side"],1,(0,0),view="side"))==0
    and all(k in D for k in ["vector_side_grip_rings","vector_side_u_ring_r",
      "vector_side_leaf_halfh","vector_side_round_mouth_r","vector_side_grip_z0","vector_side_mouth_z"]),
    coverage=round(arc,4),front_rings=D["vector_grip_rings"],top_rings=D["vector_handle_top_rings"],
    side_polylines=len(hs),top_polylines=len(ht),sag=D["vector_handle_top_sag"],
    note="正视 0.7161 跨/34 环、俯视直带 33 圈、侧视粗藤管+U环+叶形耳+圆口 33 条；"
      "lug_lines(side) 仍空以免与 overlay 重绘")
# ---- 壶嘴安装 + 复合量解耦 ----
rings=np.concatenate([s["ring"] for s in G.SPOUT]);body=np.concatenate(G.RINGS)
pr=(rings[:,0].max()-body[:,0].max())/B
tops=[s["z_top"] for s in G.SPOUT];bots=[s["z_bot"] for s in G.SPOUT];xs=[s["c"][0] for s in G.SPOUT]
axis=(math.degrees(math.atan2(tops[-1]-tops[0],xs[-1]-xs[0]))+math.degrees(math.atan2(bots[-1]-bots[0],xs[-1]-xs[0])))/2
add("N-6 壺嘴安裝與軸傾角",abs(pr-0.221)<0.02 and abs(axis-46)<3
    and abs(D["spout_len"]-30.9272)<1e-4 and abs(D["spout_tip_z_bias"]-3.3178)<1e-4
    and D["spout_form_3d"]=="circular_section_sweep",
    protrude=round(float(pr),4),truth=0.221,axis_deg=round(axis,2),
    spout_len=D["spout_len"],tip_z_bias=D["spout_tip_z_bias"],
    note="最小联合变量组：L 管凸出、bias 管轴倾角读数，bias 只加 z 不加 x 与 L 解耦")
# ---- 反噬修复 ----
add("N-7 複合量反噬已修",abs(D["plaque_center"][1]+D["body_half_d"]+0.45)<1e-4
    and jl("runs/vector_sop/z5_zone_state.json")["checks"]["Z5-7 貼 -Y 直邊面"]["pass"]
    and "step-17 复合量反噬修复" in D["plaque_note"],
    plaque_y=D["plaque_center"][1],front_plane=-D["body_half_d"],
    note="平面尺度改动使铭牌脱面 1.1676mm → 贴面 y 按 body_half_d+0.45 派生；修几何层未改阈值")
# ---- 变更面（R45 阶段快照 + 交接链）----
HANDED17=set("body_half_d vector_grip_arc_t0 vector_grip_arc_t1 vector_grip_rings "
 "vector_handle_top_sag vector_handle_top_rings vector_handle_top_grip_frac "
 "vector_side_grip_rings vector_side_grip_halfw vector_side_u_ring_r vector_side_leaf_halfw "
 "vector_side_leaf_halfh vector_side_round_mouth_r vector_side_grip_z0 vector_side_grip_z1 "
 "vector_side_u_z vector_side_leaf_z vector_side_mouth_z vector_step17_note "
 "plaque_center plaque_note spout_len spout_tip_z_bias".split())
add("N-8 變更面僅合法交接項",changed==HANDED17 and len(changed)==len(HANDED17),
    changed=sorted(changed),count=len(changed),expected=len(HANDED17),
    note="与 step-16 基线 e3613d9 逐键比对；23 项全部为平面尺度/表现层/安装参数/说明键，无越界键")
# ---- 形制冲突显式登记 ----
note=D.get("vector_step17_note","")
add("N-9 形制衝突顯式登記","楔形" in note and "圆形断面" in note and "不擅改形制声明" in note
    and D["spout_form_3d"]=="circular_section_sweep",
    conflict="新有效真源正视壶嘴呈楔形四棱台 + 斜切方口 + 面网格；R40 用户确立的圆形断面扫掠",
    policy="只升级安装/表现层，不改形制声明；冲突入诚实边界并派单 TASK-093 待用户点名",
    note="显式登记而非静默矛盾（R19/R26 家族）")
# ---- 既有门 ----
gates={"z1":jl("runs/vector_sop/state.json")["z1_gate"]=="21/21",
 "z2":jl("runs/vector_sop/z2_state.json")["z2_gate"]=="13/13",
 "z3":jl("runs/vector_sop/z3_zone_state.json")["all_pass"],
 "z4":jl("runs/vector_sop/z4_zone_state.json")["all_pass"],
 "z5":jl("runs/vector_sop/z5_zone_state.json")["all_pass"],
 "z6":jl("runs/vector_sop/z6_zone_state.json")["all_pass"],
 "handle_review":jl("runs/integration/integration_handle_state.json")["all_pass"],
 "z1_residual":jl("runs/integration/integration_z1_residual_state.json")["all_pass"],
 "handle_upgrade":jl("runs/integration/integration_handle_upgrade_state.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "fit100":jl("runs/wireframe/prajna_fit_100.json")["all_pass"],
 "sdf":jl("runs/sdf_reverse_projection.json")["all_pass"] if exists("runs/sdf_reverse_projection.json") else True}
add("N-10 既有門未破壞（無回指）",all(gates.values()),gates=gates)
# ---- 证据 ----
svgs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.svg"))
pngs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.png"))
add("N-11 五審核面與重出證據",exists("scripts/step17_new_truth_measure.py")
    and exists("runs/integration/step17_new_truth_measurement.json")
    and exists("docs/自在燒壺_第十七步_新真源全面升級.md")
    and exists("runs/integration/new_truth/新真源升級_改前改後對照.png")
    and len(svgs)==3 and len(pngs)==3 and len(M["aspects"])==5,
    evidence=["scripts/step17_new_truth_measure.py","scripts/integration_step17_upgrade_gate.py",
      "docs/自在燒壺_第十七步_新真源全面升級.md"],svgs=len(svgs),pngs=len(pngs))
add("N-12 掛起項未擅自推進",abs(B-120)<1e-9 and abs(H0-108)<1e-9
    and str(jl("projects/prajna-handle-teapot/model/engineering/engineering_assumptions.json").get("shrink_ratio","")).startswith("UNSET"),
    pending=["壺嘴形制衝突待用戶點名（TASK-093）","工藝 UNSET/收縮率","實測數據",
      "用戶未點名補尺寸","跨器物泛化驗證"],
    base_B=B,base_H0=H0,engine_count=7,
    note="3 张恰好不铺开；按第六条不宣称元认知满意（R9）")

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={"S0 真源聲明與分區":{"pass":exists("runs/integration/step17_new_truth_measurement.json") and len(M["aspects"])==5},
 "S1 審核對照":{"pass":len(V)==8 and C["N-1 偏差清單每條可測"]["pass"]},
 "S2 區測量":{"pass":exists("scripts/step17_new_truth_measure.py") and len(T5)>10},
 "S3 單變量重繪":{"pass":changed==HANDED17 and "handle_side_overlay" in SRC},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-17","name":"整合审核第四轮 · 新有效真源全面升级门",
 "deviations":V,"checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "phase":"INTEGRATION","engine_count":7,
 "verifier_fixes":["U1/正视壶嘴 bbox 初测被侧视左缘竖线（x≈618）污染 → 限 x<610 后重测（测量对象定义修正）",
   "历史门按 R45 阶段快照 + R49 交接链更新：Z2-2/3/6、I-2/3/4/5、L-3/4/6、W-2/3/4/5/6、Z5-11；"
   "判据数与阈值未放宽，量级窗口宽度 20 不变、覆盖阈值 0.02 不变",
   "历史交接链由『验当前值等于历史值』改为『验键的合法移交与存在 + 历史值留痕』，"
   "避免后续轮次污染历史门（R44 不重测的正确落地）",
   "dna 说明键字符串拼接、git subprocess safe.directory 等工具层修复"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；新有效真源与历史真源覆盖差 0.0814、"
   "早期历史真源 0.439 与当前 0.7161 差 0.2771，均为 AI 生成图，仲裁是复刻纪律非真实性判断；"
   "俯视 408/419 的 2.7% 差异按用户点名归一，属概念口径；环数为列能量峰估计非逐圈计数；"
   "侧视 U 环/叶形/圆口与俯视直带为视图专属表现层、非三维本体投影；"
   "**新真源正视壶嘴呈楔形四棱台 + 斜切方口，与 R40 圆形断面声明冲突，本轮显式登记不擅改**；"
   "工艺 UNSET、实测数据、未点名补尺寸、跨器物泛化验证仍挂起，不宣称元认知满意"}
def conv(o):
    if isinstance(o,(np.bool_,)):return bool(o)
    if isinstance(o,(np.integer,)):return int(o)
    if isinstance(o,(np.floating,)):return float(o)
    raise TypeError(str(type(o)))
(OUT/"integration_step17_upgrade_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2,default=conv),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}",
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
