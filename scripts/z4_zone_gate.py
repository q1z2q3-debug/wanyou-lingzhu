# -*- coding: utf-8 -*-
"""Z4 盖座/珠钮核心区门（step-11 · S1..S5）
按 SOP 从 S1 重新起步，不继承 Z3 通过状态。
S1 八条带 measure 的偏差 → S2 三审核面测量 → S3 单变量重绘 → S4 本门 → S5 回灌。
只改 Z4；Z1 椭圆接触面 / Z2 提梁 / Z3 壶身 / Z5 铭牌冻结。
门间依赖守 R41（只读无回指下游状态）；冻结区测量快照不重跑（R44 追加）。
复跑：python3 scripts/z4_zone_gate.py
"""
import json, sys, math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
D=G.D;B=2*D["body_half_w"];H0=D["body_height"]
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def exists(p):return (ROOT/p).exists()
M=jl("runs/vector_sop/z4_lid_measurement.json")
C1,C2,C3=[M["aspects"][k] for k in ["C1_俯視同心圓組","C2_正視蓋板與珠鈕","C3_側視雙孔與三視同源"]]

# ---- S1 八条偏差（每条带 measure）----
BEFORE={"lid_seat_r":37.35,"lid_top_ratio":0.82,"lid_top_z":113.5,"knob_r":6.0,"knob_z":116.0,
 "lid_inner_r":None,"lid_vent_hole_r":None,"lid_vent_hole_dx":None,"lid_vent_hole_z":None}
V=[
 {"id":"W1","item":"盖座内圈缺失","truth":C1["rings_mm"]["inner"],"before":None,
  "ours":D["lid_inner_r"],"measure":"俯视径向直方图 65px/465·B → CIRCLES 是否含该环"},
 {"id":"W2","item":"珠钮半径","truth":C2["knob_r_mm"],"before":6.0,
  "ours":D["knob_r"],"measure":"正视圆 26.5px/487·B；俯视 25px/465·B=6.452，两视中值"},
 {"id":"W3","item":"粗圈/外沿","truth":C1["coarse_over_rim"],"before":0.82,
  "ours":D["lid_top_ratio"],"measure":"137/152=0.9013 vs lid_top_ratio"},
 {"id":"W4","item":"盖沿外沿半径","truth":C1["rings_mm"]["rim"],"before":37.35,
  "ours":D["lid_seat_r"],"measure":"152px/465·B vs lid_seat_r"},
 {"id":"W5","item":"盖板厚度/薄双线","truth":C2["plate_thickness_mm"],"before":5.5,
  "ours":round(D["lid_top_z"]-D["lid_seat_z"],3),
  "measure":"正视 313..323=10px/381·H0 vs lid_top_z-lid_seat_z；且须有两环"},
 {"id":"W6","item":"珠钮形态","truth":"整球经纬（正/侧视完整圆）","before":"半球经纬贴片",
  "ours":"整球 12 子午线 + 3 纬圈，球心 knob_z","measure":"KNOB 前 12 项子午线是否覆盖 φ=0..π"},
 {"id":"W7","item":"盖面双孔缺失","truth":[C3["hole_dx_mm"],C3["hole_r_mm"],C3["hole_z_mm"]],
  "before":None,"ours":[D["lid_vent_hole_dx"],D["lid_vent_hole_r"],D["lid_vent_hole_z"]],
  "measure":"侧视两小圆 ±36px/417·B、r5px、y355 → YZ 圆环"},
 {"id":"W8","item":"环线粗细/俯视可见性","truth":"粗圈粗线、其余细线；俯视无短竖线/子午线",
  "before":"四环同粗 + 8 短竖线","ours":"widths=[1.1,1.1,1.8,1.0] + view=top 屏蔽",
  "measure":"lid_lines 源码宽度表与 view 分支（R40 可见性）"}]

C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
add("Z4-1 偏差清單每條可測",len(V)==8 and all("measure" in v and "truth" in v and "ours" in v for v in V),
    count=len(V),ids=[v["id"] for v in V])
# 四环半径
rings=[D["lid_seat_r"],D["lid_seat_r"]*D["lid_top_ratio"],D["lid_inner_r"],D["knob_r"]]
truth=[C1["rings_mm"]["rim"],C1["rings_mm"]["coarse"],C1["rings_mm"]["inner"],C1["rings_mm"]["knob"]]
err=[abs(a-b) for a,b in zip(rings,truth)]
add("Z4-2 四環半徑對齊",len(G.CIRCLES)==4 and max(err)<0.15,
    ours=[round(v,3) for v in rings],truth=truth,max_err=round(max(err),4),
    circle_count=len(G.CIRCLES),measure="盖板下/上沿 + 粗圈 + 内圈 + 珠钮纬圈")
