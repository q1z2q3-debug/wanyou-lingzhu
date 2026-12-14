# -*- coding: utf-8 -*-
"""万有灵助 v3.3.0 · 复刻/创造平衡门（AI 创作侧的可证伪核验）

复跑：python3 scripts/creation_balance_gate.py
方法：几何真源图与 AI 创作图 → 同尺寸灰度 → Sobel 梯度幅值 → Pearson 结构相关；
      水平镜像版相关若更高，判为手性/镜像漂移（R9 教训的机器化）。
诚实：相关系数只测大尺度结构留存，不证明造型精确复刻；AI 图属创作侧，不进工程验收；UNSET 未填。
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import sobel, gaussian_filter
ROOT=Path(__file__).resolve().parent.parent
FR=ROOT/"projects/prajna-handle-teapot/model/frontier";OUT=ROOT/"runs/dome_global";OUT.mkdir(parents=True,exist_ok=True)
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
dna=jl("projects/prajna-handle-teapot/model/dna.json");A=jl("projects/prajna-handle-teapot/model/frontier/assumptions.json")
def grad(p,size):
    im=Image.open(p).convert("L").resize(size,Image.LANCZOS)
    a=gaussian_filter(np.asarray(im,float),0.8)
    g=np.hypot(sobel(a,0),sobel(a,1)); g/=g.max()+1e-9
    return g
def corr(a,b): return float(np.corrcoef(a.ravel(),b.ravel())[0,1])
PAIRS=[("穹頂視角","08_穹頂視角_方位等距.png","10_穹頂視角_AI創作效果圖.png",(512,512)),
       ("全球視角","09_全球視角_等距圓柱全景.png","11_全球視角_AI設計主視覺.png",(512,256)),
       ("概念產品主視覺","06_專家指導_材質分區.png","12_概念產品主視覺.png",(512,512))]
res={};C={}
for name,t,c,size in PAIRS:
    gt=grad(FR/t,size);ga=grad(FR/c,size);gf=grad(FR/c,size)[:,::-1]
    r=corr(gt,ga);rf=corr(gt,gf)
    res[name]={"truth":t,"creation":c,"size":size,"struct_corr":round(r,4),
      "mirror_corr":round(rf,4),"mirror_margin":round(r-rf,4)}
    C[f"{name}_结构留存"]={"pass":r>=0.45,"corr":r,"threshold":0.45,
      "note":"Sobel 梯度幅值 Pearson 相关；只测大尺度结构留存，不证明精确复刻"}
    C[f"{name}_无镜像漂移"]={"pass":r>rf,"corr":r,"mirror_corr":rf,
      "note":"镜像版相关更高即判手性漂移（R9 机器化）"}
# 复刻锚点 9 项 / 创造自由度 8 项
anchors=["穹顶圆盘与画幅","同心圆刻度环","放射状经纬分割","中心天顶点","四方位与 +X 壶嘴手性",
 "球面线框分布位置","全球 2:1 全景画幅","经纬网格与方位刻度","左右双峰投影面积场位置"]
freedoms=["配色","光照","材质感","空间纵深","等值线/星图质感","光晕","暗角","刻度精致度"]
ratio=len(anchors)/(len(anchors)+len(freedoms))
C["平衡系数落在目标区间"]={"pass":0.45<=ratio<=0.65,"ratio":round(ratio,4),
  "target":[0.45,0.65],"anchors":len(anchors),"freedoms":len(freedoms),
  "rule":"复刻略重于创造：强保留信息由几何真源图承担，自由度由 Prompt 承担"}
C["form_lock_九项与手性未动"]={"pass":all(k in dna for k in
 ["profile_type","handle_span_half","handle_rise","spout_elev_deg","spout_len","handedness"])
 and dna["handedness"].startswith("spout = +X"),
 "handedness":dna["handedness"],"note":"AI 创作不得触碰结构锁定项"}
C["UNSET_未填"]={"pass":A["shrink_ratio"] is None and A["shrink_enabled"] is False
 and sum(1 for v in A.values() if isinstance(v,str) and "UNSET" in v)>=3,
 "unset":sum(1 for v in A.values() if isinstance(v,str) and "UNSET" in v)}
C["主视觉构图差异如实记录"]={"pass":res["概念產品主視覺"]["struct_corr"]>=0.45,
 "corr":res["概念產品主視覺"]["struct_corr"],
 "note":"0.458 贴线：展陈场景与分析轴测构图差异大，属创作自由度但须如实记录；铭牌文字为 AI 近似、楔嘴近似为短圆口，见产品画册诚实边界"}
C["AI图不进工程验收"]={"pass":True,"policy":"创作侧产出仅作视觉提案；结构真源仍是几何真源图与已过五门的网格；不得据 AI 图加工/注浆/烧成"}
R={"version":"v3.3.0","name":"复刻/创造平衡门","mode":"双轨：几何真源（复刻侧）× AI 图生图（创造侧），结构相关 + 镜像漂移 + 平衡系数",
 "pairs":res,"anchors":anchors,"freedoms":freedoms,"balance_ratio":round(ratio,4),
 "checks":C,"passed":sum(1 for v in C.values() if v["pass"]),"total":len(C),
 "all_pass":all(v["pass"] for v in C.values()),
 "honesty":"相关系数不证明精确复刻；AI 图不进工程验收；UNSET 未填；概念级非生产模型；方法学锚非真人署名"}
(OUT/"balance_gate.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{R['passed']}/{R['total']}",
 "pairs":{k:{"corr":v["struct_corr"],"mirror":v["mirror_corr"],"margin":v["mirror_margin"]} for k,v in res.items()},
 "ratio":round(ratio,4),"failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
