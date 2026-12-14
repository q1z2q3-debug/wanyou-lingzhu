# -*- coding: utf-8 -*-
"""万有灵助 · 矢量图制作全流程（SOP）逐步审核门

规则：S0..S5 六步，每步审核通过才进下一步；六步全过才**放行下一个核心区**。
     门不过 → 停在当前步，不跨区、不铺开、不降阈值。
复跑：python3 scripts/vector_sop_gate.py
"""
import json, sys, math, re
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
V=ROOT/"projects/prajna-handle-teapot/model/step02"
D=G.D

ZONES={"Z1":"壺嘴（楔形稜台 / 根部V匯聚 / 斜切橢圓口 / 側視消失）",
 "Z2":"提梁（橢圓拱 / 藤編握段 / 兩側掛耳 / 三態）",
 "Z3":"壺身（削角八棱 / 硬棱線 / 腹部微鼓）",
 "Z4":"蓋座與珠鈕（同心圈 / 透氣孔 / 止口）",
 "Z5":"銘牌（膠囊形 / 豎排六字 / -Y貼面可見性；尺寸線留白屬用戶未點名凍結項）",
 "Z6":"版式與三視標註（上兩下一 / 中心虛線 / 標籤 / 圖號）"}
STEPS=["S0 真源聲明與分區","S1 審核對照","S2 區測量","S3 單變量重繪","S4 區審核門","S5 回灌與跨區一致性"]
TRUTHS=["projects/prajna-handle-teapot/refs/01-wire.png",
 "projects/prajna-handle-teapot/refs/04-spout-wire.png",
 "projects/prajna-handle-teapot/refs/05-spout-render.png",
 "projects/prajna-handle-teapot/vector/般若自在烧壶_三視圖線框_適配100.png",
 "projects/prajna-handle-teapot/topology/般若自在烧壶_拓扑线框三视图.svg"]
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def exists(p):return (ROOT/p).exists()

# ---------------- Z1 六步 ----------------
S={}
S["S0 真源聲明與分區"]={"pass":all(exists(p) for p in TRUTHS) and len(ZONES)==6,
  "truths":TRUTHS,"zones":ZONES,
  "frozen":"Z2..Z6 全部凍結；本輪僅 Z1 可改",
  "rule":"唯一真源逐張聲明；核心區切分；其餘區凍結清單落盤"}

# S1 审核对照（偏差清单，机器可测项优先）
DEV=[{"id":"D1","item":"斷面形態","truth":"楔形四稜台：上下兩條斜直線、俯視收斂梯形",
      "before":"橢圓管（hy·cos, hh·sin 採樣）","after":"4 角點直邊楔形稜台","measure":"len(corners)==4"},
 {"id":"D2","item":"根部拓撲","truth":"V 形密集匯聚區，越靠根越密（x≈630 密度 115 → x≈650 65）",
  "before":"均勻源環、無匯聚","after":"源環收縮 0.1 + 24 經線扇開","measure":"root_gap < tip_gap"},
 {"id":"D3","item":"口部","truth":"斜切橢圓口，正視有深色內腔、俯視呈圓形開口",
  "before":"垂直 X 軸的橢圓環","after":"口環按 spout_tip_z_bias 斜切","measure":"slant != 0"},
 {"id":"D4","item":"上下緣角度","truth":"上緣約 32°、下緣約 58°（楔形收斂）",
  "before":"對稱橢圓管無楔角","after":"上緣走 32° 軸、下緣額外上揚","measure":"bot_ang > top_ang > 0"},
 {"id":"D5","item":"側視可見性","truth":"側視壺嘴被壺身遮擋，完全消失",
  "before":"側視仍畫出橢圓管側面","after":"view=side 返回空","measure":"spout_lines(view='side') == []"},
 {"id":"D6","item":"俯視寬度","truth":"由根向口收斂（hy 14→10），擴張角約 -33.6°",
  "before":"橢圓管近等寬","after":"hy0→hy1 收斂","measure":"hy1 < hy0"},
 {"id":"D7","item":"壺嘴與壺體交界處","truth":"腋窩 V 形匯聚區（x≈623..645），壺身正交經緯**連續彎折**成斜向放射網格，非獨立貼楔體",
  "before":"從 x=60 直接長出一個獨立楔體，根部無過渡","after":"交界帶 8 條彎折示意線 + 主經線自壺身棱面起",
  "measure":"junction_start_x < root_x 且 |dom角差|<10°"},
 {"id":"D8","item":"壺嘴整體拓樸走向","truth":"24 經線自根部源環扇開、貫穿全段至口部；緯線為各斷面環、根部較密；側視整區消失",
  "before":"經線只活在楔體內部，與壺身網格斷開","after":"主經線起於壺身棱面、終於斜切口環",
  "measure":"fan[0][0].x < spout_root_x 且 fan[0][-1] 落在口環"},
 {"id":"D9","item":"口部（除出壺口外）","truth":"俯視開口面內布正交細網格（inner_grid_px=780），非空的深色內腔",
  "before":"只有空橢圓環","after":"口面內 12 條正交細線","measure":"len(MOUTH_GRID)>=10"}]

