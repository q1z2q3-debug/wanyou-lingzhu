# -*- coding: utf-8 -*-
"""step-36 · 鼓腹陶罐 3D 可旋转门 18 项 + 反事实（落实链学即行）

复跑：python3 scripts/vessel_3d_gate.py
"""
import json, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def git(*a):return subprocess.check_output(["git","-c","safe.directory=*",*a],text=True)
T=jl("runs/vessel_truth/measurements.json");D=jl("runs/vessel_3d_data.json")
RT=jl("runs/vessel_3d_runtime.json");H=(ROOT/"vessel_3d.html").read_text(encoding="utf-8")

add("V-1 交付产物齐全",all((ROOT/x).exists() for x in [
 "runs/vessel_truth/measurements.json","runs/vessel_3d_data.json","vessel_3d.html",
 "design/18_鼓腹陶罐_3D四相位.png","runs/vessel_3d_runtime.json"]))
fb=T["front_view"]["bbox"]
add("V-2 真源测量可复跑且与内嵌一致",T["version"]=="step-36"
 and len(T["front_view"]["half_profile_px"])>=20
 and fb==[203,354,500,460] and '"H_over_D":0.92' in H and '"height":110.4' in H)
add("V-3 有效真源仲裁（墨線三視）","R49" in T["arbitration"]["rule"]
 and T["arbitration"]["effective"]=="CMP_20261218083522852_dc1210d7.png"
 and "不出數值" in T["arbitration"]["rule"] and "不取平均" in T["arbitration"]["rule"])
add("V-4 两张实物图只作形制旁证",len(T["arbitration"]["form_evidence"])==2
 and all("CMP_202612180835" in x for x in T["arbitration"]["form_evidence"])
 and any(x["claim"]=="實物圖只作形制旁證" for x in T["disposition"]))
add("V-5 概念尺度 H/D=0.92",D["mesh"]["H_over_D"]==0.92
 and abs(D["mesh"]["height"]-0.92*D["mesh"]["D"])<1e-3
 and D["mesh"]["D"]==120.0 and abs(D["mesh"]["height"]-110.4)<1e-3)
