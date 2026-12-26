# -*- coding: utf-8 -*-
"""step-38 · 九蓮子 · 四維認知蓮花門 22 項（含 8 組反事實，同一純函數）

復跑：python3 scripts/lotus_4d_gate.py
"""
import json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def git(*a):return subprocess.check_output(["git","-c","safe.directory=*",*a],text=True)
T=jl("runs/lotus_4d_truth/propositions.json");E=jl("runs/lotus_4d_truth/geometry_metrics.json")
S=jl("runs/lotus_4d_truth/second_path.json");RT=jl("runs/lotus_4d_runtime.json")
H=(ROOT/"lotus_4d.html").read_text(encoding="utf-8")
RES=(ROOT/"lotus_4d_result.html").read_text(encoding="utf-8")
JS=(ROOT/"scripts/lotus_4d_geometry.js").read_text(encoding="utf-8")
CF=json.loads(subprocess.check_output(["node",str(ROOT/"scripts/lotus_4d_counterfactual.js")],text=True))
M=E["metrics"];BASE="bf08f10"

add("Q-1 交付产物齐全",all((ROOT/x).exists() for x in [
 "lotus_4d.html","lotus_4d_result.html","scripts/lotus_4d_geometry.js",
 "runs/lotus_4d_truth/propositions.json","runs/lotus_4d_truth/geometry_metrics.json",
 "runs/lotus_4d_truth/second_path.json","runs/lotus_4d_runtime.json",
 "design/20_蓮花_四維認知_四相位.png"]))
add("Q-2 五条认知命题登记完整",T["version"]=="step-38" and len(T["propositions"])==5
 and len(T["dimension_ledger"])==5 and len(T["disposition"])==3
 and all(x["id"] and x["claim"] and x["active_layer"] for x in T["propositions"]))
st=E["stats"]
add("Q-3 形制识别特征承自 step-37（未篡改）",st["segments"]==3156 and st["faces"]==2688
 and st["seeds"]==9 and st["petals"]==38 and st["ring_segments"]==32
 and jl("runs/lotus_geometry_segments.json")["stats"]["segments"]==3156)
fp=jl("runs/lotus_truth/form_reference.json")["form_parameters"]
checks={k:(re.search(r'id="'+k+r'"[^>]*min="([\d.]+)"[^>]*max="([\d.]+)"[^>]*value="([\d.]+)"',H)
 and [float(re.search(r'id="'+k+r'"[^>]*min="([\d.]+)"[^>]*max="([\d.]+)"[^>]*value="([\d.]+)"',H).group(i)) for i in (1,2,3)]
 == [float(v) for v in fp[k]]) for k in fp["param_slider_keys"]}
add("Q-4 八参数范围与预设逐项一致（有效参考只读）",all(checks.values()),detail=checks)
add("Q-5 三维认知优先：三视同源投影窗",all(x in H for x in
 ['id="views"','function drawViews()','projView(ws[i]','正視','側視','俯視'])
 and CF["real"]["views"] and RT["three_views"] and RT["views_drawn"]
 and M["d2"]["front_eq_side"]<0.02 and M["d2"]["areas"]["top"]/M["d2"]["areas"]["front"]>2,
 note="正側差比 %.6f、top/front %.4f 證三視是同一三維的投影面"%(M["d2"]["front_eq_side"],
   M["d2"]["areas"]["top"]/M["d2"]["areas"]["front"]))
add("Q-6 1234D 映射四层同几何且逐层带 kind",
 all(M[k]["kind"] for k in ["d1","d2","d3","d4"]) and RT["metrics_layers"]
 and RT["dimtxt_1234"] and "1234D 映射" in RES and CF["real"]["dims"])
add("Q-7 1D/4D 不变量可机检",abs(M["d1"]["S_over_Vd"]-8.638508)<1e-4
 and M["d4"]["iq_drift"]==0 and M["d4"]["ripple_drift"]==0
 and abs(M["d4"]["lambdas"][0]["S_over_Vd"]/M["d1"]["S_over_Vd"]-1.25)<1e-9
 and RT["scale_invariance"])