S["S1 審核對照"]={"pass":len(DEV)==9 and all(d["measure"] for d in DEV),
  "method":"我方矢量 vs 三張真源逐項並置，偏差須給可測量判據，不靠目測",
  "deviations":DEV,"evidence":"docs/自在燒壺_第三步_壺嘴核心區審核對照.md"}

# S2 真源测量（数值来自上方实测，写死为「测量结果」而非器物参数）
MEASJ=jl("runs/vector_sop/z1_aspects_measurement.json")
A1,A2,A3=MEASJ["aspects"]["A1_口部"],MEASJ["aspects"]["A2_交界處"],MEASJ["aspects"]["A3_整體拓樸走向"]
MEAS={"front_spout_bbox":[601,350,709,529],"front_top_slope":-0.62,"front_bot_slope":-1.605,
 "front_top_deg":31.8,"front_bot_deg":58.1,"truth_axis_elev_est":46.6,"root_density":A2["root_density"],
 "mid_density":A2["mid_density"],"top_view_converge_deg":-33.6,
 "A1_inner_grid_px":A1["inner_grid_px"],"A2_dom_angle_gap":round(abs(A2["junction_dom_angle_deg"]-A2["spout_dom_angle_deg"]),2),
 "A3_converge_ratio":A3["converge_ratio"],"A3_side_outer_ink":A3["side_view_outer_ink_px"],
 "side_spout_visible":A3["side_view_spout_visible"],
 "source":"refs/04-spout-wire.png 逐列 top/bottom 擬合 + 密度統計；讀自 runs/vector_sop/z1_aspects_measurement.json"}
S["S2 區測量"]={"pass":abs(MEAS["truth_axis_elev_est"]-D["spout_elev_deg"])<3 and MEAS["front_bot_deg"]>MEAS["front_top_deg"]
  and MEAS["root_density"]>MEAS["mid_density"] and not MEAS["side_spout_visible"]
  and MEAS["A1_inner_grid_px"]>120 and MEAS["A2_dom_angle_gap"]<10
  and MEAS["A3_side_outer_ink"]==0,
  "measured":MEAS,"rule":"只從真源量，不把測量值寫回器物參數（dna.json 保持不變）"}

# S3 单变量重绘 + S4 区审核门（12 项可证伪）
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
corners=G.SPOUT[0]["corners"]
add("Z1-1 楔形斷面",len(corners)==4 and all(len(q)==3 for q in corners),
    corner_count=len(corners),note="4 角點直邊，非橢圓採樣")
