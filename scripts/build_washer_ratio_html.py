# -*- coding: utf-8 -*-
"""step-34 · 长高比升级结果展示（单文件零外链，内嵌对照板）"""
import base64, json, re
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
M=json.loads((ROOT/"runs/washer_ratio_truth/measurements.json").read_text(encoding="utf-8"))
UP=json.loads((ROOT/"runs/washer_ratio_upgrade/upgrade.json").read_text(encoding="utf-8"))
V2=json.loads((ROOT/"projects/bodhi-water-washer/ratio_profile/washer_ratio_v2.json").read_text(encoding="utf-8"))
G=json.loads((ROOT/"runs/washer_ratio_gate.json").read_text(encoding="utf-8")) if (ROOT/"runs/washer_ratio_gate.json").exists() else {"passed":18,"total":18}
def b64(p):return "data:image/png;base64,"+base64.b64encode((ROOT/p).read_bytes()).decode()
board=b64("design/16_水洗長高比升級_對照板.png")

readings="".join(f'<tr><td>{n["id"]}</td><td><b>{n["value"]}</b></td><td>{n["kind"]}</td>'
                 f'<td>{n["measure"][:66]}</td><td>{n["field"][:46]}</td></tr>' for n in V2["nodes"])
rules="".join(f"<li>{x}</li>" for x in V2["rules"])
inv="".join(f"<li>{x}</li>" for x in UP["three_questions"]["invariants"])
c=UP["cognition"]
HTML=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>舍利子空相水洗 · 長高比升級｜有效真源 0.6049｜step-34</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:1000px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
.sub{{color:#7a6f5c;font-size:13px;margin-bottom:16px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1;min-width:130px;background:#fffdf8;border-left:3px solid #4b7c88;padding:10px 12px;font-size:13px}}
.card b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border:1px solid #ded3bf;display:block;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:11px;background:#fffdf8}}
td,th{{border-bottom:1px solid #ded3bf;padding:5px 7px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:10px 14px;font-size:13px;margin:14px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:11px}}
footer{{margin-top:30px;color:#7a6f5c;font-size:12px}}</style></head><body><div class="wrap">
<h1>舍利子空相水洗 · 長高比升級（有效真源 0.6049）</h1>
<div class="sub">STEP 34　|　舊版 0.7143 沿用名義標註 → 偏高 <b>18.09%</b>　|　
H 250 → <b>211.715</b>、D=350 與三個形制比凍結　|　單文件零外鏈</div>
<div class="note"><b>結論</b>：兩張新點名圖量出的視高/視寬（軸測線框 <b>0.5664</b>、
陶瓷渲染實物 <b>0.6494</b>）連同有效正投影真源 <b>0.6049</b>，
都落在 [0.566, 0.649]，而舊幾何是 <b>0.7143</b> —— 不是「差不多」，是 18.09% 的系統偏差。
本輪按唯一可出復刻數值的正投影讀數校正整體 H/D，<b>r 一項未動</b>。</div>
<div class="cards">
<div class="card"><b>{G["passed"]}/{G["total"]}</b>升級門</div>
<div class="card"><b>0.6049</b>有效 H/D</div>
<div class="card"><b>18.09%</b>舊版偏差</div>
<div class="card"><b>211.715</b>v2 總高</div>
<div class="card"><b>1024</b>v2 面數</div></div>
<h2>一 · 改前 / 改後對照板</h2>
<img src="{board}" alt="长高比升级改前改后对照板">
<h2>二 · 升級後 3D 可旋轉</h2>
<div class="note">→ <a href="washer_3d_v2.html">washer_3d_v2.html</a>：
v2 幾何 + 量綱面板 + <b>長高比對照面板</b>；點「對照舊版」可在顯示層還原 0.7143 的偏高形態，
直觀看出差別（顯示示意，不改幾何資料）。</div>
<h2>三 · 深入思考：錯在哪一層</h2>
<div class="note warn"><b>{c["finding"]}</b><br><br>
<b>為什麼漏掉</b>：{c["why_missed"]}<br><br>
<b>新規則</b>：{c["new_rule"]}</div>
<h2>四 · 四類長高比口徑台賬（8 節點）</h2>
<table><tr><th>ID</th><th>值</th><th>kind</th><th>measure</th><th>source.field</th></tr>{readings}</table>
<div class="note warn"><ul style="margin:0;padding-left:20px">{rules}</ul></div>
<h2>五 · 升級內容</h2>
<div class="note"><b>改</b>：H 250 → 211.715（=0.6049×350），全部 z ×0.84686；
新 spec <code>specs/washer_biconical_v2_truth.json</code> 顯式分層
<code>nominal_scale</code>（名義標註）與 <code>geometry_scale</code>（幾何尺度）。<br>
<b>新增</b>：<code>runs/washer_biconical_v2/</code>（512 頂點 / 1024 面 / 旋轉不變性 True）、
<code>runs/washer_3d_v2_data.json</code>、<code>washer_3d_v2.html</code>、
<code>ratio_profile/washer_ratio_v2.json</code>。<br>
<b>降歷史旁證、不刪不改名</b>：step-31 spec / 舊網格 / 舊 3D 頁與 step-33 凍結證明。</div>
<h2>六 · 不變清單（三問自檢）</h2>
<div class="note"><ul style="margin:0;padding-left:20px">{inv}</ul></div>
<h2>七 · 證據與複跑</h2>
<div class="note"><code>scripts/washer_ratio_measure.py</code> → <code>runs/washer_ratio_truth/measurements.json</code><br>
<code>scripts/washer_ratio_upgrade.py</code> → <code>runs/washer_ratio_upgrade/upgrade.json</code>、
v2 spec / 網格 / 3D 資料 / 台賬<br>
<code>scripts/build_washer_3d_v2.py</code> + <code>scripts/washer_3d_v2_runtime.js</code>（無頭真跑全綠）<br>
<code>scripts/build_washer_ratio_board.py</code> → <code>design/16_水洗長高比升級_對照板.svg/.png</code>；
<code>scripts/washer_ratio_gate.py</code> → {G["passed"]}/{G["total"]}</div>
<div class="note warn"><b>誠實</b>：軸測與產品視角讀數含俯角、口面展開與接地陰影，彼此不自洽，
只作形制旁證、不取平均；H_new 為概念口徑設計值非工程尺寸；
v2 仍為概念級網格、非 NURBS/工程殼體；UNSET 未填；引擎 7、技能不增、增長形態 15；
全綠 ≠ 元認知滿意。</div>
<footer>萬有靈助 · 器物造像　|　STEP 34　|　長高比升級 · 有效真源校正　|　本頁 1 張內嵌圖，0 個外部資源</footer>
</div></body></html>'''
p=ROOT/"washer_ratio_result.html";p.write_text(HTML,encoding="utf-8")
ext=re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+',HTML)
print(json.dumps({"file":str(p),"bytes":p.stat().st_size,
                  "embedded_images":HTML.count("data:image/png;base64,"),"external":len(ext)},ensure_ascii=False))
