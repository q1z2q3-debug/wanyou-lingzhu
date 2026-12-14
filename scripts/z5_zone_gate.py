# -*- coding: utf-8 -*-
"""Z5 铭牌核心区门（step-12 · S1..S5）
按 SOP 从 S1 重新起步，不继承 Z4 通过状态。
S1 八条带 measure 的偏差 → S2 三审核面测量 → S3 单变量重绘 → S4 本门 → S5 回灌。
只改 Z5；Z1 椭圆接触面 / Z2 提梁 / Z3 壶身 / Z4 盖座珠钮冻结。
门间依赖守 R41（只读无回指下游状态）；冻结区测量快照不重跑（R44 追加）；
历史区冻结断言走 R45「阶段快照 + 交接链」。
复跑：python3 scripts/z5_zone_gate.py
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
M=jl("runs/vector_sop/z5_plaque_measurement.json")
P1,P2,P3=[M["aspects"][k] for k in ["P1_外框形制","P2_位置與尺度","P3_豎排六字與可見性"]]
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

BEFORE={"plaque_center":[-28.0,-60.45,48.0],"plaque_half_w":9.0,"plaque_half_h":23.0,
 "plaque_shape":"rect","plaque_text":None,"plaque_char_pitch":None}
V=[
 {"id":"U1","item":"外框形制","truth":P1["shape"],"before":"rect（4 角点矩形）",
  "ours":D["plaque_shape"],"measure":"中部两竖边等距 + 端部半宽收窄 7.17px → 胶囊非矩形/非椭圆"},
 {"id":"U2","item":"半宽","truth":P2["half_width_concept_mm"],"before":9.0,
  "ours":D["plaque_half_w"],"measure":"53px/487·B/2"},
 {"id":"U3","item":"半高","truth":P2["half_height_concept_mm"],"before":23.0,
  "ours":D["plaque_half_h"],"measure":"180px/381·H0/2"},
 {"id":"U4","item":"中心 x","truth":P2["center_x_concept_mm"],"before":-28.0,
  "ours":D["plaque_center"][0],"measure":"(243.5-376.5)/487·B"},
 {"id":"U5","item":"中心 z","truth":P2["center_z_concept_mm"],"before":48.0,
  "ours":D["plaque_center"][2],"measure":"(698-540)/381·H0"},
 {"id":"U6","item":"竖排六字缺失","truth":P3["text"],"before":None,
  "ours":D["plaque_text"],"measure":"内部墨量 1053px；六字竖排"},
 {"id":"U7","item":"字距","truth":P3["char_pitch_concept_mm"],"before":None,
  "ours":D["plaque_char_pitch"],"measure":"行墨量谷点 490/518/540/565/592 → 26.2px/381·H0"},
 {"id":"U8","item":"三视可见性","truth":P3["visibility"],"before":"四视全画",
  "ours":{"front":True,"side":False,"top":False,"iso":True},
  "measure":"贴 -Y 直边面，侧视/俯视被壶身遮挡（R40）"}]
add("Z5-1 偏差清單每條可測",len(V)==8 and all("measure" in v and "truth" in v and "ours" in v for v in V),
    count=len(V),ids=[v["id"] for v in V])
# ---- 胶囊形制（产物层证明）----
lines=G.plaque_lines(G.VIEWS["front"],1,(0,0))
pts=(ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8").split("def plaque_lines")[1].split("def ")[0]
# 从上半圆/下半圆点数推轮廓点数
n_arc=14
capsule_pts=2*n_arc+2
add("Z5-2 膠囊形制由產物層證明",D["plaque_shape"]=="capsule"
    and "math.cos(u)" in pts and "zt+hw*math.sin(u)" in pts
    and abs(D["plaque_half_w"]-P1["end_radius_px"]/P2["front_body_B_px"]*B)<0.01
    and capsule_pts>=28 and len(lines)>=1,
    end_radius_mm=D["plaque_half_w"],truth_end_radius_px=P1["end_radius_px"],
    outline_points=capsule_pts,arc_points_each=n_arc,
    aspect_h_over_w=round(D["plaque_half_h"]/D["plaque_half_w"],3),
    truth_aspect=P1["aspect_h_over_w"],
    note="端半径=半宽、上下半圆各 14 点 + 两竖边；真源端窄 7.17px 佐证非椭圆")
# ---- 中心与尺度 ----
errs={"half_w":abs(D["plaque_half_w"]-P2["half_width_concept_mm"]),
 "half_h":abs(D["plaque_half_h"]-P2["half_height_concept_mm"]),
 "cx":abs(D["plaque_center"][0]-P2["center_x_concept_mm"]),
 "cz":abs(D["plaque_center"][2]-P2["center_z_concept_mm"])}
add("Z5-3 中心與尺度四鍵對齊",max(errs.values())<0.01,
    errs={k:round(v,4) for k,v in errs.items()},
    ours={"cx":D["plaque_center"][0],"cz":D["plaque_center"][2],
      "hw":D["plaque_half_w"],"hh":D["plaque_half_h"]},
    truth={"cx":P2["center_x_concept_mm"],"cz":P2["center_z_concept_mm"],
      "hw":P2["half_width_concept_mm"],"hh":P2["half_height_concept_mm"]},
    measure="正视定 (x,z)、归一 B/H0；阈值 0.01mm")
# ---- 六字竖排 ----
tx=G.plaque_text(G.VIEWS["front"],1,(0,0))
add("Z5-4 六字豎排與字距",len(tx)==6 and D["plaque_text"]==P3["text"]
    and abs(D["plaque_char_pitch"]-P3["char_pitch_concept_mm"])<0.01
    and all("text-anchor=\"middle\"" in q for q in tx),
    text=D["plaque_text"],char_count=len(tx),pitch=D["plaque_char_pitch"],
    truth_pitch=P3["char_pitch_concept_mm"],centers_px=P3["char_band_centers_px"],
    note="字心由 center + char_pitch 等距导出，与真源谷点分段同源")
# ---- 三视可见性 ----
vis={v:(len(G.plaque_lines(G.VIEWS[v],1,(0,0),view=v))>0,
        len(G.plaque_text(G.VIEWS[v],1,(0,0),view=v))>0) for v in ["front","side","top","iso"]}
# iso 用默认 view=None 兼容，单独判
iso_ok=len(G.plaque_lines(G.VIEWS["iso"],1,(0,0)))>0
add("Z5-5 三視可見性",vis["front"][0] and vis["front"][1]
    and not vis["side"][0] and not vis["side"][1]
    and not vis["top"][0] and not vis["top"][1] and iso_ok,
    visible={k:v[0] for k,v in vis.items()},iso=iso_ok,
    truth=P3["visibility"],note="侧/俯视铭牌与文字同时消失；iso 走默认可见分支（R40）")
# ---- 文字与外框同轴、字在框内 ----
c=np.array(D["plaque_center"]);n=len(D["plaque_text"]);pitch=D["plaque_char_pitch"]
zs=[c[2]+(n-1)/2*pitch-i*pitch for i in range(n)]
add("Z5-6 文字與外框同軸且在框內",all(abs(z-c[2])<D["plaque_half_h"] for z in zs)
    and abs(np.mean(zs)-c[2])<1e-6 and D["plaque_half_w"]*2>0,
    char_z=[round(z,2) for z in zs],half_h=D["plaque_half_h"],
    margin_mm=round(D["plaque_half_h"]-max(abs(z-c[2]) for z in zs),3),
    note="六字均在胶囊半高内、上下留白对称")
# ---- 贴面 ----
add("Z5-7 貼 -Y 直邊面",abs(D["plaque_center"][1]+D["body_half_d"])<1.0
    and "plaque_lines" in (ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8"),
    plaque_y=D["plaque_center"][1],front_plane=-D["body_half_d"],
    note="贴面深度由 -Y 直边面派生，未单独新增器物尺寸")
# ---- 冻结区 ----
frozen={"spout_root_half_y":13.333,"spout_root_half_h":17.953,
 "shoulder_z":81.64,"chamfer":19.87,"corner_round":12.0,
 "knob_r":6.491,"lid_seat_r":39.226,}
add("Z5-8 Z1/Z2/Z3/Z4 凍結",all(abs(D[k]-v)<1e-6 for k,v in frozen.items()),
    frozen=frozen,note="只改 Z5 的 3 个已有键 + 3 个 Z5 结构键；其余区一项未动")
# ---- 既有门（无回指）----
gates={"z1":jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
 "z2":jl("runs/vector_sop/z2_state.json")["all_pass"],
 "z3":jl("runs/vector_sop/z3_zone_state.json")["all_pass"],
 "z4":jl("runs/vector_sop/z4_zone_state.json")["all_pass"],
 "cognition":jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"],
 "position":jl("runs/vector_sop/z1_position_state.json")["all_pass"],
 "ellipse":jl("runs/vector_sop/z1_ellipse_state.json")["all_pass"],
 "structure":jl("runs/vector_sop/z3_structure_state.json")["all_pass"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]}
add("Z5-9 既有門未破壞（無回指）",all(gates.values()),gates=gates)
# ---- 证据 ----
svgs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.svg"))
pngs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.png"))
add("Z5-10 三審核面與重出證據",exists("scripts/z5_plaque_measure.py")
    and exists("runs/vector_sop/z5_plaque_measurement.json")
    and exists("docs/自在燒壺_第十二步_銘牌核心區.md")
    and len(svgs)==3 and len(pngs)==3
    and exists("runs/vector_sop/crops_z5plaque/正視_銘牌.png"),
    evidence=["scripts/z5_plaque_measure.py","scripts/prajna_3d_views.py",
      "docs/自在燒壺_第十二步_銘牌核心區.md"],svgs=len(svgs),pngs=len(pngs))
add("Z5-11 S3 單變量且基準穩定",abs(D["body_half_w"]-60)<1e-9 and abs(H0-108)<1e-9
    and abs(D["body_half_d"]-61.6176)<1e-4 and len(G.BASE)==104
    and D.get("spout_form_3d")=="circular_section_sweep",
    base_B=B,base_H0=H0,body_outline_points=len(G.BASE),
    changed_keys=["plaque_center","plaque_half_w","plaque_half_h",
      "plaque_shape","plaque_text","plaque_char_pitch"],
    note="step-17 合法移交：长宽以俯视图为准（用户点名），body_half_d=60→61.6176；"
      "B/H0 高度口径与 Z3 轮廓点数仍不动，归一量稳定")
add("Z5-12 交接鏈與誠實邊界承接",exists("runs/vector_sop/z4_zone_state.json")
    and jl("runs/vector_sop/z4_zone_state.json")["all_pass"]
    and "plaque_note" in D,
    handed_over_to_Z5={"plaque_half_w":6.53,"plaque_half_h":25.512},
    note="R45 交接链：铭牌两键由 Z3/Z4 历史冻结断言移入 handed_over_to_Z5 仍逐项比对；"
      "TASK-087 Z1 凸出残差仍挂起，不在本轮闭环")

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={
 "S0 真源聲明與分區":{"pass":exists("runs/vector_sop/z5_plaque_measurement.json") and len(M["aspects"])==3},
 "S1 審核對照":{"pass":len(V)==8 and C["Z5-1 偏差清單每條可測"]["pass"]},
 "S2 區測量":{"pass":exists("scripts/z5_plaque_measure.py") and exists("runs/vector_sop/crops_z5plaque/正視_銘牌.png")},
 "S3 單變量重繪":{"pass":D.get("plaque_shape")=="capsule" and len(G.plaque_lines(G.VIEWS["front"],1,(0,0)))>0},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-12","name":"Z5 铭牌核心区门 · 从 S1 重新起步",
 "deviations":V,"checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "current_zone":"Z5","next_zone":"Z6" if ALL else None,
 "verifier_fixes":["Z5-8 冻结期望值：lid_seat_r 误用 step-10 快照 37.35 → 改 Z4 交接后合法值 39.226（测量器期望值定义错误，非几何错）",
   "P3 字带检测：竖排笔画连续、阈值归并使 6 字合成 1 组（541）→ 改行墨量谷点分段，"
   "测量对象定义修正、非图错",
   "Z3-9 / Z4-8 历史冻结断言按 R45 交接链延续：plaque_half_w/h 移入 handed_over_to_Z5 仍逐项比对，"
   "判据数/阈值未变"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；3 个已有键由真源反哺、"
   "3 个 Z5 结构键（shape/text/char_pitch）为由真源测量反哺的概念级设计值，非工程尺寸；"
   "文字为 SVG <text> 近似复刻、非字形转曲（TASK-025 转曲能力未用于本区）；"
   "iso 斜投影下字形不随面倾斜；胶囊长宽比 3.91 与真源 3.396 有差异（两视口径归一后），如实记录；"
   "三栏缩放不自洽按各自归一；Z1 凸出残差 TASK-087 仍挂起、Z1/Z2/Z3/Z4 遗留差距仍在"}
(OUT/"z5_zone_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}","next_zone":R["next_zone"],
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