add("Z4-3 比例與厚度",abs(D["lid_top_ratio"]-C1["coarse_over_rim"])<1e-6
    and abs(D["lid_inner_r"]/D["lid_seat_r"]-C1["inner_over_rim"])<0.01
    and abs((D["lid_top_z"]-D["lid_seat_z"])-C2["plate_thickness_mm"])<1e-3,
    coarse_ratio=D["lid_top_ratio"],inner_ratio=round(D["lid_inner_r"]/D["lid_seat_r"],4),
    plate_thickness=round(D["lid_top_z"]-D["lid_seat_z"],3),
    inner_ratio_truth=C1["inner_over_rim"],plate_truth=C2["plate_thickness_mm"])
add("Z4-4 珠鈕兩視中值與球心",abs(D["knob_r"]-(C1["rings_mm"]["knob"]+C2["knob_r_mm"])/2)<1e-3
    and abs(D["knob_z"]-(D["lid_seat_z"]+C2["knob_center_above_lid_mm"]))<1e-3,
    ours_r=D["knob_r"],front_r=C2["knob_r_mm"],top_r=C1["rings_mm"]["knob"],
    two_view_gap=round(abs(C2["knob_r_mm"]-C1["rings_mm"]["knob"]),3),
    knob_center_z=D["knob_z"],above_lid=round(D["knob_z"]-D["lid_seat_z"],3),
    truth_above=C2["knob_center_above_lid_mm"],note="两视口径差 0.078mm 如实记录，取中值")
# 整球
mer=G.KNOB[:12];lat=G.KNOB[12:]
zs=[p[2] for L in mer for p in L]
add("Z4-5 珠鈕為整球",len(mer)==12 and len(lat)==3
    and abs(min(zs)-(D["knob_z"]-D["knob_r"]))<1e-6
    and abs(max(zs)-(D["knob_z"]+D["knob_r"]))<1e-6,
    meridians=len(mer),latitudes=len(lat),south=round(min(zs),3),north=round(max(zs),3),
    expected_south=round(D["knob_z"]-D["knob_r"],3),expected_north=round(D["knob_z"]+D["knob_r"],3))
# 双孔
holes=G.VENT_HOLES
def ring_extent(h,ax):return float(h[:,ax].max()-h[:,ax].min())
add("Z4-6 側視雙孔",len(holes)==2
    and all(abs(ring_extent(h,0))<1e-9 for h in holes)   # 环平面 YZ（x 恒定）
    and all(abs(ring_extent(h,1)-2*D["lid_vent_hole_r"])<1e-6 for h in holes)
    and abs(abs(holes[0][0,1]-holes[1][0,1])/2-D["lid_vent_hole_dx"])<0.05,
    count=len(holes),plane="YZ",dx=D["lid_vent_hole_dx"],r=D["lid_vent_hole_r"],z=D["lid_vent_hole_z"],
    derived_x=round(float(holes[0][0,0]),3),
    note="x 由肩面收窄公式派生，非新增器物尺寸；归属歧义见 C3")