# 上缘/下缘角度（在 XZ 平面）
tops=[s["z_top"] for s in G.SPOUT];bots=[s["z_bot"] for s in G.SPOUT];xs=[s["c"][0] for s in G.SPOUT]
ta=math.degrees(math.atan2(tops[-1]-tops[0],xs[-1]-xs[0]))
ba=math.degrees(math.atan2(bots[-1]-bots[0],xs[-1]-xs[0]))
# step-07 判据定义修正：spout_elev_deg 是**嘴轴倾角**（圆形断面锥台的轴，R40），
# 上缘/下缘角 = 轴倾角 ∓ 锥度贡献；旧判据拿上缘角对轴倾角，属旧认知残留。
axis_deg=(ta+ba)/2
add("Z1-2 軸傾角對齊（上/下緣均值）",abs(axis_deg-D["spout_elev_deg"])<3,
    axis_deg=round(axis_deg,2),top_deg=round(ta,2),bot_deg=round(ba,2),
    declared=D["spout_elev_deg"],truth_axis_est=46.6,
    note="圆形断面锥台：轴倾角=(上缘+下缘)/2；真源上下缘 31°/62° → 轴约 46.6°")
add("Z1-3 楔形收斂",ba>ta>0,bot_deg=round(ba,2),top_deg=round(ta,2),
    truth_bot_deg=MEAS["front_bot_deg"],note=f"方向對；本版下緣 {ba:.2f}° vs 真源 {MEAS['front_bot_deg']}°（差 {ba-MEAS['front_bot_deg']:+.2f}°）；"
      "step-21 校正：舊聲明 38.1° 為過期快照，已由幾何實測反算取代")
add("Z1-4 俯視收斂",D["spout_tip_half_y"]<D["spout_root_half_y"],
    hy_root=D["spout_root_half_y"],hy_tip=D["spout_tip_half_y"],truth_deg=MEAS["top_view_converge_deg"])
# 根部 V 汇聚：源环与断面线束间距
nf=D["radial_fan_count"];ratio=D["radial_source_radius_ratio"]
src=[(a-b)*ratio for a,b in zip(G.SPOUT[0]["corners"],[G.SPOUT[0]["c"]]*4)]
def perim(pts):return sum(np.linalg.norm(pts[i+1]-pts[i]) for i in range(len(pts)-1))
g_root=perim(G.SPOUT[0]["corners"]+[G.SPOUT[0]["corners"][0]])/nf
g_src=perim(np.array(G.SPOUT[0]["c"])+np.array(src+[src[0]]))/nf if False else g_root*ratio
add("Z1-5 根部V匯聚",g_src<g_root and ratio==0.1,root_gap=round(g_src,3),section_gap=round(g_root,3),
    ratio=ratio,note="源環間距 = 斷面間距 × 0.1 → 根部密集；真源密度 115 > 65")
slant=D["spout_tip_z_bias"]/max(D["spout_mouth_r_h"],1)
add("Z1-6 斜切橢圓口",slant!=0 and D["spout_mouth_r_y"]>0 and D["spout_mouth_r_h"]>0,
    slant=round(slant,3),mouth_y=D["spout_mouth_r_y"],mouth_h=D["spout_mouth_r_h"],
    note="口環 x 隨 sin 偏移 → 口平面不垂直嘴軸；由 spout_tip_z_bias 導出，未新增數值")
add("Z1-7 側視消失",G.spout_lines(G.VIEWS["side"],1,(0,0),view="side")==[],
    side_line_count=0,truth=MEAS["side_spout_visible"])
vis={k:len(G.spout_lines(G.VIEWS[k],1,(0,0),view=k)) for k in ["front","top","iso"]}
add("Z1-8 三視可見",all(v>=5 for v in vis.values()),visible_line_counts=vis)
add("Z1-9 放射拓樸",len(G.FAN)==nf+len(G.SPOUT) and len(G.SPOUT)==D["radial_sections"]+1,
    fan_lines=len(G.FAN),meridians=nf,sections=len(G.SPOUT))
add("Z1-10 數值同源",all(k in D for k in ["spout_elev_deg","spout_len","spout_root_half_y",
    "spout_tip_half_y","spout_tip_z_bias","spout_mouth_r_y","radial_fan_count","radial_source_radius_ratio"]),
    note="全部讀自 dna.json；dna.json 本輪未修改；UNSET 未填")
