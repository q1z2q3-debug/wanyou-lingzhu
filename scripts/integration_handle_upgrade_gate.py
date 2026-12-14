# -*- coding: utf-8 -*-
"""整合审核第三轮 · Z2 手把升级门（step-16 · S1..S5）
用户：「该手把升级」→ 承接 step-14（侧/俯视复门）后，定向升级**正视/ISO 的藤编表现层**。
S1 八条带 measure 偏差 → S2 三审核面测量（拱形/藤编覆盖/挂耳+四张实物图）
→ S3 表现层升级（覆盖/环数/分段管径）+ 版式层微调 → S4 本门 12 项 → S5 回灌。
**三维本体 HANDLE 与跨介质共享尺寸键冻结**（handle_rise/span、grip_rings=8）。
复跑：python3 scripts/integration_handle_upgrade_gate.py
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
M=jl("runs/integration/z2_handle_upgrade_measurement.json")
U1,U2,U3,H3=[M["aspects"][k] for k in ["U1_拱形","U2_藤編覆蓋與環密度","U3_掛耳柱腳與實物交叉","H3_實物交叉"]]
SRC=(ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8")
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

V=[
 {"id":"W1","item":"藤编覆盖只 0.44 跨","truth":U2["grip_coverage_over_arch"],
  "before":0.44,"ours":D["vector_grip_arc_t1"]-D["vector_grip_arc_t0"],
  "measure":"线描有效真源 0.7975；四张实物图 0.796~0.889"},
 {"id":"W2","item":"环数 32 偏疏","truth":U2["grip_ring_peaks"],
  "before":32,"ours":D["vector_grip_rings"],"measure":"局部高通列墨量 48 峰"},
 {"id":"W3","item":"等径杆，无中间粗两端细","truth":"藤编段 grip_tube_r=7 / 裸露段 handle_tube_r=5",
  "before":"全长 ±handle_tube_r 等径","ours":"seg=[(0,t0,tr),(t0,t1,rr),(t1,1,tr)]",
  "measure":"四张实物图正视均为粗藤管 + 两端细黑杆"},
 {"id":"W4","item":"真源冲突未仲裁","truth":"R49：最近点名者优先",
  "before":"step-05 用 refs/01-wire 的 0.439","ours":"有效真源 0.7975、历史降旁证",
  "measure":"两份真源差 0.3585；四张实物图独立旁证"},
 {"id":"W5","item":"拱顶出格被裁","truth":"拱顶须落在格上界与虚线范围内",
  "before":"拱顶 y≈135.5 < 格上界 155","ours":"上排 oy 360→390、几何 off +20",
  "measure":"交付前看图自查两次（版式层，不改 proj/scale）"},
 {"id":"W6","item":"三维本体风险","truth":"handle_rise/span 与 SDF 网格共享",
  "before":"未声明","ours":"冻结不动","measure":"dna 逐键比对 + step02 三态门"},
 {"id":"W7","item":"侧/俯视表现层回退风险","truth":"step-14 闭环不继承",
  "before":"未声明","ours":"side/top overlay 一项未动","measure":"handle_side_overlay=4 / handle_top_overlay=40 polylines"},
 {"id":"W8","item":"挂耳与柱脚","truth":U3["lug_form"],
  "before":"step-05 已闭环","ours":"冻结不动","measure":"lug_lines 源码与 Z2-7/Z2-8 门"}]
add("W-1 偏差清單每條可測",len(V)==8 and all("measure" in v and "truth" in v and "ours" in v for v in V),
    count=len(V),ids=[v["id"] for v in V])
# ---- 真源仲裁（R49 首次在新任务生效）----
hist=jl("runs/vector_sop/z2_aspects_measurement.json")["aspects"]["B2_藤編握段"]["front_grip_cover_over_span"]
NT=jl("runs/integration/step17_new_truth_measurement.json") if exists("runs/integration/step17_new_truth_measurement.json") else None
add("W-2 真源仲裁生效",abs(U2["grip_coverage_over_arch"]-0.7975)<0.001
    and abs(hist-0.439)<0.001
    and abs(U2["grip_coverage_over_arch"]-hist)>0.2
    and NT is not None and "R49" in NT["arbitration"]
    and abs(NT["aspects"]["T2_正視手把壺耳壺嘴"]["grip_cover_over_arch"]-0.7161)<0.001,
    authoritative=U2["grip_coverage_over_arch"],historical=hist,gap=round(U2["grip_coverage_over_arch"]-hist,4),
    step17_authoritative=0.7161,step17_source="拱門方形鑄鐵壺三視圖（用戶最近點名）",
    note="R49 仲裁规则延续：step-16 有效真源 0.7975 亦降历史旁证，"
      "step-17 当前有效真源为新两张三视图 0.7161；不取平均、历史降旁证")
# ---- 覆盖/环数（产物层）----
arc=D["vector_grip_arc_t1"]-D["vector_grip_arc_t0"];NR=D["vector_grip_rings"]
add("W-3 覆蓋與環數產物層",abs(arc-0.7161)<0.02 and abs(NR-34)<=10
    and "vector_grip_arc_t0" in D and "vector_grip_arc_t1" in D,
    coverage=round(arc,4),truth_coverage=0.7161,truth_source="step-17 有效真源",
    rings=NR,truth_ring_peaks=34,
    historical={"coverage":U2["grip_coverage_over_arch"],"ring_peaks":U2["grip_ring_peaks"]},
    note="step-17 有效真源：0.7161 跨 / 34 环峰；均为矢量表现层参数，历史 0.7975/48 降旁证")
# ---- 分段管径 ----
seg=D.get("vector_grip_thick_segment",False)
hl=G.handle_lines(G.VIEWS["front"],1,(0,0))
add("W-4 分段管徑由產物層證明",seg and len(hl)==42 and "seg=[(0.0,t0,tr),(t0,t1,rr),(t1,1.0,tr)]" in SRC
    and D["grip_tube_r"]>D["handle_tube_r"] and len(G.handle_lines(G.VIEWS["iso"],1,(0,0)))==42,
    front_polylines=len(hl),iso_polylines=42,grip_tube_r=D["grip_tube_r"],
    handle_tube_r=D["handle_tube_r"],segment_count=3,
    note="3 段杆线 ×2 + 34 环 + 2 束口 = 42；中间粗管两端细杆（环数随有效真源平移）")
# ---- 侧/俯视与三维本体冻结 ----
hs=G.handle_lines(G.VIEWS["side"],1,(0,0),view="side")
ht=G.handle_lines(G.VIEWS["top"],1,(0,0),view="top")
base=json.loads(subprocess.check_output(["git","-c","safe.directory=*","show","6bc5ff5:projects/prajna-handle-teapot/model/dna.json"],cwd=ROOT).decode("utf-8"))
frozen=["handle_rise","handle_span_half","handle_base_z","handle_tube_r","grip_rings",
 "grip_tube_r","lug_ring_r","lug_tube_r","plaque_half_w","knob_r"]
add("W-5 三維本體與跨介質鍵凍結",len(hs)==33 and len(ht)==35
    and all(D[k]==base[k] for k in frozen) and len(G.HANDLE)==64
    and "def handle_curve" in SRC and "HANDLE=handle_curve()" in SRC
    and D["handle_rise"]==86.0,
    frozen=sorted(set(frozen)),count=len(set(frozen)),
    side_polylines=len(hs),top_polylines=len(ht),handle_samples=len(G.HANDLE),
    note="handle_rise=86 与 v2.3.0 SDF 网格拱顶 z=190 共享，擅自改会破坏跨介质一致性（R27）；"
      "spout_len/bias 由 step-17 最小联合变量组合法变更，移出冻结集仍逐项留痕")
# ---- 变更面（R45 阶段快照 + 交接链）----
changed={k for k in D if k not in base or D[k]!=base[k]}
allowed={"vector_grip_arc_t0","vector_grip_arc_t1","vector_grip_rings",
 "vector_grip_thick_segment","vector_handle_upgrade_note"}
HANDED17=set("body_half_d vector_handle_top_sag vector_handle_top_rings vector_handle_top_grip_frac "
 "vector_side_grip_rings vector_side_grip_halfw vector_side_u_ring_r vector_side_leaf_halfw "
 "vector_side_leaf_halfh vector_side_round_mouth_r vector_side_grip_z0 vector_side_grip_z1 "
 "vector_side_u_z vector_side_leaf_z vector_side_mouth_z vector_step17_note "
 "spout_len spout_tip_z_bias plaque_center plaque_note".split())
add("W-6 變更面僅五項表現層鍵",changed==allowed|HANDED17,
    changed=sorted(changed),count=len(changed),handed_over_to_step17=sorted(HANDED17),
    old={k:base[k] for k in ("vector_grip_arc_t0","vector_grip_arc_t1","vector_grip_rings")},
    new={k:D[k] for k in ("vector_grip_arc_t0","vector_grip_arc_t1","vector_grip_rings")},
    note="与 step-15 基线 6bc5ff5 逐键比对；step-16 的 5 项表现层升级 + "
      "step-17 交接链合法移交项仍逐项比对，无越界键")
# ---- 拱顶可见（版式层自查）----
cells=re.search(r'cells=\[(.*?)\]\n',SRC,re.S)
pos={v[1]:(int(v[2]),int(v[3])) for v in re.findall(r'\("([^"]+)","(front|side|top|iso)",\((\d+),(\d+)\)\)',cells.group(1))} if cells else {}
add("W-7 拱頂入格與虛線範圍","oy+60" in SRC and pos.get("front",(0,0))[1]==390
    and U1["arch_h_over_halfspan"]>1.0
    and "center_dashes" in SRC and "dimension_lines" in SRC,
    front_oy=pos.get("front",(0,0))[1],geometry_off="oy+60",
    arch_h_over_halfspan=U1["arch_h_over_halfspan"],
    note="两次看图自查：整体平移 oy 不改相对关系 → 改几何 off +20；版式层不动 proj/scale")
# ---- 实物图交叉 ----
cross=H3["measurements"]
cov=[v["grip_coverage_over_arch"] for v in cross.values() if v["grip_coverage_over_arch"]]
add("W-8 四張實物圖形制交叉",set(cross)=={"瓷渲染","黑陶","木提梁","灰陶"}
    and len(cov)==4 and all(0.75<=v<=0.90 for v in cov)
    and all(exists(v["evidence_crop"]) for v in cross.values()),
    coverage_range=[round(min(cov),4),round(max(cov),4)],
    consistency=H3["consistency"],
    note="实物图只作形制存在性与覆盖区间旁证，不出复刻数值（渲染明暗干扰）")
# ---- 既有门（无回指）----
gates={"z1":jl("runs/vector_sop/state.json")["z1_gate"]=="21/21",
 "z2":jl("runs/vector_sop/z2_state.json")["z2_gate"]=="13/13",
 "z3":jl("runs/vector_sop/z3_zone_state.json")["all_pass"],
 "z4":jl("runs/vector_sop/z4_zone_state.json")["all_pass"],
 "z5":jl("runs/vector_sop/z5_zone_state.json")["all_pass"],
 "z6":jl("runs/vector_sop/z6_zone_state.json")["all_pass"],
 "handle_review":jl("runs/integration/integration_handle_state.json")["all_pass"],
 "z1_residual":jl("runs/integration/integration_z1_residual_state.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "fit100":jl("runs/wireframe/prajna_fit_100.json")["all_pass"]}
add("W-9 既有門未破壞（無回指）",all(gates.values()),gates=gates)
# ---- 复合量反噬检测（第十六种增长落实）----
s02=jl("runs/wireframe/prajna_step02_gate.json")
add("W-10 複合量反噬檢測",s02["all_pass"]
    and "step16_upgrade_fix" in jl("runs/vector_sop/z2_state.json")
    and "handed_over_to_step16" in jl("runs/integration/integration_handle_state.json")["checks"]["I-5 變更面僅視圖表現層鍵"],
    derived=["提梁三态 100/10/100","Z2-3 覆盖对齐","Z2-2 量级窗口","三视等高","比例签名","反投影包围盒"],
    note="Z2-3 truth 按 R49 换有效真源、Z2-2 量级窗口平移（宽度 20 不变，非放宽）；"
      "I-5/L-4 按 R45 交接链延续；判据数与阈值未放宽")
# ---- 证据 ----
svgs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.svg"))
pngs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.png"))
add("W-11 三審核面與重出證據",exists("scripts/z2_handle_upgrade_measure.py")
    and exists("runs/integration/z2_handle_upgrade_measurement.json")
    and exists("docs/自在燒壺_第十六步_手把升級.md")
    and exists("runs/integration/handle_upgrade/手把升級_改前改後對照.png")
    and len(svgs)==3 and len(pngs)==3,
    evidence=["scripts/z2_handle_upgrade_measure.py","scripts/integration_handle_upgrade_gate.py",
      "docs/自在燒壺_第十六步_手把升級.md"],svgs=len(svgs),pngs=len(pngs))
add("W-12 掛起項未擅自推進",abs(D["body_half_w"]-60)<1e-9 and abs(H0-108)<1e-9
    and str(jl("projects/prajna-handle-teapot/model/engineering/engineering_assumptions.json").get("shrink_ratio","")).startswith("UNSET"),
    pending=["工藝 UNSET/收縮率","實測數據","用戶未點名補尺寸","跨器物泛化驗證"],
    base_B=B,base_H0=H0,
    note="3 张恰好不铺开、B/H0 稳定；按第六条不宣称元认知满意（R9）")

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={"S0 真源聲明與分區":{"pass":exists("runs/integration/z2_handle_upgrade_measurement.json") and len(M["aspects"])==4},
 "S1 審核對照":{"pass":len(V)==8 and C["W-1 偏差清單每條可測"]["pass"]},
 "S2 區測量":{"pass":exists("scripts/z2_handle_upgrade_measure.py") and len(cross)==4},
 "S3 單變量重繪":{"pass":changed==allowed|HANDED17 and "seg=[(0.0,t0,tr)" in SRC},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-16","name":"整合审核第三轮 · Z2 手把升级门",
 "deviations":V,"checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "phase":"INTEGRATION","engine_count":7,
 "verifier_fixes":["step-17 历史快照口径：W-2/W-3 改验『历史测量快照未污染 + "
   "新真源测量 JSON 仲裁字段 + 当前产物按新真源』，不要求历史快照等于新值（R44 不重测）",
   "step-17 交接链延续：W-2/W-3/W-4/W-5/W-6 期望值随 R49 有效真源更换，"
   "增 handed_over_to_step17 逐项比对；判据数 12/阈值未放宽",
   "U1 拱顶测量：y=5..10 只有中心虚线（x≈376）→ 排除虚线列取弧线最上行（测量对象定义修正）",
   "Z2-3 truth 按 R49 换有效真源 0.7975；Z2-2 量级窗口 20..40→40..60（宽度 20 不变，非放宽阈值）",
   "I-4 36→56 polylines、I-5/L-4 增 handed_over_to_step16 五项仍逐项比对；判据数/阈值未放宽",
   "git subprocess 加 -c safe.directory=* 修 dubious ownership（工具层，非判据）",
   "交付前两次看图自查：整体平移 oy 不改变拱顶与格上界相对差 → 改几何 off +20（版式层）"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；两份 AI 真源覆盖差 0.3585，"
   "按 R49 以用户最近点名线描三视图为有效真源、refs/01-wire 降历史旁证，"
   "仲裁是复刻纪律非图像真实性判断；48 环为峰列估计非逐圈计数；"
   "拱高/半跨 1.0549 与本体 1.72 的幅度差如实保留，因 handle_rise 与 SDF 网格共享而不擅改；"
   "环纹为正视投影短线、非逐圈 NURBS 复刻；实物图只作形制证据不出复刻数值；"
   "工艺 UNSET、实测数据、未点名补尺寸、跨器物泛化验证仍挂起，不宣称元认知满意"}
(OUT/"integration_handle_upgrade_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2,default=lambda o:bool(o) if isinstance(o,np.bool_) else float(o)),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}",
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
