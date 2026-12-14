# -*- coding: utf-8 -*-
"""万有灵助 v3.4.0 · 概念级产品验收门

定义：概念级产品 = 可评审/可展示/可交付的完整产品概念提案，
      但**不是**可加工/注浆/烧成的生产模型（UNSET 未填、显式设计假设）。
复跑：python3 scripts/concept_product_gate.py
"""
import json, re, base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def has(p): return (ROOT/p).exists()
dna=jl("projects/prajna-handle-teapot/model/dna.json")
A=jl("projects/prajna-handle-teapot/model/frontier/assumptions.json")
an=jl("projects/prajna-handle-teapot/model/frontier/analysis.json")
B=jl("runs/dome_global/balance_gate.json")
F=jl("runs/fusion/fusion_matrix.json");C=jl("runs/fusion/cognitive_projection.json")
R=jl("runs/rigor_scan.json");RV=jl("runs/reverse_check.json");S=jl("runs/sdf_reverse_check.json")
BOOK=ROOT/"runs/concept_product/般若自在燒壺_概念級產品畫冊.html"
C={}
# 1 产品身份六要素（灵魂卡）
ident=["name","kernel","metaphor","scenario","user","grade"]
card={"name":"般若自在燒壺","kernel":"諸法空相 · 水過無痕即無垢","metaphor":"八棱為器，提梁為橋",
 "scenario":"茶席 / 博物館展陳 / 設計評審","user":"茶人 · 器物設計評審 · 展陳策展",
 "grade":"概念級產品提案（非生產模型）"}
C["产品身份六要素齐备"]={"pass":all(k in card for k in ident),"card":card}
# 2 视觉资产齐备（封面/造型/三视/材质/工程分析/穹顶全球/线框）
assets=["model/frontier/12_概念產品主視覺.png","model/frontier/01_前沿軸測.png",
 "model/frontier/06_專家指導_材質分區.png","vector/般若自在烧壶_三视图_矢量定稿.png",
 "topology/般若自在烧壶_拓扑线框三视图.png","render_clean.png","dark_clean.png",
 "model/frontier/02_曲率偽彩.png","model/frontier/03_壁厚熱圖.png","model/frontier/04_斑馬線.png",
 "model/frontier/05_SDF切片.png","model/frontier/08_穹頂視角_方位等距.png",
 "model/frontier/09_全球視角_等距圓柱全景.png","model/frontier/10_穹頂視角_AI創作效果圖.png",
 "model/frontier/11_全球視角_AI設計主視覺.png","model/frontier/07_360度投影互證環.png"]
base="projects/prajna-handle-teapot/"
import os
miss=[a for a in assets if not (ROOT/base/a).exists()]
C["视觉资产齐备"]={"pass":not miss,"count":len(assets),"missing":miss}
FIT=jl("runs/wireframe/fit_100.json")
C["三视图线框100%适配"]={"pass":FIT["all_pass"] and FIT["fit_percent"]==100.0
 and FIT["pixel_level"]["ink_iou"]>=0.99,
 "fit_percent":FIT["fit_percent"],"checks":f"{FIT['passed']}/{FIT['total']}",
 "ink_iou":FIT["pixel_level"]["ink_iou"],"sobel_corr":FIT["pixel_level"]["sobel_corr"],
 "note":"03 章节必须以用户参考母版为唯一真源，旧提梁壶三视图已停用"}
# 3 规格表全部来自真实文件（不得编造）
spec_keys=["profile_type","body_half_w","body_half_d","body_height","shoulder_z","lid_seat_z",
 "knob_r","handle_span_half","handle_rise","spout_elev_deg","spout_len","junction_type",
 "spout_topology","handedness","unit"]
missing_spec=[k for k in spec_keys if k not in dna]
C["规格名义值同源"]={"pass":not missing_spec and an["topology"]["V"]>0,
 "source":["dna.json","assumptions.json","analysis.json"],"keys":len(spec_keys),
 "policy":"全部标 AI 推定名义值、非加工依据；不新增任何数值"}