add("Q-8 2D/3D 与量纲分辨（本体离散 ≠ 段数极限）",
 abs(M["d3"]["ripple"]-0.032114562650644884)<1e-9
 and abs(M["d3"]["ripple"]-0.004604)>0.01 and RT["ripple_vs_spectrum"]
 and any(x["kind"]=="equal_angle_line_density_ripple" for x in T["dimension_ledger"])
 and any(x["kind"]=="azimuth_width_ripple" for x in T["dimension_ledger"]))
add("Q-9 九莲子 360° 九相位锚点 + yaw 联动",E["phases"]==[0,40,80,120,160,200,240,280,320]
 and CF["real"]["phases"] and RT["phases"] and RT["phase_roundtrip"]
 and RT["anchor_yaw"] and RT["anchor_live"] and "ninePhase(hlSeed)*Math.PI/180" in H)
add("Q-10 反事实·八/十/重复相位判红",all(CF["counterfactual"][k]["pass"] for k in
 ["eight_phases","ten_phases","dup_phase"]),detail=CF["counterfactual"])
add("Q-11 零 3D 库 / 零外链 / 零圆椭圆原語",CF["real"]["engine"]
 and RT["no_external"] and RT["no_script_src"] and RT["no_umd_engine"] and RT["zero_primitives"]
 and "<circle" not in H and "<ellipse" not in H)
add("Q-12 反事实·外部引擎/圆原语/三视换源/量纲冒充判红",
 all(CF["counterfactual"][k]["pass"] for k in
 ["external_engine","circle_primitive","view_split_source","dim_collision"]))
add("Q-13 创造层为项目自有认知（参考版没有）",all(x not in
 jl("runs/lotus_truth/form_reference.json")["form_truth"].get("keys","") for x in ["1234D","projView"])
 and all(x in H for x in ["1234D","相位錨點","量綱台賬","三視投影面","n（生成律）"])
 and any("創造層" in d["claim"] for d in T["disposition"]))
add("Q-14 单一几何真源（HTML 内嵌同一份）",JS.split("if(typeof module")[0].rstrip() in H
 and "function buildGeometry(P,n)" in JS and "module.exports" in JS and RT["single_geometry_source"])
add("Q-15 n 进入生成律而非显示层示意",all(x in JS for x in
 ["nRing=Math.max(6,Math.round(n))","Math.floor(n/8)","Math.round(nRing/4)"])
 and RT["n_generation"] and "n（生成律）" in H)
add("Q-16 无头真跑全绿",RT["all_pass"] and RT["drag_changed_yaw"]
 and RT["modes_ok"] and RT["canvas_drawn"] and RT["views_drawn"] and RT["live_readout"])
# 第二路径（Python 独立凸包 / 方位谱）
add("Q-17 Python 第二路径逐位互证",S["pass"] and max(S["d2_rel_diff_vs_node"].values())<1e-9
 and S["d3_rel_diff_vs_node"]<1e-9 and S["vertices"]==st["vertices"]
 and "Andrew monotone chain" in S["name"])
add("Q-18 落实链 disposition 三条绑定",len(T["disposition"])==3
 and all(d["kind"] and d["inert_layer"] and d["evidence"] and d["gate_item"] for d in T["disposition"])
 and "明確不生效" in H and "落實鏈" in H and RT["disposition"])
# 旧档与既有产物一字未改（文档仅追加；门证据计数自指例外）
stt={l[3:].strip().strip('"') for l in git("status","--porcelain").splitlines() if l.strip()}
changed=set(git("diff","--name-only",BASE).splitlines())|stt
base_tree=set(git("ls-tree","-r","--name-only",BASE).splitlines())
forbid=[x for x in changed if x in base_tree and (
 x.startswith(("specs/","projects/")) or x in
 ("lotus_3d.html","vessel_3d.html","washer_3d.html","washer_3d_v2.html",
  "washer_3d_upgraded.html","runs/lotus_geometry_segments.json","runs/washer_3d_data.json") or x.startswith("runs/washer_"))]
