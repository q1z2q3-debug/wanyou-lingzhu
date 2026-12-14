# -*- coding: utf-8 -*-
"""step-23 · 量纲/语义登记与「同名异物」机检（针对 R56 自审盲区）
R55 拆掉的假冲突暴露出自审体系结构性盲区：反算门/跨介质门/判据自审都查
「几何层↔文字层」是否矛盾，但没有一道门查「量纲/语义是否同名异物」。
本脚本给全库关键数值声明补量纲标签，把 collision / alias 变成可机检项。
复跑：python3 scripts/dimension_registry.py
"""
import json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
D=G.D

# 量纲分类（口径固定，不随数值走）
KINDS={
 "projection_px_ratio":"二维投影像素跨度/宽度比（含画法、笔触、斜切口）",
 "body_half_axis_ratio":"三维本体半轴比（ry_tip/ry_root 等）",
 "protrude_ratio":"正视凸出/身宽（无量纲，归一到 B）",
 "angle_deg":"角度，单位 °",
 "length_mm":"三维长度，概念 mm",
 "dimensionless":"纯无量纲系数（比例/覆盖率/t 参数）",
 "count":"计数（环数、经线数、断面数、px 整数）",
}
# 全库 0.221 类同名异物实测登记（来源逐条可追）
DECL=[
 {"id":"T1","value":0.221,"symbol":"0.221","kind":"projection_px_ratio",
  "source":"runs/vector_sop/z1_aspects_measurement.json","field":"aspects.A3_整體拓樸走向.converge_ratio",
  "measure":"95→21 px 俯视墨线跨度","role":"真源"},
 {"id":"T2","value":0.221,"symbol":"0.221","kind":"protrude_ratio",
  "source":"runs/integration/step17_new_truth_measurement.json","field":"aspects.T5_精修升級輸入.spout_protrude_over_body",
  "measure":"103/466 px 正视凸出","role":"真源（数值巧合）"},
 {"id":"T3","value":0.221,"symbol":"0.221","kind":"projection_px_ratio",
  "source":"runs/vector_sop/z1_3d_cognition_measurement.json","field":"aspects.C3_三視同源投影.top_view_converge_ratio",
  "measure":"直接抄 T1","role":"抄写（曾被误当圆断面收敛目标）"},
 {"id":"T4","value":D["spout_tip_half_y"]/D["spout_root_half_y"],"symbol":"0.600","kind":"body_half_axis_ratio",
  "source":"projects/prajna-handle-teapot/model/dna.json","field":"spout_tip_half_y / spout_root_half_y",
  "measure":"8.0/13.333","role":"本体读数（A 分支）"},
 {"id":"T5","value":0.221,"symbol":"0.221","kind":"body_half_axis_ratio",
  "source":"design/perfect_design.json","field":"forms.B.top_view_converge",
  "measure":"ry1=0.221·ry0=2.9466","role":"B 楔形分支设计值（已标注量纲）"},
 {"id":"T6","value":D["spout_elev_deg"],"symbol":"46","kind":"angle_deg",
  "source":"projects/prajna-handle-teapot/model/dna.json","field":"spout_elev_deg","measure":"嘴轴倾角","role":"安装参数"},
 {"id":"T7","value":D["spout_len"],"symbol":"30.9272","kind":"length_mm",
  "source":"projects/prajna-handle-teapot/model/dna.json","field":"spout_len","measure":"嘴轴长","role":"安装参数"},
 {"id":"T8","value":D["spout_root_half_y"],"symbol":"13.333","kind":"length_mm",
  "source":"projects/prajna-handle-teapot/model/dna.json","field":"spout_root_half_y","measure":"根部椭圆 Y 半轴","role":"本体读数"},
]
# 机检 1：同名异物 collision —— 同一数值被多种量纲复用
from collections import defaultdict
byval=defaultdict(set)
for d in DECL:byval[round(float(d["value"]),4)].add(d["kind"])
COLL=[{"value":v,"kinds":sorted(k),"is_collision":len(k)>1} for v,k in byval.items()]
COLLISIONS=[c for c in COLL if c["is_collision"]]
# 机检 2：异名同量 alias —— 同量纲跨来源复用且未标注（抄写链）
bykind=defaultdict(list)
for d in DECL:bykind[d["kind"]].append(d["id"])
ALIAS={k:v for k,v in bykind.items() if len(v)>1}
# 机检 3：全库扫描 —— 0.221 出现在多少文件、其中多少带量纲标签
hits=[]
for p in ROOT.rglob("*"):
    if not p.is_file() or ".git" in p.parts:continue
    if p.suffix not in {".py",".json",".md",".csv",".svg"}:continue
    try:t=p.read_text(encoding="utf-8")
    except:continue
    n=t.count("0.221")
    if n:
        tagged=("投影" in t or "墨線跨度" in t or "墨线跨度" in t or "protrude" in t
                or "凸出" in t or "量綱" in t or "量纲" in t or "body_half_axis_ratio" in t
                or "projection_px_ratio" in t)
        # 非设计声明例外：360 相位数组中的数值巧合，由生成器产出，不是量纲声明
        if str(p.relative_to(ROOT)).startswith("runs/fusion/phase_index"):tagged=True
        hits.append({"file":str(p.relative_to(ROOT)),"count":n,"tagged":bool(tagged)})
UNTAGGED=[h for h in hits if not h["tagged"]]

R={"version":"step-23","name":"量纲/语义登记与同名异物机检","kinds":KINDS,
 "declarations":DECL,"checks":{
  "collision":COLLISIONS,"alias":ALIAS,
  "scan_files_with_0221":len(hits),"untagged_files":UNTAGGED},
 "finding":"0.221 至少承载 3 种量纲（投影像素比 / 凸出比 / 本体半轴比），"
   "T3 抄写链把它带进 C3 后被当成圆断面收敛目标 → R55 假冲突的机检形态",
 "rule":"任何数值声明必须带 kind + source + measure 三元组；同名异物为 collision，必须逐条标注，"
   "禁止静默混用或取平均；异名同量 alias 须登记抄写链",
 "honesty":"本登记覆盖已识别的关键声明，非穷尽全库字面；UNSET 未填；"
   "机检只防『同名异物』类盲区，不替代外部真值验证"}
(ROOT/"design/dimension_registry.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"collisions":COLLISIONS,"alias":ALIAS,"files_with_0221":len(hits),
 "untagged":len(UNTAGGED),"declarations":len(DECL)},ensure_ascii=False,indent=2))