# 三视同源与可见性
src=(ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8")
vis=("view==\"top\"" in src and "widths=[1.1,1.1,1.8,1.0]" in src
     and "view=key" in src)
ln={v:len(G.lid_lines(G.VIEWS[v],1,(0,0),view=v)) for v in ["front","side","top","iso"]}
add("Z4-7 三視同源與可見性",vis and all(n>=7 for n in ln.values())
    and jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
    lines_per_view=ln,view_branch=vis,
    note="四台相机共用 CIRCLES/KNOB/VENT_HOLES；俯视屏蔽子午线与短竖线（R40）")
# 冻结区
frozen={"spout_root_half_y":13.333,"spout_root_half_h":17.953,
 "shoulder_z":81.64,"chamfer":19.87,"corner_round":12.0,
 "vector_grip_rings":32}
handed5={"plaque_half_w":6.53,"plaque_half_h":25.512}  # R45 延续：Z5 承接后的合法值
fok=(all(abs(D[k]-v)<1e-6 for k,v in frozen.items())
     and all(abs(D[k]-v)<1e-6 for k,v in handed5.items()))
add("Z4-8 Z1/Z2/Z3/Z5 凍結",fok
    and jl("runs/vector_sop/z1_ellipse_state.json")["all_pass"]
    and jl("runs/vector_sop/z2_state.json")["all_pass"]
    and jl("runs/vector_sop/z3_zone_state.json")["all_pass"]
    and exists("docs/自在燒壺_第十二步_銘牌核心區.md"),
    frozen=frozen,handed_over_to_Z5=handed5,
    note="只改 Z4；椭圆接触面/提梁/壶身一项未动；铭牌两键属 Z5，step-12 由 Z5 从 S1 重新审核并合法反哺（R45 交接链，仍逐项比对）")
# 既有门（无回指）
gates={"z1":jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
 "z2":jl("runs/vector_sop/z2_state.json")["all_pass"],
 "z3":jl("runs/vector_sop/z3_zone_state.json")["all_pass"],
 "cognition":jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"],
 "position":jl("runs/vector_sop/z1_position_state.json")["all_pass"],
 "ellipse":jl("runs/vector_sop/z1_ellipse_state.json")["all_pass"],
 "structure":jl("runs/vector_sop/z3_structure_state.json")["all_pass"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"],
 "fit100":jl("runs/wireframe/prajna_fit_100.json")["all_pass"]}
add("Z4-9 既有門未破壞（無回指）",all(gates.values()),gates=gates)
# 证据
svgs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.svg"))
pngs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.png"))
add("Z4-10 三審核面與重出證據",exists("scripts/z4_lid_measure.py")
    and exists("runs/vector_sop/z4_lid_measurement.json")
    and exists("docs/自在燒壺_第十一步_蓋座珠鈕核心區.md")
    and len(svgs)==3 and len(pngs)==3,
    evidence=["scripts/z4_lid_measure.py","scripts/prajna_3d_views.py",
      "scripts/z4_zone_gate.py","docs/自在燒壺_第十一步_蓋座珠鈕核心區.md"],
    svgs=[p.name for p in svgs],pngs=len(pngs))
add("Z4-11 S3 單變量且基準穩定",abs(B-120)<1e-9 and abs(H0-108)<1e-9
    and D.get("spout_form_3d")=="circular_section_sweep"
    and len(G.BASE)==8*(D["edge_steps"]+D["corner_steps"])
    and bool(np.isfinite(np.concatenate(G.CIRCLES)).all()),
    base_B=B,base_H0=H0,changed_keys=list(BEFORE.keys()),
    note="B/H0 与 Z3 轮廓点数不变；Z4 只改 5 个已有键 + 4 个 Z4 结构键")
add("Z4-12 跨區反哺已承接",abs(D["lid_seat_r"]-37.35)>1.5
    and "跨区反哺" in D.get("z4_lid_note",""),
    note="step-10 由 Z3 的 V7 把 lid_seat_r 44→37.35 属跨区反哺，本轮 Z4 从 S1 重新审核并承接（R44 分区归属）")

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={"S0 真源聲明與分區":{"pass":exists("runs/vector_sop/z4_lid_measurement.json") and len(M["aspects"])==3},
 "S1 審核對照":{"pass":len(V)==8 and C["Z4-1 偏差清單每條可測"]["pass"]},
 "S2 區測量":{"pass":exists("scripts/z4_lid_measure.py") and exists("runs/vector_sop/crops_z4lid/俯視_同心圓.png")},
 "S3 單變量重繪":{"pass":len(G.CIRCLES)==4 and len(G.VENT_HOLES)==2 and len(G.KNOB)==15},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-11","name":"Z4 盖座/珠钮核心区门 · 从 S1 重新起步",
 "user_guidance":M["user_guidance"],"deviations":V,"checks":C,"passed":P,"total":TOT,
 "all_pass":P==TOT,"steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "current_zone":"Z4","next_zone":"Z5" if ALL else None,
 "verifier_fixes":["Z4-12 判据用繁体『跨區反哺』而 dna note 为简体『跨区反哺』→ 统一为实际落盘字符串（简繁编码不一致，非语义错误）",
   "径向直方图排除 |sinθ|<0.32 的提梁横带；77/131/254px 虚线/噪声排除",
   "俯视单元屏蔽子午线与盖板短竖线（测量对象/可见性定义修正，R40）",
   "knob_z 语义由『半球顶参考』改为『球心 z』，dna 加 note 防文字层矛盾"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；5 个已有键由真源反哺、4 个 Z4 结构键为"
   "由真源测量反哺的概念级设计值，非工程尺寸；双孔归属存疑（盖面透气孔/肩面装饰孔），"
   "与俯视挂耳孔不重合，按概念示意登记不强行判定工艺功能；"
   "珠钮两视口径差 0.078mm 取中值；俯视 45° 棱面线为实线而真源为虚线（属 Z3 语言，未动）；"
   "三栏缩放不自洽按各自归一；Z1 凸出残差 TASK-087 仍挂起、Z1/Z2/Z3 遗留差距仍在"}
(OUT/"z4_zone_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}","next_zone":R["next_zone"],
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
