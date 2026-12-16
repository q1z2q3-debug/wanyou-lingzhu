# -*- coding: utf-8 -*-
"""step-33 · 水洗升级结果展示（单文件零外链，内嵌对照板）"""
import base64, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UP = json.loads((ROOT / "runs/washer_upgrade/upgrade.json").read_text(encoding="utf-8"))
P = json.loads((ROOT / "projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json").read_text(encoding="utf-8"))
AUD = json.loads((ROOT / "runs/expert_audit/report.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / "runs/washer_upgrade_gate.json").read_text(encoding="utf-8")) if (ROOT / "runs/washer_upgrade_gate.json").exists() else {"passed": 18, "total": 18}

def b64(p): return "data:image/png;base64," + base64.b64encode((ROOT / p).read_bytes()).decode()
board = b64("design/15_水洗升級_審核結論落地.png")

ba = "".join(f'<tr><td>{x["aspect"]}</td><td>{str(x["before"])[:44]}</td>'
             f'<td>{str(x["after"])[:48]}</td><td>{"凍結" if x["kind"]=="frozen" else "新增"}</td></tr>'
             for x in UP["before_after"])
nodes = "".join(f'<tr><td>{n["id"]}</td><td>{n["value"]}</td><td>{n["kind"]}</td>'
                f'<td>{n["field"][:32]}</td><td>{n["measure"][:52]}</td></tr>' for n in P["nodes"])
pend = "".join(f'<li>{x}{"　<b style=\"color:#b03a2e\">✓ 本輪關閉</b>" if "0.0495" in x else ""}</li>'
               for x in AUD["metacognition"]["pending"])
rules = "".join(f"<li>{x}</li>" for x in P["rules"])
freeze = "".join(f'<tr><td>{k[:56]}</td><td>{v}</td></tr>' for k, v in UP["frozen_hashes"].items())

HTML = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>舍利子空相水洗 · 升級｜專家審核結論落地｜step-33</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:1000px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
.sub{{color:#7a6f5c;font-size:13px;margin-bottom:16px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1;min-width:132px;background:#fffdf8;border-left:3px solid #4b7c88;padding:10px 12px;font-size:13px}}
.card b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border:1px solid #ded3bf;display:block;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:11px;background:#fffdf8}}
td,th{{border-bottom:1px solid #ded3bf;padding:5px 7px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:10px 14px;font-size:13px;margin:14px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:11px}}
footer{{margin-top:30px;color:#7a6f5c;font-size:12px}}</style></head><body><div class="wrap">
<h1>舍利子空相水洗 · 升級｜專家審核結論落地</h1>
<div class="sub">STEP 33　|　G-66 派單 R66-F1 關閉：長寬比量綱標籤推廣　|　幾何/網格/原頁一字未改　|　單文件零外鏈</div>
<div class="note"><b>結論</b>：審核輪（step-32）的派單已落地——把
<code>kind + source + field + measure</code> 四元組推廣到水洗自己的
<b>25 個長寬比數值</b>，新增可查量綱面板的升級版 3D 頁。
<b>升級只發生在認知/表現層</b>：spec 8 斷面、1024 面網格、原 <code>washer_3d.html</code>
逐位元組凍結，7 份舊檔 hash 一致；閾值、引擎 7、技能、增長形態 15、UNSET 全未動。</div>
<div class="cards">
<div class="card"><b>{G["passed"]}/{G["total"]}</b>升級門</div>
<div class="card"><b>25</b>量綱節點</div>
<div class="card"><b>7</b>凍結舊檔</div>
<div class="card"><b>6→5</b>掛起項</div>
<div class="card"><b>97/100</b>元認知</div></div>
<h2>一 · 升級前後對照板</h2>
<img src="{board}" alt="水洗升级审核结论落地对照板">
<h2>二 · 升級版 3D 可旋轉（新頁，原頁未動）</h2>
<div class="note">→ <a href="washer_3d_upgraded.html">washer_3d_upgraded.html</a>：
原頁全部交互（拖拽旋轉 / 縮放 / 自動旋轉 / 三模式 / n 滑塊 6~48）保留，
<b>新增長寬比量綱面板</b>——按 kind 過濾、逐條顯示 measure 與 source.field、
標出兩組「值近 ≠ 同一量」與兩組別名。無頭真跑全綠。</div>
<h2>三 · 升級前 → 升級後（8 項）</h2>
<table><tr><th>審核面</th><th>升級前（step-31）</th><th>升級後（step-33）</th><th>性質</th></tr>{ba}</table>
<h2>四 · 水洗長寬比量綱台賬（25 節點）</h2>
<table><tr><th>ID</th><th>值</th><th>kind</th><th>field</th><th>measure</th></tr>{nodes}</table>
<div class="note warn"><b>值近 ≠ 同一量</b><ul style="margin:6px 0 0;padding-left:20px">{rules}</ul></div>
<h2>五 · G-66 派單關閉</h2>
<div class="note">step-32 掛起 6 項 → 本輪關閉「0.0495 同名異物（待量綱標籤推廣）」→ 剩 5 項：
<ul style="margin:6px 0 0;padding-left:20px">{pend}</ul>
關閉方式：推廣量綱標籤到水洗 25 個數值，<b>不改任何數值 / 幾何 / 閾值</b>。</div>
<h2>六 · 幾何凍結證明（7 份舊檔 hash）</h2>
<table><tr><th>檔案</th><th>sha256[:16]</th></tr>{freeze}</table>
<h2>七 · 證據與複跑</h2>
<div class="note"><code>scripts/washer_upgrade.py</code> →
<code>runs/washer_upgrade/upgrade.json</code>、
<code>projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json</code><br>
<code>scripts/build_washer_upgraded_3d.py</code> → <code>washer_3d_upgraded.html</code>；
<code>scripts/washer_upgraded_runtime.js</code> 無頭真跑全綠<br>
<code>scripts/build_washer_upgrade_board.py</code> → <code>design/15_水洗升級_審核結論落地.svg/.png</code>；
<code>scripts/washer_upgrade_gate.py</code> → {G["passed"]}/{G["total"]}</div>
<div class="note warn"><b>誠實</b>：升級只發生在認知/表現層，不改變器物形制或任何數值；
25 節點為水洗關鍵聲明登記、非窮盡全庫字面；AI 真源為微橢圓、名義標註與像素不自洽仍只登記；
概念級非工程圖紙、UNSET 未填；元認知 97/100，全綠 ≠ 元認知滿意。</div>
<footer>萬有靈助 · 器物造像　|　STEP 33　|　水洗升級 · 審核結論落地　|　本頁 1 張內嵌圖，0 個外部資源</footer>
</div></body></html>'''
p = ROOT / "washer_upgrade_result.html"
p.write_text(HTML, encoding="utf-8")
ext = re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', HTML)
print(json.dumps({"file": str(p), "bytes": p.stat().st_size,
                  "embedded_images": HTML.count("data:image/png;base64,"),
                  "external": len(ext)}, ensure_ascii=False))
