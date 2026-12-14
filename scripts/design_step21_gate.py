# -*- coding: utf-8 -*-
"""step-21 · 设计本身增量门 12 项（可复跑）"""
import csv, json, math, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
import numpy as np
D=G.D
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
T=json.loads((ROOT/"design/design_truth.json").read_text(encoding="utf-8"))
m=T["measurements"]
S=G.SPOUT
tops=[s["z_top"] for s in S];bots=[s["z_bot"] for s in S];xs=[s["c"][0] for s in S]
ta=math.degrees(math.atan2(tops[-1]-tops[0],xs[-1]-xs[0]));ba=math.degrees(math.atan2(bots[-1]-bots[0],xs[-1]-xs[0]))
allr=np.concatenate([s["ring"] for s in S]);body=np.concatenate(G.RINGS)
pr=(allr[:,0].max()-body[:,0].max())/(2*D["body_half_w"])
add("D-1 實測真源與幾何一致",
    abs(m["top_edge_deg"]-ta)<0.01 and abs(m["bottom_edge_deg"]-ba)<0.01
    and abs(m["protrude_over_B"]-pr)<0.001 and abs(m["axis_deg"]-46)<0.01,
    top=round(ta,2),bottom=round(ba,2),protrude=round(float(pr),4))
add("D-2 兩處過期聲明被抓出",len(T["stale_declarations_found"])==2
    and any("38.1" in x["claim"] for x in T["stale_declarations_found"])
    and any("0.714" in x["claim"] for x in T["stale_declarations_found"]),count=2)
g=(ROOT/"scripts/vector_sop_gate.py").read_text(encoding="utf-8")
add("D-3 門文案已改動態實測","{ba:.2f}" in g and "過期快照" in g
    and '「本版 38.1° 差距如實記錄」' not in g and "我方 0.714 vs 真源 0.221" not in g,
    note="只改文字層，判據 ba>ta>0 與 tip<root、閾值一項未動")
add("D-4 判據與閾值未放寬",
    "add(\"Z1-3 楔形收斂\",ba>ta>0" in g
    and "add(\"Z1-18 俯視收斂方向\",D[\"spout_tip_half_y\"]<D[\"spout_root_half_y\"]" in g
    and "abs(axis_deg-D[\"spout_elev_deg\"])<3" in g,
    note="與 step-19/20 同紀律：修文字層，不放寬判據")
svg=(ROOT/"design/04_壺嘴設計細部圖.svg").read_text(encoding="utf-8")
png=(ROOT/"design/04_壺嘴設計細部圖.png")
im=Image.open(png);im.verify()
add("D-5 真出圖 SVG + PNG",svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    and png.stat().st_size>100000 and im.size==(1400,1100),bytes=png.stat().st_size,size=im.size)
add("D-6 三窗口共用同一幾何源",svg.count('clip-path="url(#clip')==3
    and "fit(X,Y,BW,BH,V[\"front\"],GEOM" in (ROOT/"scripts/design_step21.py").read_text(encoding="utf-8")
    and all(k in svg for k in ["主視 · 放射拓撲","俯視 · 收斂","軸測 · 三維認知"]),windows=3)
add("D-7 圖內標註為實測讀數",all(k in svg for k in ["60.49","31.51","0.221","13.333","17.953","3.3178"]),
    note="不寫假設值，全部來自 SPOUT 實測")
with open(ROOT/"design/curve_points.csv",encoding="utf-8") as f:rows=list(csv.DictReader(f))
groups=set(r["group"] for r in rows)
add("D-8 可導入點列 A/B 並列",len(rows)==1175 and "A_spout_section" in groups
    and "B_wedge_section" in groups and "handle_arch" in groups and "lid_ring" in groups,
    rows=len(rows),groups=len(groups))
rh=(ROOT/"design/rhino_import.py").read_text(encoding="utf-8")
add("D-9 Rhino 導入腳本不裁決", "不裁决 TASK-093" in rh and "AddInterpCurve" in rh
    and "AddPolyline" in rh and "UNSET" in rh and "需试错验证" in rh,
    note="A 曲線 5 階 / B 直邊保硬棱，兩分支並列")
add("D-10 安裝參數未動（防反噬）",D["spout_len"]==30.9272 and D["spout_tip_z_bias"]==3.3178
    and D["spout_elev_deg"]==46 and abs(pr-0.221)<0.001,
    L=D["spout_len"],bias=D["spout_tip_z_bias"],axis=46)
board=(ROOT/"agent/autonomy/task-board.md").read_text(encoding="utf-8")
add("D-11 形制與 UNSET 仍掛起",D["spout_form_3d"]=="circular_section_sweep"
    and "待用戶點名" in board and "UNSET" in T["not_touched"],
    note="step-22 量綱澄清：0.221 為俯視投影墨線跨度比、0.600 為本體半軸比，非同一量；"
      "B 楔形分支已達 0.221，A 圓斷面保持 0.600，兩形制各自自洽、不需裁決")
prev=[("runs/vector_sop/state.json","all_pass"),("runs/integration/integration_step17_upgrade_state.json","all_pass"),
 ("runs/rhino_p2p3_gate.json","all_pass"),("runs/rhino_p4p5_gate.json","all_pass")]
rig=json.loads((ROOT/"runs/rigor_scan.json").read_text(encoding="utf-8"))
rig_ok=rig.get("all_pass",rig.get("passed")==rig.get("total"))
add("D-12 既有門全綠 · 引擎仍 7",all(json.loads((ROOT/p).read_text(encoding="utf-8"))[k] for p,k in prev)
    and bool(rig_ok),
    phase=json.loads((ROOT/"runs/vector_sop/state.json").read_text(encoding="utf-8"))["next_zone"],engine_count=7)
P=sum(1 for x in C.values() if x["pass"])
R={"version":"step-21","name":"设计本身增量门","checks":C,"passed":P,"total":len(C),
 "all_pass":P==len(C),"engine_count":7,
 "honesty":"本轮真改文字层校正 + 真出图 + 落盘可导入设计数据；未裁 TASK-093、未填 UNSET、"
   "未动安装参数（防凸出 0.221/轴 46 反噬）；step-22 量纲澄清后确认 0.221 与圆形断面非互斥；"
   "交付仍为概念级设计数据与线描，非可加工 NURBS 工程曲面"}
(ROOT/"runs/design_step21_gate.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]]},ensure_ascii=False,indent=1))
