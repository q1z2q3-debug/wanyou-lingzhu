# -*- coding: utf-8 -*-
"""step-35 · 落实链结果展示（单文件零外链，内嵌对照板）"""
import base64, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
R=json.loads((ROOT/"runs/claim_chain/registry.json").read_text(encoding="utf-8"))
G=json.loads((ROOT/"runs/claim_chain_gate.json").read_text(encoding="utf-8"))
def b64(p):return "data:image/png;base64,"+base64.b64encode((ROOT/p).read_bytes()).decode()
board=b64("design/17_落實鏈_吃一塹長一智.png")
cf="".join(f'<tr><td>{k}</td><td><b>{v}</b></td></tr>' for k,v in G["counterfactual"].items())
ch="".join(f'<tr><td>{k}</td><td>{"通過" if v["pass"] else "判紅"}</td></tr>' for k,v in list(G["checks"].items())[:8])
nodes="".join(f'<tr><td>{n["id"]}</td><td>{n["file"][:46]}</td><td>{n["disposition"]["kind"]}</td>'
              f'<td>{(n["disposition"]["active_layer"] or n["disposition"]["inert_layer"])[:44]}</td>'
              f'<td>{n["disposition"]["gate_item"][:34]}</td></tr>' for n in R["nodes"][:30])
rules="".join(f"<li>{x}</li>" for x in R["checks_spec"])
HTML=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>吃一塹長一智 · 學即行｜懸置聲明落實鏈｜step-35</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:1000px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
.sub{{color:#7a6f5c;font-size:13px;margin-bottom:16px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1;min-width:128px;background:#fffdf8;border-left:3px solid #4b7c88;padding:10px 12px;font-size:13px}}
.card b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border:1px solid #ded3bf;display:block;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:11px;background:#fffdf8}}
td,th{{border-bottom:1px solid #ded3bf;padding:5px 7px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:10px 14px;font-size:13px;margin:14px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:11px}}
footer{{margin-top:30px;color:#7a6f5c;font-size:12px}}</style></head><body><div class="wrap">
<h1>吃一塹長一智 · 學即行　|　懸置聲明落實鏈</h1>
<div class="sub">STEP 35　|　87 權威節點 / {R["evaluation"]["echo_hits"]} 次敘述回響 / 1 條活斷裂當場修 /
反事實 3 紅 1 綠　|　機制輪，幾何與閾值零改動</div>
<div class="note"><b>一塹</b>：R68 發現 step-31 說「按實測建模」只做了一半——三個形制比由像素導出，
整體 H 卻沿用名義標註 250；衝突只登記在 <code>label_vs_pixel_conflicts</code>，三輪門都沒查整體 H/D。<br>
<b>一智</b>：把「只登記 / 只作旁證 / 不取平均 / 衝突 / 降歷史旁證 / UNSET 未填 / 名義標註」
統一為<b>懸置聲明</b>，每條必須帶 <code>disposition</code>（生效層 + 明確不生效層）並綁定產物欄位與門項。<br>
<b>即行</b>：掃描器剛接上，就查出 <code>measurements.json</code> 的 honesty 仍寫舊讀數 0.567/0.780，
與實測 0.5664 / 0.6494 不符；當場修生成器綁定欄位名，再用三組反事實證明檢查器真能攔住同類錯。</div>
<div class="cards">
<div class="card"><b>{G["passed"]}/{G["total"]}</b>落實鏈門</div>
<div class="card"><b>87</b>權威節點</div>
<div class="card"><b>1336</b>敘述回響</div>
<div class="card"><b>3 紅 1 綠</b>反事實</div>
<div class="card"><b>7</b>引擎不膨脹</div></div>
<h2>一 · 一塹 → 一智 → 即行 對照板</h2>
<img src="{board}" alt="落实链对照板">
<h2>二 · 反事實測試（學即行的可證偽點）</h2>
<table><tr><th>變體</th><th>結果</th></tr>{cf}</table>
<div class="note warn">三個「塹重放」變體只在<b>記憶體注入、不寫盤</b>：
V1 抽掉一條 disposition、V2 把 0.7143 / 250 回流到 v2 幾何層、
V3 把 R68 交付前那句過期 honesty 原樣放回 —— 檢查器全部判紅；實際版判綠。
這證明規則不是又一段認知文字，而是可攔截的機制。</div>
<h2>三 · 八類機檢</h2>
<table><tr><th>判據</th><th>結果</th></tr>{ch}</table>
<div class="note warn"><ul style="margin:0;padding-left:20px">{rules}</ul></div>
<h2>四 · 權威節點（前 30 / 共 87）</h2>
<table><tr><th>ID</th><th>檔案</th><th>kind</th><th>生效 / 不生效層</th><th>門項</th></tr>{nodes}</table>
<div class="note"><b>判據對象定義</b>：全庫 1336 次懸置措辭絕大多數是 CHANGELOG / retro / progress /
結果頁對歷史的<b>敘述回響</b>，不是待辦債。只把權威聲明位點（spec.status、
measurements.honesty、台賬 rules、gate.honesty、audit.md、SKILL.md）收成 87 節點；
回響只計數不綁定。第一版若全掃即 R63 同族的檢測對象錯。</div>
<h2>五 · 當場修掉的那條活斷裂</h2>
<div class="note warn"><code>runs/washer_ratio_truth/measurements.json</code> 的 honesty 原寫
「彼此不自洽（0.567 / 0.780）」—— grabCut 修正前的舊讀數，文字層已與產物層脫開。
本輪改 <code>scripts/washer_ratio_measure.py</code>，honesty 綁定
<code>measurements.A_axon_wire.view_height_over_width</code> 與
<code>measurements.B_render_product.view_height_over_width</code> 欄位名，
<b>不硬編碼數值以免再次過期</b>；複跑整條鏈與門，未改幾何 / 閾值 / 真源 / 舊檔。</div>
<h2>六 · 掛進複跑鏈</h2>
<div class="note"><code>scripts/claim_chain.py</code> → <code>runs/claim_chain/registry.json</code>；
<code>scripts/claim_chain_gate.py</code> 20/20（含 3 組反事實）已列入每輪全門清單；
<code>agent/metacognition/audit.md</code> 新增落實鏈抽檢條目；
<code>skills/expert-panel</code> 與 <code>skills/projection-visibility</code> 各補一節。
<b>學不是寫在紙上，是接進可跑鏈。</b></div>
<div class="note warn"><b>誠實</b>：87 節點為權威位點收斂、非窮盡全庫字面；反事實僅記憶體注入；
機制輪未改任何器物數值 / 幾何 / 閾值 / 舊檔；UNSET 未填、概念級非工程圖紙；
引擎仍 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。</div>
<footer>萬有靈助 · 器物造像　|　STEP 35　|　吃一塹長一智 · 學即行　|　本頁 1 張內嵌圖，0 個外部資源</footer>
</div></body></html>'''
p=ROOT/"claim_chain_result.html";p.write_text(HTML,encoding="utf-8")
ext=re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+',HTML)
print(json.dumps({"file":str(p),"bytes":p.stat().st_size,
                  "embedded_images":HTML.count("data:image/png;base64,"),"external":len(ext)},ensure_ascii=False))
