# -*- coding: utf-8 -*-
"""step-37 · 盛開蓮花 3D 可旋轉門 20 項 + 反事實（落實鏈學即行）

復跑：python3 scripts/lotus_3d_gate.py
"""
import json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def git(*a):return subprocess.check_output(["git","-c","safe.directory=*",*a],text=True)
REF=jl("runs/lotus_truth/form_reference.json");DATA=jl("runs/lotus_3d_data.json")
EXP=jl("runs/lotus_geometry_segments.json");RT=jl("runs/lotus_3d_runtime.json")
H=(ROOT/"lotus_3d.html").read_text(encoding="utf-8")
RESULT=(ROOT/"lotus_result.html").read_text(encoding="utf-8")
GEOM=(ROOT/"scripts/lotus_geometry.js").read_text(encoding="utf-8")
BASE="3150e04"

# ---------- 純函數（門與反事實共用） ----------
def nine_grid_check(ids):
    return len(ids)==9 and set(ids)==set(range(1,10))
def no_engine_check(text):
    return not re.search(r'<script[^>]+src=',text) and \
           'function(t,e){"object"==typeof exports' not in text and \
           not re.search(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\']https?://',text)

add("L-1 交付产物齐全",all((ROOT/x).exists() for x in [
 "lotus_3d.html","lotus_result.html","runs/lotus_truth/form_reference.json",
 "runs/lotus_3d_data.json","runs/lotus_geometry_segments.json",
 "runs/lotus_3d_runtime.json","design/19_蓮花_四相位.png","scripts/lotus_geometry.js"]))
fp=REF["form_parameters"]
add("L-2 形制参考台账完整",REF["version"]=="step-37" and len(fp)==12
 and len(fp["param_slider_keys"])==8
 and "九宮格 3×3" in REF["form_truth"]["seeds"] and len(REF["disposition"])==3
 and REF["user_doc"]["bytes"]==718120)
# 参数范围/默认值逐项与用户文档一致
checks={}
for k in fp["param_slider_keys"]:
    v=fp[k]
    mm=re.search(r'id="'+k+r'"[^>]*min="([\d.]+)"[^>]*max="([\d.]+)"[^>]*step="[\d.]+"[^>]*value="([\d.]+)"',H)
    checks[k]=None if not mm else ([float(mm.group(1)),float(mm.group(2)),float(mm.group(3))]==[float(x) for x in v])
add("L-3 八参数范围与预设逐项一致",len(checks)==8 and all(checks.values()),detail=checks)
add("L-4 交互与形制复刻",all(x in H for x in
 ['id="mSolid"','id="mWire"','id="mXray"','id="rot"','id="reset"','id="fold"',
  'id="fab"','id="msg"','class="hud"','class="hint"','id="palette"'])
 and fp["palette"]==["pink","white","gold","sunset","lotus"])
add("L-5 九宫格 3×3 = 9",nine_grid_check([s["id"] for s in EXP["seeds"]])
 and EXP["stats"]["seeds"]==9 and DATA["geometry"]["seeds"]==9)
add("L-6 反事实·八/十莲子必判红",not nine_grid_check(list(range(1,9)))
 and not nine_grid_check(list(range(1,11)))
 and not nine_grid_check([1,2,3,4,5,6,7,8,8]),
 note="與 L-5 同一純函數；蓮子數偏離 9 或編號重複即攔下")
st=EXP["stats"]
add("L-7 几何统计与导出/内嵌一致",st==DATA["geometry"] and RT["stats_match"]
 and st["segments"]==3156 and st["faces"]==2688 and st["petals"]==38
 and st["ring_segments"]==32 and '"segments":3156' in H)
add("L-8 单一几何真源",GEOM.split("if(typeof module")[0].rstrip() in H
 and "function buildGeometry(P,n)" in GEOM and "module.exports" in GEOM)
add("L-9 零 3D 库 / 零外链 / 零 UMD 引擎",no_engine_check(H)
 and "<script src" not in H and RT["no_umd_engine"])
add("L-10 反事实·引入外部引擎必判红",not no_engine_check(H+'<script src="https://cdn.example/3d.js"></script>'),
 note="與 L-9 同一純函數")
add("L-11 零圆/椭圆原语","<circle" not in H and "<ellipse" not in H
 and RT["zero_primitives"] and "零圓橢圓原語" in H)
add("L-12 无头真跑全绿",RT["all_pass"] and RT["drag_changed_yaw"]
 and RT["modes_ok"] and RT["canvas_drawn"] and RT["size_lt_quarter"])
add("L-13 升级项（甚至更好）",all(x in H for x in
 ['id="n"','id="mSpec"','id="hl"','id="live"','落實鏈 disposition'])
 and "零 3D 庫" in H and "點選蓮子" in H)
add("L-14 单文件远小于内联引擎版",(ROOT/"lotus_3d.html").stat().st_size<718120/4
 and (ROOT/"lotus_3d.html").stat().st_size<40000)
add("L-15 落实链 disposition 三条绑定",len(REF["disposition"])==3
 and all(d["kind"] and d["inert_layer"] and d["evidence"] and d["gate_item"] for d in REF["disposition"])
 and any(d["kind"]=="active" and d["active_layer"] and "lotus_3d_gate" in d["gate_item"] for d in REF["disposition"]))
