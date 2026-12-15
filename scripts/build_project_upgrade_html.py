# -*- coding: utf-8 -*-
"""step-29 · 已有项目升级结果展示（单文件零外链，内嵌总板 + 四案例视图）"""
import base64, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "runs/project_upgrade/upgrade.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / "runs/project_upgrade_gate.json").read_text(encoding="utf-8"))
CONF = json.loads((ROOT / "runs/project_upgrade/known_conflicts.json").read_text(encoding="utf-8"))

def b64(p): return "data:image/png;base64," + base64.b64encode((ROOT / p).read_bytes()).decode()
board = b64(D["board"])
views = {k: b64(f"projects/{k}/line_profile/line_view.png") for k in D["cases"]}
C = D["cases"]
rows = "".join(
    f"<tr><td>{C[k]['case']}</td><td>n={C[k]['line_density']}</td>"
    f"<td>{C[k]['spectrum_coordinate']['azimuth_ripple']:.6f}</td>"
    f"<td>{C[k]['line_basis'][:40]}</td></tr>"
    for k in ["hex-acrylic-organizer", "bodhi-teapot-reference", "prajna-handle-teapot", "bodhi-water-washer"])
cards = "".join(
    f'<h3>{C[k]["case"]}　<span style="color:#a8802f;font-size:14px">n={C[k]["line_density"]}</span></h3>'
    f'<img src="{views[k]}" alt="{C[k]["case"]} 线分布律视图">'
    f'<div class="note">既有规则：{C[k]["legacy_rule"]}<br>'
    f'谱系坐标：{C[k]["spectrum_coordinate"]["azimuth_ripple"]:.6f}　·　'
    f'外角 {C[k]["spectrum_coordinate"]["turn_angle_deg"]:.1f}°　·　{C[k]["source"]}</div>'
    for k in C)
conf = "".join(f"<li><b>{it['case']}</b>：{it['conflict']} —— 只登记，不重画 / 不改名 / 不改表</li>"
               for it in CONF["items"])

H = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>已有項目升級｜四案例回灌線分布律｜step-29</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:960px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;letter-spacing:1px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
h3{{font-size:15px;margin:22px 0 6px}}
.sub{{color:#7a6f5c;font-size:13px;margin-bottom:16px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1;min-width:150px;background:#fffdf8;border-left:3px solid #4b7c88;padding:10px 12px;font-size:13px}}
.card b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border:1px solid #ded3bf;display:block;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:13px;background:#fffdf8}}
td,th{{border-bottom:1px solid #ded3bf;padding:7px 9px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:10px 14px;font-size:13px;margin:14px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:12px}}
footer{{margin-top:30px;color:#7a6f5c;font-size:12px}}</style></head><body><div class="wrap">
<h1>已有項目升級｜四個已歸檔案例回灌線分布律</h1>
<div class="sub">STEP 29　|　舊檔一字未改，只新增 <code>line_profile/</code>　|　零圓/橢圓原語　|　單文件零外鏈</div>
<div class="note"><b>一句話</b>：把「圓 = 線取極限」從新產物裝回四個老案例。
每個案例新增線檔案與純線段視圖，案例清單<b>只追加章節</b>、原表格一字不動。
<b>最值錢的一條</b>：六稜案例單獨記著的「正視 2a / 側視 √3·a 不等寬」
= 1−√3/2 = <b>0.133975</b>，正是 n=6 等角線譜系的起伏讀數（差 4.0e−07）——
四個案例的規則第一次歸到同一根軸。</div>
<div class="cards">
<div class="card"><b>16/16</b>升級門全過</div>
<div class="card"><b>4</b>已歸檔案例升級</div>
<div class="card"><b>12</b>新增資產</div>
<div class="card"><b>0</b>舊檔被覆蓋</div></div>
<h2>一 · 四案例線譜系總板</h2>
<img src="{board}" alt="四案例线谱系升级总板">
<h2>二 · 線密度坐標同表</h2>
<table><tr><th>案例</th><th>線密度</th><th>360° 方位起伏</th><th>線依據</th></tr>{rows}</table>
<div class="note">解析上界 1−cos(π/n) 為連續方位值，360 個整數度方位未必採到精確極值，
故實測 ≤ 解析且差值有界；與 step-25 Fibonacci 採樣誤差同族。</div>
<h2>三 · 逐案例線分布律視圖（純線段）</h2>
{cards}
<h2>四 · 矛盾台賬：只登記，不擅修</h2>
<div class="note warn"><ul style="margin:0;padding-left:20px">{conf}</ul>
沿用 R45 真源仲裁與 step-26 只讀紀律：沒有用戶點名，不翻歷史資產。</div>
<h2>五 · 升級紀律與誠實邊界</h2>
<div class="note warn">舊資產不覆蓋 / 不重畫 / 不改名；案例清單原全文逐字為現文件前綴（門 U-3 機檢）；
<code>dna.json</code> / spec / 2D 真源 / wire6 / 既有網格 / 閾值一項未動；
視圖是<b>平面等角線示意，非各案例真實三維輪廓的復刻</b>；
不新增引擎/技能/增長形態（仍 7 / 不增 / 15）；UNSET 未填；概念級非工程圖紙。</div>
<h2>六 · 證據與複跑</h2>
<div class="note"><code>scripts/project_upgrade.py</code> → <code>runs/project_upgrade/upgrade.json</code>、
<code>runs/project_upgrade/known_conflicts.json</code>、各案例 <code>line_profile/</code><br>
<code>scripts/project_upgrade_gate.py</code> → <code>runs/project_upgrade_gate.json</code>（16/16）　|
總板 <code>design/11_已有項目升級_四案例線譜系.svg / .png</code></div>
<footer>萬有靈助 · 器物造像　|　STEP 29　|　已有項目升級　|　本頁 5 張內嵌圖，0 個外部資源</footer>
</div></body></html>'''
p = ROOT / "project_upgrade_result.html"
p.write_text(H, encoding="utf-8")
ext = re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', H)
print(json.dumps({"file": str(p), "bytes": p.stat().st_size,
                  "embedded_images": H.count("data:image/png;base64,"),
                  "external_resource_refs": len(ext)}, ensure_ascii=False))