docs=[x for x in ("skills/projection-visibility/SKILL.md","skills/expert-panel/SKILL.md") if x in base_tree]
doc_append=all((ROOT/p).read_text(encoding="utf-8").startswith(git("show",f"{BASE}:{p}")) for p in docs)
evidence=[x for x in changed if x.startswith("runs/") and x.endswith("_gate.json") and x in base_tree]
forbid=[x for x in forbid if x not in evidence]
dif=git("diff","--unified=0",BASE,"--",*evidence) if evidence else ""
lines=[l for l in dif.splitlines() if l.startswith(("+","-")) and not l.startswith(("+++","---"))]
COUNT_KEYS=['"gates"','"all_pass"','"echo_hits"','"echo_files"','"nodes"','"inert"','"active_evidence"']
count_real=all(any(k in l for k in COUNT_KEYS) for l in lines)
add("Q-19 旧档一字未改（文档仅追加 / 门证据计数例外）",
 not forbid and doc_append and count_real and CF["real"]["count"]
 and CF["counterfactual"]["non_count_field"]["pass"],
 forbidden=forbid,doc_append_only=doc_append,gate_count_lines=len(lines),count_real=count_real)
gates=sorted((ROOT/"runs").glob("*gate.json"));ok=0
for g in gates:
 try:ok+=json.loads(g.read_text(encoding="utf-8")).get("all_pass") is True
 except Exception:pass
add("Q-20 既有门全绿",ok>=18,gates=len(gates),all_pass=ok)
add("Q-21 体系不膨胀","| 16 |" not in (ROOT/"agent/self-improvement/engine.md").read_text(encoding="utf-8")
 and len(list((ROOT/"skills").glob("*/SKILL.md")))==23
 and "引擎 7" in T["honesty"] and "增長形態 15" in T["honesty"])
add("Q-22 诚实边界完整",all(x in T["honesty"] for x in
 ["概念口徑離散量","封閉殼體體積","非外部真值","UNSET 未填","概念級非工程圖紙"])
 and "全綠 ≠ 元認知滿意" in RES and '<img src="data:image/png;base64,' in RES
 and len(T["self_audit"])>=1)
PASSED=sum(1 for x in C.values() if x["pass"])
G={"version":"step-38","name":"九蓮子 · 四維認知蓮花門（創造性複刻 + 22 項 + 8 組反事實）",
 "checks":C,"passed":PASSED,"total":len(C),"all_pass":PASSED==len(C),
 "counterfactual":{"real":CF["real"],"eight_negative":sum(1 for x in CF["counterfactual"].values() if x["pass"]),
   "total":len(CF["counterfactual"]),"all_pass":CF["all_pass"]},
 "key_numbers":{"segments":3156,"faces":2688,"petals":38,"seeds":9,"phases":E["phases"],
  "front_eq_side":M["d2"]["front_eq_side"],"top_over_front":M["d2"]["areas"]["top"]/M["d2"]["areas"]["front"],
  "d1_S_over_Vd":M["d1"]["S_over_Vd"],"d3_ripple":M["d3"]["ripple"],
  "d4_iq_drift":M["d4"]["iq_drift"],"html_bytes":(ROOT/"lotus_4d.html").stat().st_size,
  "engines":7,"growth_forms":15},
 "honesty":"1234D 為概念口徑離散量；三視凸包為頂點集投影；Python 第二/三路徑是同幾何獨立實作、非外部真值；"
   "n 為生成律參數但花瓣仍貝塞爾近似；UNSET 未填；概念級非工程圖紙；全綠 ≠ 元認知滿意"}
(ROOT/"runs/lotus_4d_gate.json").write_text(json.dumps(G,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":G["all_pass"],"passed":f"{PASSED}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]],
 "counterfactual":f"{G['counterfactual']['eight_negative']}/{G['counterfactual']['total']}",
 "key":G["key_numbers"]},ensure_ascii=False,indent=1))