# 旧档与既有产物一字未改（文档仅追加；门证据仅计数字段递增）
stt={l[3:].strip().strip('"') for l in git("status","--porcelain").splitlines() if l.strip()}
changed=set(git("diff","--name-only",BASE).splitlines())|stt
base_tree=set(git("ls-tree","-r","--name-only",BASE).splitlines())
forbid=[x for x in changed if x in base_tree and (
 x.startswith(("specs/","projects/")) or x in
 ("vessel_3d.html","washer_3d.html","washer_3d_v2.html","washer_3d_upgraded.html",
  "runs/washer_3d_data.json","runs/washer_3d_v2_data.json") or x.startswith("runs/washer_"))]
docs=[x for x in ("skills/projection-visibility/SKILL.md","skills/expert-panel/SKILL.md") if x in base_tree]
doc_append=all((ROOT/p).read_text(encoding="utf-8").startswith(git("show",f"{BASE}:{p}")) for p in docs)
evidence=[x for x in changed if x.startswith("runs/") and x.endswith("_gate.json") and x in base_tree]
forbid=[x for x in forbid if x not in evidence]
dif=git("diff","--unified=0",BASE,"--",*evidence) if evidence else ""
lines=[l for l in dif.splitlines() if l.startswith(("+","-")) and not l.startswith(("+++","---"))]
COUNT_KEYS={"gates","all_pass","echo_hits","echo_files","nodes","inert","active_evidence"}
# 判据对象定义修正：全仓扫描型门（claim_chain_gate）的 echo_hits/echo_files/nodes/inert
# 与门数 gates/all_pass 同属「全仓自指计数」，允许随新增证据递增；其余字段变化仍判红
def count_only_check(ls):
    return all(any(('"'+k+'"') in l for k in COUNT_KEYS) for l in ls)
count_only=count_only_check(lines)
# 反事实：非计数类字段被改动必判红（防止例外放宽成万能放行）
cf_lines=lines+['+      "segments": 9999,']
cf_red=not count_only_check(cf_lines)
add("L-16 旧档与既有产物一字未改（文档仅追加）",
 not forbid and doc_append and count_only and cf_red,
 base=BASE,forbidden=forbid,doc_append_only=doc_append,gate_count_only=count_only,
 counterfactual="非计数栏位变动判红" if cf_red else "漏放")
gates=sorted((ROOT/"runs").glob("*gate.json"));ok=0
for g in gates:
 try:ok+=json.loads(g.read_text(encoding="utf-8")).get("all_pass") is True
 except Exception:pass
add("L-17 既有门全绿",ok>=17,gates=len(gates),all_pass=ok)
add("L-18 体系不膨胀","| 16 |" not in (ROOT/"agent/self-improvement/engine.md").read_text(encoding="utf-8")
 and len(list((ROOT/"skills").glob("*/SKILL.md")))==23
 and "引擎 7" in REF["honesty"] and "增長形態 15" in REF["honesty"])
exp_spec=jl("runs/line_density_design/experiments.json")["spectrum"]
add("L-19 线密度谱系与项目同源",DATA["spectrum"]["32"]["ripple"]==exp_spec["32"]["azimuth_ripple"]
 and DATA["spectrum"]["6"]["turn"]==exp_spec["6"]["turn_angle_deg"]
 and all(str(k) in DATA["spectrum"] for k in [6,8,12,16,24,32,48]))
add("L-20 诚实边界完整",all(x in REF["honesty"] for x in
 ["只作形制與交互參考","非工程圖紙","顯示層等角重採樣示意","UNSET 未填","概念級非工程圖紙"])
 and "全綠 ≠ 元認知滿意" in RESULT and "復刻口徑對照" in RESULT
 and '<img src="data:image/png;base64,' in RESULT)
PASSED=sum(1 for x in C.values() if x["pass"])
G={"version":"step-37","name":"盛開蓮花 3D 可旋轉門（復刻升級 + 落實鏈 + 反事實）",
 "checks":C,"passed":PASSED,"total":len(C),"all_pass":PASSED==len(C),
 "counterfactual":{"eight_or_ten_seeds":"判紅" if not nine_grid_check(list(range(1,9))) else "漏放",
   "external_engine":"判紅" if not no_engine_check(H+'<script src="https://x/y.js"></script>') else "漏放"},
 "key_numbers":{"segments":3156,"faces":2688,"petals":38,"seeds":9,"ring_segments":32,
  "html_bytes":(ROOT/"lotus_3d.html").stat().st_size,"ref_bytes":718120,
  "params":8,"palettes":5,"modes":4,"spectrum":[6,48],"engines":7,"growth_forms":15},
 "honesty":"用戶離線版為只讀形制與交互參考；其內聯引擎源碼、既有 spec/dna/網格/閾值/門與案例歸屬明確不生效；"
   "零 3D 庫/零外鏈/零圓橢圓原語；線密度 n 為顯示層等角重採樣示意；UNSET 未填；概念級非工程圖紙"}
(ROOT/"runs/lotus_3d_gate.json").write_text(json.dumps(G,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":G["all_pass"],"passed":f"{PASSED}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]],"counterfactual":G["counterfactual"],
 "key":G["key_numbers"]},ensure_ascii=False,indent=1))