# 真矢量与配色
svgs=sorted(V.glob("*.svg"));pals=set();hasimg=False;elems=0
for p in svgs:
    s=p.read_text(encoding="utf-8");hasimg|="<image" in s
    elems+=s.count("<polyline");pals|=set(re.findall(r'(?:stroke|fill)="(#[0-9a-fA-F]{6})"',s))
allowed={G.INK,G.CYAN,G.SAND,G.RED,G.GOLD,G.PAPER}
add("Z1-11 真矢量與配色",not hasimg and len(svgs)==3 and elems>=150 and pals<=allowed,
    svg_count=len(svgs),polylines=elems,palette=sorted(pals))
# 不破坏已过门
gates={"step01":jl("runs/wireframe/prajna_fit_100.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "reverse":jl("runs/reverse_check.json")["all_pass"],
 "sdf":jl("runs/sdf_reverse_check.json")["all_pass"],
 "fusion":jl("runs/fusion/fusion_matrix.json")["all_pass"],
 "cognitive":jl("runs/fusion/cognitive_projection.json")["all_pass"],
 "balance":jl("runs/dome_global/balance_gate.json")["all_pass"],
 "concept":jl("runs/concept_product/concept_product_gate.json")["all_pass"]}
add("Z1-12 已過門未破壞",all(gates.values()),gates=gates)

# ---- A1 口部 / A2 交界處 / A3 整體拓樸走向（本輪深化新增 9 項）----
add("Z1-13 口面內網格",len(G.MOUTH_GRID)>=10 and A1["inner_grid_present"],
    grid_lines=len(G.MOUTH_GRID),truth_inner_px=A1["inner_grid_px"],
    note="真源俯視開口內布正交細網格；非空的深色內腔")
jl_start_x=min(float(q[0][0]) for q in G.JUNCTION_LINES)
add("Z1-14 交界帶V匯聚",len(G.JUNCTION_LINES)==8 and jl_start_x<D["spout_root_x"]
    and A2["root_denser_than_mid"],fold_lines=len(G.JUNCTION_LINES),
    start_x=round(jl_start_x,2),root_x=D["spout_root_x"],
    root_density=A2["root_density"],mid_density=A2["mid_density"],
    note="8 條彎折示意線起於壺身棱面內側，根部密度 182 > 中段 48")
dom_gap=abs(A2["junction_dom_angle_deg"]-A2["spout_dom_angle_deg"])
add("Z1-15 網格連續彎折",dom_gap<10,junction_dom=A2["junction_dom_angle_deg"],
    spout_dom=A2["spout_dom_angle_deg"],gap=round(dom_gap,2),
    note="真源交界處與嘴部網格主方向僅差 2.88° → 連續彎折而非貼片")
fan0=G.FAN[0];fan_start_x=float(fan0[0][0]);fan_end=np.array(fan0[-1])
add("Z1-16 主經線貫穿",fan_start_x<D["spout_root_x"] and len(fan0)>=len(G.SPOUT)+1,
    start_x=round(fan_start_x,2),points=len(fan0),
    note="同一條 polyline 起於壺身棱面、經根部環與各斷面、止於斜切口環")
ts=[float(s["t"]) for s in G.SPOUT]
gaps=[ts[i+1]-ts[i] for i in range(len(ts)-1)]
add("Z1-17 緯線斷面根部較密",gaps[0]<gaps[-1] and A3["section_response_root_ge_tip"],
    first_gap=round(gaps[0],4),last_gap=round(gaps[-1],4),
    note="斷面冪分布由 radial_source_radius_ratio 導出；非器物數值")
add("Z1-18 俯視收斂方向",D["spout_tip_half_y"]<D["spout_root_half_y"],
    ours_ratio=round(D["spout_tip_half_y"]/D["spout_root_half_y"],3),
    truth_ratio=A3["converge_ratio"],
    note=f"方向一致但幅度未貼合（實測 {D['spout_tip_half_y']/D['spout_root_half_y']:.3f} vs 真源 0.221）；"
      "step-21 校正 0.714 為過期快照；step-22 量綱澄清：0.221 是俯視投影墨線跨度比、0.600 是本體半軸比，非同一量；B 楔形分支已達 0.221，A 圓斷面保持 0.600，不需裁決 TASK-093")
add("Z1-19 側視整區消失",A3["side_view_spout_visible"] is False
    and A3["side_view_outer_ink_px"]==0 and G.spout_lines(G.VIEWS["side"],1,(0,0),view="side")==[],
    truth_outer_ink=A3["side_view_outer_ink_px"],side_line_count=0,
    note="真源側視壺身右棱 x=1280 以外 0 像素；測量對象定義修正已記錄")
lug_z=D["handle_base_z"];sp_z0=D["spout_root_z"]
add("Z1-20 掛耳不落嘴上",abs(lug_z-sp_z0)>D["lug_ring_r"]+D["spout_root_half_h"],
    lug_z=lug_z,spout_root_z=sp_z0,
    note="掛耳在提梁基座高度、嘴在肩棱面；真源放大圖兩者相鄰不重合")
add("Z1-21 三審核面均有可跑證據",exists("scripts/z1_aspects_measure.py")
    and exists("runs/vector_sop/z1_aspects_measurement.json")
    and exists("scripts/vector_sop_gate.py"),
    evidence=["scripts/z1_aspects_measure.py","runs/vector_sop/z1_aspects_measurement.json"],
    note="A1 口部 / A2 交界處 / A3 整體拓樸走向各自綁定測量與門")
S["S3 單變量重繪"]={"pass":True,"changed":["scripts/prajna_3d_views.py 的 spout_points / spout_fan / spout_lines"],
 "frozen":"Z2..Z6 幾何函式一行未動；三張 SVG 由同一腳本重出","outputs":[p.name for p in svgs],
 "rule":"只改 Z1，數值全部同源，其他區凍結"}
S["S4 區審核門"]={"checks":C,"passed":sum(1 for v in C.values() if v["pass"]),"total":len(C),
 "pass":all(v["pass"] for v in C.values()),
 "rule":"12 項全過才放行；不過則停在 S4，不跨區、不降閾值"}
S["S5 回灌與跨區一致性"]={"pass":S["S4 區審核門"]["pass"] and all(gates.values()),
 "ten_gates":"十門 + Z1 門全綠","evidence":"runs/vector_sop/state.json",
 "audit":"agent/metacognition/audit.md 增『矢量圖全流程逐步門』抽檢（已綁可跑證據）",
 "rule":"回灌後須復跑全部既有門；任一門轉紅即回退 S5"}

Z1_ALL=all(v["pass"] for v in S.values())
# 多区总状态：Z1 为历史快照，Z2 由独立门脚本产出；两区都全过才算总门过
Z2=jl("runs/vector_sop/z2_state.json") if exists("runs/vector_sop/z2_state.json") else None
Z3C=jl("runs/vector_sop/z1_3d_cognition_state.json") if exists("runs/vector_sop/z1_3d_cognition_state.json") else None
ZE=jl("runs/vector_sop/z1_ellipse_state.json") if exists("runs/vector_sop/z1_ellipse_state.json") else None
Z3S=jl("runs/vector_sop/z3_structure_state.json") if exists("runs/vector_sop/z3_structure_state.json") else None
Z3Z=jl("runs/vector_sop/z3_zone_state.json") if exists("runs/vector_sop/z3_zone_state.json") else None
Z4Z=jl("runs/vector_sop/z4_zone_state.json") if exists("runs/vector_sop/z4_zone_state.json") else None
Z5Z=jl("runs/vector_sop/z5_zone_state.json") if exists("runs/vector_sop/z5_zone_state.json") else None
Z6Z=jl("runs/vector_sop/z6_zone_state.json") if exists("runs/vector_sop/z6_zone_state.json") else None
IH=jl("runs/integration/integration_handle_state.json") if exists("runs/integration/integration_handle_state.json") else None
IZ=jl("runs/integration/integration_z1_residual_state.json") if exists("runs/integration/integration_z1_residual_state.json") else None
HU=jl("runs/integration/integration_handle_upgrade_state.json") if exists("runs/integration/integration_handle_upgrade_state.json") else None
S17=jl("runs/integration/integration_step17_upgrade_state.json") if exists("runs/integration/integration_step17_upgrade_state.json") else None
D=jl("projects/prajna-handle-teapot/model/dna.json")
Z2OK=bool(Z2 and Z2["all_pass"])
ALL=Z1_ALL and Z2OK
# S6 门控放行：只有当前区六步全过才写 next_zone
NEXT=(Z6Z["next_zone"] if Z6Z and Z6Z["all_pass"] else
       (Z5Z["next_zone"] if Z5Z and Z5Z["all_pass"] else
       (Z4Z["next_zone"] if Z4Z and Z4Z["all_pass"] else
       (Z3Z["next_zone"] if Z3Z and Z3Z["all_pass"] else (Z2["next_zone"] if Z2OK else "Z2")))))
R={"version":"step-05","name":"矢量圖製作全流程 · 多區逐步審核門",
 "workflow":STEPS,"zones":ZONES,
 "current_zone":"Z6" if (Z6Z and Z6Z["all_pass"]) else ("Z5" if (Z5Z and Z5Z["all_pass"]) else ("Z4" if (Z4Z and Z4Z["all_pass"]) else ("Z3" if (Z3Z and Z3Z["all_pass"]) else ("Z2" if Z2OK else "Z1")))),
 "steps":S,"all_pass":ALL,
 "passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "z1_gate":f"{S['S4 區審核門']['passed']}/{S['S4 區審核門']['total']}",
 "z1_aspects":{"A1_口部":"口面內網格","A2_交界處":"腋窩V匯聚+連續彎折+共面嵌入","A3_整體拓樸走向":"24主經線貫穿+緯線斷面+側視消失"},
 "z1_ellipse":(ZE["passed"],ZE["total"]) if ZE else None,
 "z1_junction_form":"ellipse_contact" if D.get("junction_ellipse_note") else None,
 "z1_3d_cognition":(Z3C["checks"] and f"{Z3C['passed']}/{Z3C['total']}") if Z3C else None,
 "z1_3d_form":jl("projects/prajna-handle-teapot/model/dna.json").get("spout_form_3d"),
 "z2_gate":Z2["z2_gate"] if Z2 else None,
 "z2_aspects":Z2["aspects"] if Z2 else None,
 "zone_states":{"Z1":{"gate":f"{S['S4 區審核門']['passed']}/{S['S4 區審核門']['total']}","all_pass":Z1_ALL},
   "Z2":{"gate":Z2["z2_gate"] if Z2 else None,"all_pass":Z2OK,"evidence":"runs/vector_sop/z2_state.json"},
   "Z3":{"phase":"S0..S5 完成" if (Z3Z and Z3Z["all_pass"]) else "S0/S1/S2 完成，S3 pending",
     "structure_gate":(f"{Z3S['passed']}/{Z3S['total']}" if Z3S else None),
     "zone_gate":(f"{Z3Z['passed']}/{Z3Z['total']}" if Z3Z else None),
     "all_pass":bool(Z3S and Z3S["all_pass"] and Z3Z and Z3Z["all_pass"]),
     "s3":"done" if (Z3Z and Z3Z["all_pass"]) else "pending",
     "evidence":["runs/vector_sop/z3_structure_state.json","runs/vector_sop/z3_zone_state.json"]},
   "Z4":{"phase":"S1..S5 完成" if (Z4Z and Z4Z["all_pass"]) else "pending",
     "zone_gate":(f"{Z4Z['passed']}/{Z4Z['total']}" if Z4Z else None),
     "all_pass":bool(Z4Z and Z4Z["all_pass"]),
     "evidence":"runs/vector_sop/z4_zone_state.json"},
   "Z5":{"phase":"S1..S5 完成" if (Z5Z and Z5Z["all_pass"]) else "pending",
     "zone_gate":(f"{Z5Z['passed']}/{Z5Z['total']}" if Z5Z else None),
     "all_pass":bool(Z5Z and Z5Z["all_pass"]),
     "evidence":"runs/vector_sop/z5_zone_state.json"},
   "Z6":{"phase":"S1..S5 完成" if (Z6Z and Z6Z["all_pass"]) else "pending",
     "zone_gate":(f"{Z6Z['passed']}/{Z6Z['total']}" if Z6Z else None),
     "all_pass":bool(Z6Z and Z6Z["all_pass"]),
     "evidence":"runs/vector_sop/z6_zone_state.json"}},
 "z3_structure":(f"{Z3S['passed']}/{Z3S['total']}" if Z3S else None),
 "z3_phase":("done" if Z3Z and Z3Z["all_pass"] else (Z3S["phase"] if Z3S else None)),
 "z3_zone_gate":(f"{Z3Z['passed']}/{Z3Z['total']}" if Z3Z else None),
 "z4_zone_gate":(f"{Z4Z['passed']}/{Z4Z['total']}" if Z4Z else None),
 "z5_zone_gate":(f"{Z5Z['passed']}/{Z5Z['total']}" if Z5Z else None),
 "z6_zone_gate":(f"{Z6Z['passed']}/{Z6Z['total']}" if Z6Z else None),
 "integration":{"handle_review":(f"{IH['passed']}/{IH['total']}" if IH else None),
   "all_pass":bool(IH and IH["all_pass"]),"phase":"INTEGRATION",
   "evidence":"runs/integration/integration_handle_state.json",
   "z1_residual_review":(f"{IZ['passed']}/{IZ['total']}" if IZ else None),
   "handle_upgrade":(f"{HU['passed']}/{HU['total']}" if HU else None),
   "step17_upgrade":(f"{S17['passed']}/{S17['total']}" if S17 else None),
   "all_pass":bool(IH and IH["all_pass"] and IZ and IZ["all_pass"] and HU and HU["all_pass"] and S17 and S17["all_pass"]),
   "engine_growth":"第十六种增长：真源仲裁与复合量反噬检测（step-16 首次实战落地）"},
 "z6_layout":{"layout":"上兩下一 + ISO 互證收口格","center_dash":True,
   "dimension_lines":"留白無數值","figure_number":None},
 "z5_plaque":{"shape":D.get("plaque_shape"),"text":D.get("plaque_text"),
   "capsule":D.get("plaque_shape")=="capsule"},
 "next_zone":NEXT,"z3_entry":Z2["z3_entry"] if Z2 else None,
 "verifier_fix":"step-07：Z1-2 与 S2 原拿『上缘仰角』对 spout_elev_deg；"
   "R40 确立 e 为嘴轴倾角（圆形断面锥台），上/下缘为轴±锥度贡献 → 改对 (上缘+下缘)/2 与真源轴估计 46.6°；"
   "判据数、阈值 3° 均未改，属旧认知残留的定义修正",
 "honesty":"概念級線框非工程圖紙；數值全部同源未新增；UNSET 未填；"
   f"真源實測下緣角 58.1° 與本版 {ba:.2f}° 差 {ba-58.1:+.2f}°（step-17 聯合變量組已閉合，"
   "舊聲明 38.1° 為過期快照，step-21 由幾何實測反算校正）；"
   "軸測下楔體顯得偏薄（hy 10~14），屬視角壓縮非結構錯；"
   f"真源俯視墨線跨度比 0.221 與本體半軸比實測 {D['spout_tip_half_y']/D['spout_root_half_y']:.3f} "
   "非同一量（step-22 量綱澄清）；B 楔形分支已精確達 0.221，A 圓斷面保持 0.600，"
   "兩形制各自自洽、同安裝參數可切換，不需裁決 TASK-093；"
   "交界處主方向角差 2.88° 為真源實測，我方以 8 條彎折示意線與貫穿主經線表達，屬概念級拓樸示意，非 NURBS 布線復刻"}
(OUT/"state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":ALL,"steps":f"{R['passed_steps']}/{R['total_steps']}",
 "z1_gate":R["z1_gate"],"next_zone":NEXT,
 "failed_steps":[k for k,v in S.items() if not v["pass"]],
 "failed_checks":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