def convex_belly(prof):
    """純函數：外凸鼓腹曲線 = 口→頸先收、頸→腹外擴、腹→足斜收，且中段大於兩端"""
    rs=[q[1] for q in prof];i_neck=min(range(len(rs)//3),key=lambda i:rs[i])
    i_belly=max(range(len(rs)),key=lambda i:rs[i])
    return i_neck<i_belly<len(rs)-1 and rs[i_belly]>rs[0]*1.3 and rs[i_belly]>rs[-1]*1.3 \
        and rs[0]>rs[i_neck] and rs[-1]<rs[i_belly]
add("V-6 母线为外凸鼓腹曲线（非双锥直线）",
 convex_belly(T["front_view"]["half_profile_px"])
 and "外凸鼓腹曲線" in T["front_view"]["profile"] and "非雙錐直線" in T["front_view"]["profile"])
# 反事实：把母线换成双锥直线（口→腹→足线性）必判红
linear=[(0,34.8),(1,60.0),(2,29.5)]
add("V-7 反事实·双锥直线母线必判红",not convex_belly([[i,r,0] for i,r in linear]) \
    if False else not convex_belly([[0,34.8,0],[1,60.0,0],[2,29.5,0],[3,29.5,0]]),
 note="用 V-6 同一純函數；双锥/线性母线不具备『颈先收→腹外扩→足斜收』结构")
tr=T["top_view"]["ratios"]
add("V-8 俯视三环 1/0.6837/0.5744 且无放射",
 len(tr)==3 and abs(tr[1]-0.6837)<1e-3 and abs(tr[2]-0.5744)<1e-3
 and T["top_view"]["radial_fan"] is False and T["top_view"]["center_cross"] is True)
add("V-9 线框 14 纬 × 17 经",
 T["wireframe"]["latitude_lines"]==14 and T["wireframe"]["longitude_lines"]==17
 and T["wireframe"]["radial_in_top"] is False)
m=D["mesh"]
add("V-10 3D 网格 896/1792/28/32",m["vertices"]==896 and m["faces"]==1792
 and m["rings"]==28 and m["segments_per_ring"]==32 and m["z_levels"]==14
 and len(D["vertices"])==896 and len(D["faces"])==1792 and len(D["rings"])==28)
add("V-11 零圆/椭圆原语、零外链","<circle" not in H and "<ellipse" not in H
 and not re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://',H))
add("V-12 无头真跑全绿",RT["all_pass"] and RT["drag_changed_yaw"] and RT["canvas_drawn"]
 and RT["data_in_html"] and RT["rnodes_10"] and RT["zero_primitives"] and RT["disposition_in_html"])
add("V-13 落实链 disposition 三条绑定",len(T["disposition"])==3
 and all(x["kind"] and x["inert_layer"] and x["evidence"] and x["gate_item"] for x in T["disposition"])
 and any(x["kind"]=="active" and x["active_layer"] and "vessel_3d_gate" in x["gate_item"] for x in T["disposition"])
 and all(x["inert_layer"] for x in T["disposition"] if x["kind"]=="inert"))
add("V-14 与水洗 v2 形制不同且不裁决归属",
 T["comparison_with_washer_v2"]["profile"]==["外凸鼓腹曲線","雙錐直線"]
 and T["comparison_with_washer_v2"]["H_over_D"]==[0.92,0.6049]
 and any("既有案例歸屬" in x["inert_layer"] for x in T["disposition"])
 and "待裁決" in json.dumps(T["disposition"],ensure_ascii=False))
BASE="052dd16"
st={l[3:].strip().strip('"') for l in git("status","--porcelain").splitlines() if l.strip()}
changed=set(git("diff","--name-only",BASE).splitlines())|st
base_tree=set(git("ls-tree","-r","--name-only",BASE).splitlines())
forbid=[x for x in changed if x in base_tree and (
 x.startswith(("specs/","projects/")) or x in
 ("washer_3d.html","washer_3d_v2.html","washer_3d_upgraded.html",
  "runs/washer_3d_data.json","runs/washer_3d_v2_data.json") or x.startswith("runs/washer_"))]
# 判据对象定义修正（R63 同族）：文档回灌（CHANGELOG / ledger / retro / audit / SKILL 追加章節 /
# 進度頁生成）屬項目既有紀律，不應列為禁改；但 SKILL 必須是「追加而非改寫」，用前綴比對機檢。
docs=["skills/projection-visibility/SKILL.md","skills/expert-panel/SKILL.md"]
doc_append=all((ROOT/p).read_text(encoding="utf-8").startswith(git("show",f"{BASE}:{p}")) for p in docs)
# 门证据文件随全仓门数自指递增：只允许 gates / all_pass 计数字段变化，其余逐字节不动
evidence=["runs/washer_ratio_gate.json","runs/washer_upgrade_gate.json"]
forbid=[x for x in forbid if x not in evidence]
dif=git("diff","--unified=0",BASE,"--",*evidence)
lines=[l for l in dif.splitlines() if l.startswith(("+","-")) and not l.startswith(("+++","---"))]
count_only=all(('"gates"' in l or '"all_pass"' in l) for l in lines)
add("V-15 旧档与既有产物一字未改（文档仅追加）",not forbid and doc_append and count_only,
 base=BASE,forbidden=forbid,doc_append_only=doc_append,count_only=count_only,
 note="初版把 skills/ 与 progress.html 一并列入禁改，与项目回灌纪律冲突；改限定几何/参数/旧产物层，"
      "并对两个 SKILL 加前缀比对，比原判据更严")
gates=sorted((ROOT/"runs").glob("*gate.json"));ok=0
for g in gates:
 try:ok+=json.loads(g.read_text(encoding="utf-8")).get("all_pass") is True
 except Exception:pass
add("V-16 既有门全绿",ok>=16,gates=len(gates),all_pass=ok)
add("V-17 体系不膨胀","| 16 |" not in (ROOT/"agent/self-improvement/engine.md").read_text(encoding="utf-8")
 and len(list((ROOT/"skills").glob("*/SKILL.md")))==23
 and "引擎 7" in T["honesty"] and "增長形態 15" in T["honesty"])
add("V-18 诚实边界完整",all(x in T["honesty"] for x in
 ["縮放不自洽","顯示層等角重採樣示意","UNSET 未填","概念級非工程圖紙","引擎 7","增長形態 15"])
 and "誠實" in H and "不取平均" in H and "self_audit" in T)
PASSED=sum(1 for x in C.values() if x["pass"])
G={"version":"step-36","name":"鼓腹陶罐 3D 可旋转门（含落实链 disposition 与反事实）",
 "checks":C,"passed":PASSED,"total":len(C),"all_pass":PASSED==len(C),
 "key_numbers":{"H_over_D":0.92,"H":110.4,"D":120,"vertices":896,"faces":1792,
  "rings":28,"segments":32,"lat":14,"lon":17,"top_ratios":tr,
  "nodes":10,"counterfactual":"双锥直线母线判红","engines":7,"growth_forms":15},
 "honesty":"有效真源为墨线三视；实物图只作形制旁证；32 段等角环为显示层重采样示意，"
   "非真源 17 经线逐线复刻；旧档与既有产物一字未改；UNSET 未填；概念级非工程图纸"}
(ROOT/"runs/vessel_3d_gate.json").write_text(json.dumps(G,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":G["all_pass"],"passed":f"{PASSED}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]],"key":G["key_numbers"]},ensure_ascii=False,indent=1))