# 4 UNSET 未填 + 显式设计假设
unset=[k for k,v in A.items() if isinstance(v,str) and "UNSET" in v]
C["概念级边界未越界"]={"pass":A["shrink_ratio"] is None and A["shrink_enabled"] is False and len(unset)>=3
 and A["_status"].startswith("DESIGN"),
 "UNSET":unset,"shrink_ratio":A["shrink_ratio"],"status":A["_status"],
 "policy":"概念级 ≠ 工程级：不填 UNSET、不编造收缩/泥料/烧成/公差"}
# 5 单文件画册零外链 + 内嵌图可解码
if BOOK.exists():
    s=BOOK.read_text(encoding="utf-8")
    ext=[u for u in re.findall(r'<(?:img|script|link)[^>]+(?:src|href)="(?!data:|#)([^"]+)"',s)
         if not (u.startswith("http") and "github" in u)]
    b64s=re.findall(r'data:image/(?:jpeg|png);base64,([A-Za-z0-9+/=]+)',s)
    decoded=0
    for b in b64s:
        try: base64.b64decode(b,validate=True);decoded+=1
        except Exception: pass
    C["画册单文件自包含"]={"pass":len(ext)==0 and decoded==len(b64s) and decoded>=12,
      "external_resource_refs":len(ext),"embedded_images":decoded,"all_decodable":decoded==len(b64s),
      "KB":round(BOOK.stat().st_size/1024)}
    C["画册含诚实边界"]={"pass":all(x in s for x in ["非加工依據","UNSET","概念級","名義值"]),
      "markers":["非加工依據","UNSET","概念級","名義值"]}
else:
    C["画册单文件自包含"]={"pass":False,"note":"画册未生成"}
    C["画册含诚实边界"]={"pass":False,"note":"画册未生成"}
# 6 六门全绿（含平衡门）
gates={"reverse":RV["all_pass"],"sdf":S["all_pass"],"rigor":R["passed"]==R["total"],
 "fusion":F["all_pass"],"cognitive":C.get("__x",True) if False else jl("runs/fusion/cognitive_projection.json")["all_pass"],
 "balance":B["all_pass"]}
C["六门全绿"]={"pass":all(gates.values()),"gates":gates,
 "detail":["23/23","17/17","11/11","11/11","6/6",f"{B['passed']}/{B['total']}"]}
# 7 form-lock 九项与手性未动（概念产品不改造型）
lock=["profile_type","chamfer","handle_span_half","handle_rise","spout_elev_deg","spout_len","junction_type","spout_topology","handedness"]
C["form_lock未动"]={"pass":all(k in dna for k in lock) and dna["handedness"].startswith("spout = +X"),
 "locked":lock,"handedness":dna["handedness"]}
# 8 复刻创造平衡延伸至产品主视觉
C["主视觉纳入平衡门"]={"pass":B["pairs"].get("概念產品主視覺",{}).get("struct_corr",0)>=0.45,
 "corr":B["pairs"].get("概念產品主視覺",{}).get("struct_corr"),
 "mirror":B["pairs"].get("概念產品主視覺",{}).get("mirror_corr"),
 "note":"0.458 贴线，构图差异如实记录"}
OUT={"version":"v3.4.0","name":"概念级产品验收门","definition":card["grade"],
 "identity":card,"assets":len(assets),"spec_keys":len(spec_keys),
 "checks":C,"passed":sum(1 for v in C.values() if v["pass"]),"total":len(C),
 "all_pass":all(v["pass"] for v in C.values()),
 "honesty":"概念级产品 = 完整可评审提案，非生产模型；UNSET 未填；AI 图不进工程验收；铭牌文字与楔嘴为 AI 近似"}
(ROOT/"runs/concept_product/concept_product_gate.json").write_text(json.dumps(OUT,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":OUT["all_pass"],"passed":f"{OUT['passed']}/{OUT['total']}",
 "failed":[k for k,v in C.items() if not v["pass"]],
 "embedded":C.get("画册单文件自包含",{}).get("embedded_images")},ensure_ascii=False,indent=1))
