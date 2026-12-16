# -*- coding: utf-8 -*-
"""step-35 · 悬置声明落实链（吃一堑长一智 / 学即行）

把 R68 那一堑抽象成可机检规则：

  任何「只登记 / 只作旁证 / 不取平均 / 冲突只登记 / 降历史旁证 / UNSET 未填 /
  非工程尺寸 / 名义标注」这类**悬置声明**，必须带 disposition：
    · active_layer：它在哪一层产物生效
    · inert_layer ：它明确不生效于哪一层产物
  且必须绑定可跑证据（产物字段 + 门项），否则「声明」与「几何/产物」又会脱开。

**关键判据对象定义**：全库 1022 次悬置措辞里绝大多数是 CHANGELOG/retro/
progress/结果页对历史的**叙述回响**，不是待办债。只把「权威声明位点」
（spec.status / measurements.honesty / 台账 rules / gate.honesty / audit.md /
SKILL.md）收成节点；回响只计数不绑定。第一版若全扫即判据对象定义错。

evaluate(registry, root) 为纯函数，供 gate 与反事实测试共用。
复跑：python3 scripts/claim_chain.py
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/claim_chain"; OUT.mkdir(parents=True, exist_ok=True)

DEFERRED = re.compile(r"只登记|只作旁证|只作形制旁證|只作形制旁证|只登記|衝突只登記|冲突只登记|"
                      r"不取平均|不静默混用|不靜默混用|降历史旁证|降歷史旁證|不删不改名|不刪不改名|"
                      r"UNSET 未填|非工程尺寸|非工程圖紙|名義標註|名义标注|不出正投影")
ACTIVE = re.compile(r"已按像素校正|須進幾何門|须进几何门|显式分层|顯式分層|"
                    r"落实到几何层|落進幾何層|派單落地|派单落地|量綱標籤推廣|"
                    r"閉環|已關閉派單|聲明在哪層產物生效|声明在哪层产物生效")
# 否定/无关语境排除（检测对象定义修正，显式计数不静默丢弃）
EXCLUDE = re.compile(r"从未生效|可关闭|可關閉|单独关闭|單獨關閉|先查|经验第|經驗第|"
                     r"淡青|校验层|檢驗層|形制旁證")

# ---------- 权威声明位点 ----------
def nodes_from_json(path, obj, prefix=""):
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            fp = f"{prefix}.{k}" if prefix else k
            if k in ("status","honesty","form_truth","inherited","derived_from","mode","role",
                     "dispatch","dispatch_closed","closed_note","conclusion","note","claim",
                     "kind","rule","effective") and isinstance(v, str) and len(v) > 8:
                out.append((fp, v))
            out += nodes_from_json(path, v, fp)
            for r in (v if isinstance(v, list) and k in ("rules","invariants","items") else []):
                if isinstance(r, str) and len(r) > 8: out.append((f"{fp}[]", r))
    return out

def build_registry():
    nodes, echoes, excluded = [], {}, []
    # 1) JSON 权威位点
    jpaths = (list((ROOT/"specs").glob("*.json"))
              + list((ROOT/"runs").rglob("measurements.json"))
              + list((ROOT/"runs").rglob("upgrade.json"))
              + list((ROOT/"runs").rglob("*gate.json"))
              + list((ROOT/"projects").rglob("ratio_profile/*.json")))
    for p in sorted(set(jpaths)):
        rel = str(p.relative_to(ROOT))
        try: obj = json.loads(p.read_text(encoding="utf-8"))
        except Exception: continue
        for fp, txt in nodes_from_json(rel, obj):
            if DEFERRED.search(txt) or ACTIVE.search(txt):
                nodes.append({"file":rel,"locator":fp,"text":txt[:220]})
    # 2) Markdown 权威位点
    mpaths = [ROOT/"agent/metacognition/audit.md"] + sorted((ROOT/"skills").glob("*/SKILL.md"))
    for p in mpaths:
        rel = str(p.relative_to(ROOT))
        for i, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if (DEFERRED.search(l) or ACTIVE.search(l)) and len(l.strip()) > 10:
                if EXCLUDE.search(l):
                    excluded.append({"file":rel,"locator":f"L{i}","text":l.strip()[:120],
                                     "reason":"否定/無關語境（非落實聲明）"})
                else:
                    nodes.append({"file":rel,"locator":f"L{i}","text":l.strip()[:220]})
    # 3) 叙述回响只计数
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix not in (".md",".json",".html",".py",".svg"): continue
        if ".git" in p.parts: continue
        try: t = p.read_text(encoding="utf-8")
        except Exception: continue
        n = len(DEFERRED.findall(t))
        if n: echoes[str(p.relative_to(ROOT))] = n
    return nodes, echoes, excluded

# ---------- disposition：每条悬置声明绑定到产物层 + 门项 ----------
def bind(n):
    """返回 (kind, active_layer, inert_layer, evidence, gate_item)"""
    t, f, loc = n["text"], n["file"], n["locator"]
    # 已落实（生效层）
    if "已按像素校正" in t or "geometry_scale" in t and "名義標註" in t:
        return ("active","v2 幾何層（specs/washer_biconical_v2_truth.json）","",
                [("specs/washer_biconical_v2_truth.json","geometry_scale.H_over_D",0.6049)],
                "washer_ratio_gate R-8")
    if "只登记的标注" in t or "只登記的標註" in t or "须声明在哪层" in t or "須聲明在哪層" in t:
        return ("active","v2 幾何門（washer_ratio_gate R-8 / R-10）","",
                [("runs/washer_ratio_gate.json","all_pass",True)], "washer_ratio_gate R-8")
    if "整体尺度类比值须进几何门" in t or "整體尺度類比值須進幾何門" in t:
        return ("active","washer_ratio_gate R-8","",
                [("runs/washer_ratio_gate.json","checks.R-8 v2 H/D = 0.6049 且 H=211.715.pass",True)],
                "washer_ratio_gate R-8")
    if "整體 H/D 須進幾何門" in t or "整体尺度类比值须进几何门" in t:
        return ("active","washer_ratio_gate R-8（整體 H/D 驗收項）","",
                [("runs/washer_ratio_gate.json","checks.R-8 v2 H/D = 0.6049 且 H=211.715.pass",True)],
                "washer_ratio_gate R-8")
    if "量綱標籤推廣" in t and ("不改任何數值" in t or "不改任何数值" in t):
        return ("active","ratio_profile 四元組（標籤推廣）","數值 / 幾何 / 閾值層（明確不改）",
                [("projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json","dispatch_closed",True)],
                "washer_upgrade_gate U-7")
    if "量綱標籤推廣" in t and ("關閉" in t or "关闭" in t):
        return ("active","projects/bodhi-water-washer/ratio_profile/ 四元組","",
                [("projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json","dispatch_closed",True)],
                "washer_upgrade_gate U-7")
    if "派單落地" in t or "派单落地" in t:
        return ("active","washer_upgrade_result.html / ratio_profile","",
                [("runs/washer_upgrade_gate.json","all_pass",True)], "washer_upgrade_gate U-7")
    if "OUTCOME" in t:  # 占位防呆，不应出现
        return ("deferred","","",[], "")
    # 明确不生效（inert layer）
    if "非 v2 幾何 H" in t or "不是名義標註" in t:
        return ("inert","","v2 幾何層（geometry_scale.H / H_over_D）",
                [("specs/washer_biconical_v2_truth.json","geometry_scale.H_over_D",0.6049),
                 ("specs/washer_biconical_v2_truth.json","geometry_scale.H",211.715)],
                "washer_ratio_gate R-10")
    if "只作形制旁" in t or "不出正投影" in t or "形制旁" in t:
        return ("inert","","正投影復刻數值層（不取平均、不回填幾何）",
                [("runs/washer_ratio_truth/measurements.json","measurements.C_orthographic.height_over_equator",0.6049)],
                "washer_ratio_gate R-3")
    if "不取平均" in t or "不靜默混用" in t or "不静默混用" in t:
        return ("inert","","平均/混用層（三份讀數並列登記）",
                [("runs/washer_ratio_truth/measurements.json","arbitration.effective","step-31 四真源组的渲染三视正视图（0.6049）")],
                "washer_ratio_gate R-4")
    if "降歷史旁" in t or "降历史旁" in t or "不刪不改名" in t or "不删不改名" in t:
        return ("inert","","舊檔（一字未改，固定基準 diff）",
                [("runs/washer_upgrade_gate.json","checks.U-5 基准 diff 内旧档零变更.pass",True)],
                "washer_ratio_gate R-14")
    if "UNSET 未填" in t:
        return ("inert","","工藝常數層（不填、不臆造）",
                [("runs/washer_ratio_gate.json","checks.R-18 体系不膨胀.pass",True)],
                "washer_ratio_gate R-18")
    if "非工程" in t or "概念級" in t or "概念级" in t:
        return ("inert","","工程/NURBS 殼體層（不自稱可加工）",
                [("runs/washer_biconical_v2/manifest.json","honesty","概念级网格；工艺常数 UNSET 不填；非经工艺确认的生产模型")],
                "washer_ratio_gate R-11")
    if "名義標註" in t or "名义标注" in t or "名義尺度" in t:
        return ("inert","","v2 幾何尺度層（nominal_scale ≠ geometry_scale）",
                [("specs/washer_biconical_v2_truth.json","nominal_scale.height",250.0),
                 ("specs/washer_biconical_v2_truth.json","geometry_scale.H",211.715)],
                "washer_ratio_gate R-10")
    if "只登記" in t or "只登记" in t or "衝突" in t or "冲突" in t:
        return ("inert","","幾何層（衝突只登記，已由 R-8 校正）",
                [("specs/washer_biconical_v2_truth.json","geometry_scale.H_over_D",0.6049)],
                "washer_ratio_gate R-8")
    return ("deferred","","",[], "")   # 未绑定 → 门必须判红

def read_field(rel, fp):
    """按点路径实读产物字段；支持 .pass 后缀与 [] 索引"""
    p = ROOT / rel
    if not p.exists(): return None
    o = json.loads(p.read_text(encoding="utf-8"))
    want_pass = fp.endswith(".pass")
    if want_pass: fp = fp[:-5]
    # checks 键名本身含小数（如 "R-8 v2 H/D = 0.6049 ..."），不能按 "." 拆
    if fp.startswith("checks.") and isinstance(o, dict) and "checks" in o:
        key = fp[len("checks."):]
        ck = o["checks"]
        hit = next((k for k in ck if k == key or k.startswith(key)), None)
        if hit is None: return None
        return ck[hit].get("pass") if want_pass and isinstance(ck[hit],dict) else ck[hit]
    for part in fp.split("."):
        if isinstance(o, dict):
            # 支持 checks 里带空格的键名
            if part in o: o = o[part]
            else:
                hit = [k for k in o if k.startswith(part+" ") or k == part]
                if not hit: return None
                o = o[hit[0]]
        else: return None
    if want_pass and isinstance(o, dict): return o.get("pass")
    return o

def evaluate(reg, root=ROOT, spec_override=None, measurement_override=None):
    """检查器：gate 与反事实测试共用；override 只在内存注入变体，不写盘"""
    global ROOT
    ROOT = root
    c = {}
    nodes = reg["nodes"]; ech = reg["echoes"]
    unbound = [n["id"] for n in nodes if not n["disposition"]["gate_item"]]
    c["unbound_zero"] = not unbound
    # 生效层证据逐条实读一致
    bad, checked = [], 0
    for n in nodes:
        d = n["disposition"]
        if d["kind"] != "active": continue
        for e in d["evidence"]:
            rel, fp, exp = (e["file"],e["field"],e["expect"]) if isinstance(e,dict) else e
            got = read_field(rel, fp); checked += 1
            if isinstance(exp, float):
                if got is None or abs(float(got)-exp) > 1e-3: bad.append((n["id"],fp,got,exp))
            elif got != exp: bad.append((n["id"],fp,str(got)[:60],str(exp)[:60]))
    c["active_evidence_ok"] = not bad and checked > 0
    # inert 层反噬：声明不生效于几何层的名义值不得出现在 v2 几何字段
    back = []
    S2 = spec_override if spec_override is not None else json.loads((root/"specs/washer_biconical_v2_truth.json").read_text(encoding="utf-8"))
    if abs(S2["geometry_scale"]["H_over_D"]-0.7143) < 1e-4: back.append("0.7143 回流到 geometry_scale.H_over_D")
    if abs(S2["geometry_scale"]["H"]-250.0) < 1e-3: back.append("250 回流到 geometry_scale.H")
    c["no_backflow"] = not back
    # 文本层与产物层读数一致（活的落实链检查）
    M = measurement_override if measurement_override is not None else json.loads((root/"runs/washer_ratio_truth/measurements.json").read_text(encoding="utf-8"))
    A = M["measurements"]["A_axon_wire"]["view_height_over_width"]
    B = M["measurements"]["B_render_product"]["view_height_over_width"]
    hn = M["honesty"]
    c["honesty_bound_to_measured"] = (f"{A:.4f}" in hn or "A_axon_wire" in hn) and \
                                     (f"{B:.4f}" in hn or "B_render_product" in hn)
    # 回响与权威位点分离
    c["echo_separated"] = sum(ech.values()) > len(nodes) and \
        not any(n["file"] in ("CHANGELOG.md","agent/guidance/retro.md","progress.html") for n in nodes)
    c["authoritative_only"] = all(n["file"].startswith(("specs/","runs/","projects/","agent/metacognition/","skills/")) for n in nodes)
    kc = {k:sum(1 for n in nodes if n["disposition"]["kind"]==k) for k in ("active","inert","deferred")}
    c["nodes_nontrivial"] = len(nodes) >= 20 and kc["deferred"] == 0 and \
        kc["active"] >= 8 and kc["inert"] >= 50
    c["excluded_explicit"] = reg.get("excluded_count",0) > 0 and \
        all("reason" in x for x in reg.get("excluded",[]))
    return {"checks":c,"unbound":unbound,"bad_active":bad,"backflow":back,
            "nodes":len(nodes),"echo_hits":sum(ech.values()),
            "active_evidence_checked":checked,
            "all_pass":all(c.values())}

def main():
    nodes, echoes, excluded = build_registry()
    reg_nodes = []
    for i, n in enumerate(nodes, 1):
        kind, a, il, ev, gi = bind(n)
        reg_nodes.append({"id":f"C{i:03d}",**n,
                          "disposition":{"kind":kind,"active_layer":a,"inert_layer":il,
                                         "evidence":[{"file":r,"field":f,"expect":e} for r,f,e in ev],
                                         "gate_item":gi}})
    reg = {
        "version":"step-35","name":"懸置聲明落實鏈（吃一塹長一智 / 學即行）",
        "rule":"任何『只登記 / 只作旁證 / 不取平均 / 衝突只登記 / 降歷史旁證 / UNSET 未填 / "
               "非工程 / 名義標註』聲明，必須帶 disposition（生效層 + 明確不生效層）並綁定"
               "產物欄位與門項；聲明與幾何/產物脫開即判紅",
        "scope":{"authoritative":"specs/*.json、runs/**/measurements.json、runs/**/upgrade.json、"
                 "runs/**/*gate.json、projects/**/ratio_profile/*.json、audit.md、skills/*/SKILL.md",
                 "echo_only":"CHANGELOG / retro / progress / 結果頁 / README 的歷史複述只計數不綁定",
                 "why":"全庫 1022 次措辭絕大多數是敘述回響；若全掃即判據對象定義錯（R63 同族）"},
        "checks_spec":["未綁定節點 = 0","生效層證據逐條實讀一致","不生效層反噬檢查",
                       "文本層讀數與產物層實測一致","回響與權威位點分離","節點數與種類非平凡"],
        "nodes":reg_nodes,"echoes":echoes,
        "excluded":excluded,"excluded_count":len(excluded),
        "honesty":"處置為機制輪：不改幾何 / 閾值 / 真源 / 舊檔；只新增掃描與門，"
                  "並把一條仍活著的文字層↔產物層斷裂修到實測口徑；UNSET 未填；概念級非工程圖紙",
    }
    ev = evaluate(reg)
    reg["evaluation"] = {k:v for k,v in ev.items() if k != "checks"}
    (OUT/"registry.json").write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"nodes":len(reg_nodes),"echo_hits":sum(echoes.values()),
                      "echo_files":len(echoes),"unbound":len(ev["unbound"]),
                      "bad_active":len(ev["bad_active"]),"backflow":len(ev["backflow"]),
                      "all_pass":ev["all_pass"],"checks":ev["checks"]},ensure_ascii=False,indent=1))

if __name__=="__main__": main()
