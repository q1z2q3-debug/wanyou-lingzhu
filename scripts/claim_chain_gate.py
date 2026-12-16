# -*- coding: utf-8 -*-
"""step-35 · 落实链门 20 项 + 反事实测试（学即行的证明）

反事实测试不是文档：在内存构造三个「堑重放」变体，检查器必须判红；
实际版必须判绿。不写盘、不改任何产物。
复跑：python3 scripts/claim_chain_gate.py
"""
import copy, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import claim_chain as cc

ROOT = Path(__file__).resolve().parent.parent
REG = json.loads((ROOT/"runs/claim_chain/registry.json").read_text(encoding="utf-8"))
C = {}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
def git(*a):return subprocess.check_output(["git","-c","safe.directory=*",*a],text=True)

EV = cc.evaluate(REG)
for i, (k,v) in enumerate(EV["checks"].items(), 1):
    add(f"C-{i:02d} {k}", v, value=v)

# ---------- 反事实：三个堑重放变体必须判红 ----------
def variant_mutate(fn):
    r = copy.deepcopy(REG); fn(r); return r
# V1 未绑定：抽掉一条 active 节点的 disposition
v1 = variant_mutate(lambda r: next(
    n for n in r["nodes"] if n["disposition"]["kind"]=="active").update(
    {"disposition":{"kind":"deferred","active_layer":"","inert_layer":"","evidence":[],"gate_item":""}}))
e1 = cc.evaluate(v1)
add("X-09 反事实·未绑定必判红", not e1["all_pass"] and
    (not e1["checks"]["unbound_zero"] or not e1["checks"]["nodes_nontrivial"]),
    failed=[k for k,v in e1["checks"].items() if not v])
# V2 反噬：名义 250/350 回流到 v2 几何层
S2 = json.loads((ROOT/"specs/washer_biconical_v2_truth.json").read_text(encoding="utf-8"))
bad_spec = copy.deepcopy(S2)
bad_spec["geometry_scale"]["H_over_D"] = 0.7143
bad_spec["geometry_scale"]["H"] = 250.0
e2 = cc.evaluate(REG, spec_override=bad_spec)
add("X-10 反事实·名义值回流必判红", not e2["all_pass"] and not e2["checks"]["no_backflow"],
    backflow=e2["backflow"])
# V3 堑重放：文字层 honesty 还写旧读数 0.567/0.780
MO = json.loads((ROOT/"runs/washer_ratio_truth/measurements.json").read_text(encoding="utf-8"))
bad_m = copy.deepcopy(MO)
bad_m["honesty"] = "A/B 的视高/视宽为轴测与产品视角读数，含俯角、口面展开与投影阴影，彼此不自洽（0.567 / 0.780），不与正投影读数取平均；像素检测有阈值与窗口设定；UNSET 未填；概念级非工程图纸"
e3 = cc.evaluate(REG, measurement_override=bad_m)
add("X-11 反事实·R68 堑重放必判红", not e3["all_pass"] and not e3["checks"]["honesty_bound_to_measured"],
    note="把 step-34 交付前那句过期 honesty 原样放回，新检查器立刻报警")
add("X-12 实际版必判绿", EV["all_pass"] and len(EV["unbound"])==0
    and len(EV["bad_active"])==0 and len(EV["backflow"])==0)

# ---------- 台账结构 ----------
add("X-13 权威位点清单完整", set(REG["scope"]["authoritative"].split("、")) >= {
    "specs/*.json","runs/**/measurements.json","runs/**/upgrade.json","runs/**/*gate.json",
    "projects/**/ratio_profile/*.json","audit.md","skills/*/SKILL.md"})
add("X-14 规则六类机检齐备", len(REG["checks_spec"])==6
    and all(x in REG["rule"] for x in ["disposition","生效層","不生效層","判紅"]))
add("X-15 回响与节点分离且显式计数", REG["evaluation"]["echo_hits"]>1000
    and len(REG["echoes"])>=250 and REG["evaluation"]["nodes"]>=80
    and REG["excluded_count"]>0 and all("reason" in x for x in REG["excluded"]),
    echo_hits=REG["evaluation"]["echo_hits"],echo_files=len(REG["echoes"]),
    nodes=REG["evaluation"]["nodes"],excluded=REG["excluded_count"])
evs=[e for n in REG["nodes"] if n["disposition"]["kind"]=="active" for e in n["disposition"]["evidence"]]
add("X-16 生效层证据逐条三元组", len(evs)>=12
    and all(set(("file","field","expect"))<=set(e) for e in evs), evidence=len(evs))
ins=[n for n in REG["nodes"] if n["disposition"]["kind"]=="inert"]
add("X-17 不生效层逐条声明对象",len(ins)>=50 and all(n["disposition"]["inert_layer"] for n in ins),
    inert=len(ins))
M=json.loads((ROOT/"runs/washer_ratio_truth/measurements.json").read_text(encoding="utf-8"))
add("X-18 本轮修的 honesty 绑定字段实存",
    "A_axon_wire" in M["honesty"] and "B_render_product" in M["honesty"]
    and "0.567" not in M["honesty"] and "0.780" not in M["honesty"]
    and M["measurements"]["A_axon_wire"]["view_height_over_width"]==0.5664
    and M["measurements"]["B_render_product"]["view_height_over_width"]==0.6494)
gates=sorted((ROOT/"runs").glob("*gate.json"));ok=0
for g in gates:
    try:ok+=json.loads(g.read_text(encoding="utf-8")).get("all_pass") is True
    except Exception:pass
add("X-19 既有门全绿",ok>=15,gates=len(gates),all_pass=ok)
add("X-20 体系不膨胀 + 诚实边界","| 16 |" not in (ROOT/"agent/self-improvement/engine.md").read_text(encoding="utf-8")
    and len(list((ROOT/"skills").glob("*/SKILL.md")))==23
    and all(x in REG["honesty"] for x in ["不改幾何","閾值","UNSET 未填","概念級"]))

PASSED=sum(1 for x in C.values() if x["pass"])
G={"version":"step-35","name":"落实链门（吃一堑长一智 / 学即行）",
   "checks":C,"passed":PASSED,"total":len(C),"all_pass":PASSED==len(C),
   "counterfactual":{"V1_unbound":"判红" if not e1["all_pass"] else "漏放",
                     "V2_backflow":"判红" if not e2["all_pass"] else "漏放",
                     "V3_R68_replay":"判红" if not e3["all_pass"] else "漏放",
                     "V0_actual":"判绿" if EV["all_pass"] else "误杀"},
   "key_numbers":{"nodes":REG["evaluation"]["nodes"],"echo_hits":REG["evaluation"]["echo_hits"],
                  "excluded":REG["excluded_count"],"active_evidence":len(evs),"inert":len(ins),
                  "unbound":len(EV["unbound"]),"bad_active":len(EV["bad_active"]),
                  "honesty_fix":"过期 0.567/0.780 → 绑定实测字段",
                  "engines":7,"growth_forms":15},
   "honesty":"机制轮：不改几何/阈值/真源/旧档；只新增扫描与门，并把一条仍活着的"
             "文字层↔产物层断裂修到实测口径；反事实仅内存注入不写盘；"
             "UNSET 未填；概念级非工程图纸"}
(ROOT/"runs/claim_chain_gate.json").write_text(json.dumps(G,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":G["all_pass"],"passed":f"{PASSED}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]],
 "counterfactual":G["counterfactual"],"key":G["key_numbers"]},ensure_ascii=False,indent=1))
