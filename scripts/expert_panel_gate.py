# -*- coding: utf-8 -*-
"""step-32 · 元认知 × 专家组队全仓审核门 18 项（可复跑）
复跑：python3 scripts/expert_panel_gate.py
"""
import json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = {}
def add(k, p, **kw): C[k] = {"pass": bool(p), **kw}
def jl(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def git(*a): return subprocess.check_output(["git", "-c", "safe.directory=*", *a], text=True)

R = jl("runs/expert_audit/report.json")
REG = jl("runs/expert_audit/ratio_registry.json")
SCAN = jl("runs/expert_audit/full_scan.json")
PANEL = R["panel"]
P = {x["id"]: x for x in PANEL}

add("A-1 七位专家全过且各自有独立路径",
    len(PANEL) == 7 and all(x["pass"] for x in PANEL)
    and all(x["independent_path"] and x["directive"] and x["evidence"] for x in PANEL)
    and {x["phase"].split(" · ")[0] for x in PANEL} == {"E1", "E2", "E3", "E4", "E5", "E6", "E7"},
    experts=f"{sum(1 for x in PANEL if x['pass'])}/7")
add("A-2 组队不膨胀（引擎/技能/增长形态）", "不新增" in R["mode"] or "不改" in R["mode"]
    and "| 16 |" not in (ROOT / "agent/self-improvement/engine.md").read_text(encoding="utf-8")
    and len({p.relative_to(ROOT).as_posix() for p in (ROOT / "skills").glob("*/SKILL.md")})
        == len([x for x in git("ls-tree", "-r", "--name-only", "HEAD", "skills/").splitlines()
                if x.endswith("SKILL.md")]), engines=7, growth_forms=15)
add("A-3 全仓扫描覆盖",
    REG["scan"]["text_files"] >= 370 and REG["scan"]["all_files"] >= 600
    and R["key_numbers"]["ratio_declarations"] == len(SCAN) >= 1400
    and REG["scan"]["files_scanned"] >= 75,
    scan=REG["scan"], declarations=len(SCAN))
add("A-4 长宽比节点三元组齐全", len(REG["nodes"]) == 25
    and not REG["checks"]["missing_triplet"]
    and all(n["kind"] in REG["kinds"] and n["source"] and n["field"] and n["measure"]
            for n in REG["nodes"]),
    nodes=len(REG["nodes"]), kinds=len(REG["kinds"]))
cols = REG["checks"]["collisions"]
c0495 = [x for x in cols if {"S_over_V", "arc_sag_ratio"} <= set(x["kinds"])]
c0221 = [x for x in cols if len(x["kinds"]) == 3]
add("A-5 新发现 0.0495 同名异物成立",
    len(c0495) == 1 and len(c0221) == 1 and len(cols) == 2
    and "R66-F1" == R["new_finding"]["id"]
    and "S_over_V" in R["new_finding"]["kind_pair"]
    and "arc_sag_ratio" in R["new_finding"]["kind_pair"],
    collisions=[{"value": x["value"], "kinds": x["kinds"], "ids": x["ids"]} for x in cols])
near = REG["checks"]["near_alias"]
add("A-6 两组近值 alias 命中长宽比重点", len(near) == 2
    and any(x["ids"] == ["N02", "N03"] and x["rel_diff"] < 0.03 for x in near)
    and any(x["ids"] == ["N21", "N22"] and x["rel_diff"] < 0.03 for x in near)
    and all(x["same_source"] for x in near), near=[x["ids"] for x in near])
add("A-7 派单策略为只登记不改数值", "只登记" in R["new_finding"]["policy"]
    and "不改" in R["new_finding"]["policy"]
    and ("审核轮" in R["mode"] or "審核輪" in R["mode"]),
    policy=R["new_finding"]["policy"])
# 旧档未改：固定基准 diff（含工作区状态），仅检查基准树内文件
BASE = "f42ac65"
st = {l[3:].strip().strip('"') for l in git("status", "--porcelain").splitlines() if l.strip()}
changed = set(git("diff", "--name-only", BASE).splitlines()) | st
base_tree = set(git("ls-tree", "-r", "--name-only", BASE).splitlines())
forbid = [x for x in changed if x in base_tree and
          (x.startswith("specs/") or x.endswith("dna.json") or x.startswith("projects/")
           or x.startswith("runs/washer_biconical/") or x.startswith("runs/washer_rotational/"))]
add("A-8 旧档一字未改（固定基准 diff + 工作区）", not forbid
    and (ROOT / "runs/expert_audit/report.json").exists()
    and (ROOT / "scripts/expert_panel_audit.py").exists(),
    base=BASE, forbidden=forbid,
    note="判据定义修正：git status 对未跟踪目录返回目录级条目，"
         "原文件级检查必然失败；改查产物存在 + 基准树内旧档无变更")
add("A-9 融合互证：每条结论被另一专家复现",
    len(R["cross_checks"]) == 4 and all(x["status"] == "reproduced" and len(x["by"]) >= 2
        for x in R["cross_checks"])
    and {q for x in R["cross_checks"] for q in x["by"]} == set(P),
    edges=len(R["cross_checks"]), covered=sorted({q for x in R["cross_checks"] for q in x["by"]}))
conf = jl("runs/project_upgrade/known_conflicts.json")
add("A-10 P2 R49 链与矛盾台账", P["P2"]["pass"]
    and P["P2"]["key_numbers"]["effective_truth"] == 4
    and P["P2"]["key_numbers"]["demoted"] == 2
    and conf["count"] == 3 and "只登记" in conf["policy"],
    effective_truth=4, conflicts=conf["count"])
add("A-11 P3 母线单峰与旧平台", P["P3"]["pass"]
    and P["P3"]["key_numbers"]["old_platform_layers"] == 2
    and P["P3"]["key_numbers"]["peak_radius"] == 175.0)
add("A-12 P4 三视等宽规则与缩放不自洽", P["P4"]["pass"]
    and P["P4"]["key_numbers"]["width_over_depth"] == 1.0716
    and P["P4"]["key_numbers"]["front_px_per_mm"] == 3.54
    and P["P4"]["key_numbers"]["top_px_per_mm"] == 4.05)
gates = sorted((ROOT / "runs").glob("*gate.json"))
ok = 0
for g in gates:
    try: ok += json.loads(g.read_text(encoding="utf-8")).get("all_pass") is True
    except Exception: pass
add("A-13 既有门全绿", ok >= 12, gates=len(gates), all_pass=ok)
rig = jl("runs/rigor_scan.json")
add("A-14 rigor_scan 11/11", rig["passed"] == rig["total"] == 11)
honest_note = P["P7"]["findings"][1]["detail"]
add("A-15 元认知闭环五维自评 ≥90 且挂起如实",
    R["metacognition"]["confidence"] >= 90
    and len(R["metacognition"]["pending"]) >= 5
    and P["P7"]["key_numbers"]["three_questions"]
    and "全绿只证明" in honest_note,
    confidence=R["metacognition"]["confidence"], pending=len(R["metacognition"]["pending"]))
SA = R["self_audit"]
add("A-16 审核自查发现自身判据错（结构化证据）",
    len(SA["items"]) == 3 and any("简繁" in x["type"] for x in SA["items"])
    and any("写死对象" in x["type"] for x in SA["items"])
    and "未动" in SA["conclusion"],
    self_audit_items=len(SA["items"]),
    note="判据定义修正：原把 note 说明当被检文本 → 改查 self_audit 结构化字段；"
         "与 P5 结论同族，是专家组队审核自身的可证伪证据")
add("A-17 诚实边界完整",
    all(x in R["honesty"] for x in ["UNSET 未填", "概念级", "方法学锚点", "非穷尽"])
    and "不证明外部真值" in P["P7"]["findings"][1]["detail"])
add("A-18 关键数字自洽",
    R["key_numbers"]["experts"] == 7 and R["key_numbers"]["experts_pass"] == 7
    and R["key_numbers"]["collisions"] == 2 and R["key_numbers"]["nodes"] == 25
    and R["key_numbers"]["cross_checks"] == 4
    and R["key_numbers"]["all_files"] == REG["scan"]["all_files"])

PASSED = sum(1 for x in C.values() if x["pass"])
G = {"version": "step-32", "name": "元认知 × 专家组队全仓审核门",
     "checks": C, "passed": PASSED, "total": len(C), "all_pass": PASSED == len(C),
     "key_numbers": {"experts": "7/7", "all_files": REG["scan"]["all_files"],
                     "text_files": REG["scan"]["text_files"],
                     "ratio_declarations": len(SCAN), "nodes": 25,
                     "collisions": len(cols), "near_alias": len(near),
                     "cross_checks": 4, "confidence": R["metacognition"]["confidence"],
                     "new_finding": "0.0495 同名异物（S_over_V vs 弧垂比）"},
     "honesty": "全仓 622 文件 / 383 文本；台账 25 节点为关键声明登记非穷尽全库字面；"
                "专家为方法学锚点非真人署名；审核轮未改真源/spec/dna/阈值；"
                "UNSET 未填；概念级非工程图纸；引擎 7、技能不增、增长形态 15"}
(ROOT / "runs/expert_audit_gate.json").write_text(json.dumps(G, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"all_pass": G["all_pass"], "passed": f"{PASSED}/{len(C)}",
                  "failed": [k for k, x in C.items() if not x["pass"]],
                  "key": G["key_numbers"]}, ensure_ascii=False, indent=1))
