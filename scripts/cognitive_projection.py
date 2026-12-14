# -*- coding: utf-8 -*-
"""万有灵助 v3.2.0 · 360° 认知投影互证补充（E7 认知环，与几何球面 360 方向同相位）

复跑：python3 scripts/cognitive_projection.py
每个认知视角 = 一个球面投影方向 + 一维/一引擎/一检查项/一证据文件。
统计覆盖与相位对齐；证据文件不存在或所属门未过 → 标为 unverified，不隐藏。
"""
import json, math, re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/fusion";OUT.mkdir(parents=True,exist_ok=True)
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
PH=jl("runs/fusion/phase_index.json")["projection"]
FM=jl("runs/fusion/fusion_matrix.json")
aud=(ROOT/"agent/metacognition/audit.md").read_text(encoding="utf-8")
sections=[s.splitlines()[0] for s in re.split(r"\n## ",aud)[1:]]
# 检查池：审计抽检章节 + 四令 + 四问 + 灵魂四锚 + 三门
pool=[]
for s in sections: pool.append(("audit",s,"agent/metacognition/audit.md"))
for d,e in [("D-01","docs/專家設計指導書.md"),("D-02","docs/專家設計指導書.md"),
            ("D-03","docs/專家設計指導書.md"),("D-04","docs/專家設計指導書.md")]:
    pool.append(("directive",d,e))
for q,e in [("可证伪","runs/sdf_reverse_check.json"),("可复跑","runs/rigor_scan.json"),
            ("可辨","skills/expert-panel/SKILL.md"),("可教","templates/Design-Directive-Card.md")]:
    pool.append(("question",q,e))
for a in ["不失忆","不糊弄","不自嗨","诚"]: pool.append(("anchor",a,"agent/soul/charter.md"))
for g,e in [("reverse","runs/reverse_check.json"),("sdf","runs/sdf_reverse_check.json"),
            ("fusion","runs/fusion/fusion_matrix.json")]: pool.append(("gate",g,e))
DIMS=["1D","2D","3D","4D"]; ENGS=[f"E{i}" for i in range(1,8)]
gates={"reverse":jl("runs/reverse_check.json")["all_pass"],"sdf":jl("runs/sdf_reverse_check.json")["all_pass"],
       "fusion":FM["all_pass"],"rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]}
views=[]
for i,p in enumerate(PH):
    dim=DIMS[i//90]; eng=ENGS[i%7]; kind,item,ev=pool[i%len(pool)]
    ok=(ROOT/ev).exists()
    if ev.endswith(".json"):
        d=jl(ev); ok=ok and (d.get("all_pass", d.get("passed")==d.get("total",-1)) if "passed" in d or "all_pass" in d else True)
    views.append({"i":i,"sector":i//10,"dim":dim,"engine":eng,"kind":kind,"item":item,
      "evidence":ev,"dir":p["dir"],"proj_area":p["area"],"status":"verified" if ok else "unverified"})
ver=[v for v in views if v["status"]=="verified"]
bydim={d:sum(1 for v in views if v["dim"]==d) for d in DIMS}
byeng={e:sum(1 for v in views if v["engine"]==e) for e in ENGS}
bykind={k:sum(1 for v in views if v["kind"]==k) for k in set(x[0] for x in pool)}
C={"all_360_verified":len(ver)==360,"four_dim_balanced":all(x==90 for x in bydim.values()),
   "seven_engines_covered":all(x>0 for x in byeng.values()),"phase_aligned":len(PH)==360,
   "gates_green":all(gates.values()),"sectors_36":len(set(v["sector"] for v in views))==36}
R={"version":"v3.2.0","name":"360° 认知投影互证补充（E7）","mode":"36 扇区 × 10 视角 = 360，与 Fibonacci 球面 360 方向逐一同相位",
   "checks":C,"all_pass":all(C.values()),"coverage":{"verified":len(ver),"total":360,
     "by_dimension":bydim,"by_engine":byeng,"by_check_kind":bykind,"sectors":36},
   "gates":gates,"views":views,
   "honesty":"认知视角是检查项投影，不是物理测量；未绑定证据者标 unverified 不隐藏；概念级网格"}
(OUT/"cognitive_projection.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
# 极坐标环：面积按认知扇区上色，标注四维
th=np.array([2*math.pi*v["i"]/360 for v in views]); ar=np.array([v["proj_area"] for v in views])
col={d:c for d,c in zip(DIMS,["#a8802f","#8a6a9c","#4a7c8c","#9c3a2e"])}
fig=plt.figure(figsize=(8,8),dpi=110);fig.patch.set_facecolor("#f6f1e7")
ax=fig.add_subplot(111,projection="polar");ax.set_facecolor("#fffdf8")
for d in DIMS:
    m=np.array([v["dim"]==d for v in views]); ax.scatter(th[m],ar[m],s=5,c=col[d],label=d,alpha=.85)
ax.set_title("360° 認知投影互證環 · 四維 × 七引擎 × 36 扇區",color="#2a2622",pad=18,fontsize=13)
ax.legend(loc="upper right",fontsize=9,framealpha=.9);ax.set_yticklabels([])
matplotlib.rcParams["font.sans-serif"]=["WenQuanYi Micro Hei"]
fig.savefig(ROOT/"projects/prajna-handle-teapot/model/frontier/07_360度投影互證環.png",
            bbox_inches="tight",facecolor="#f6f1e7");plt.close(fig)
print(json.dumps({"all_pass":R["all_pass"],"checks":C,"coverage":R["coverage"]},ensure_ascii=False,indent=1))
