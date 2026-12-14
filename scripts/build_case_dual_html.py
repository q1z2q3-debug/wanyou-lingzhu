# -*- coding: utf-8 -*-
"""step-26 · 已知案例双分析结果展示（单文件零外链，内嵌对照板）"""
import base64, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "runs/case_dual_analysis/experiments.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / "runs/case_dual_gate.json").read_text(encoding="utf-8"))
PNG = ROOT / "design/09_已知案例雙分析_無礙壺與水洗.png"
img = "data:image/png;base64," + base64.b64encode(PNG.read_bytes()).decode()
T, TR, W6, B = D["triple_table"], D["truth_2d"], D["wire6"], D["bodies_3d"]
H = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>菩提無礙壺 × 舍利子空相水洗 · 已知案例雙分析｜step-26</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:960px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;letter-spacing:1px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
.sub{{color:#7a6f5c;font-size:13px;margin-bottom:16px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1;min-width:160px;background:#fffdf8;border-left:3px solid #4b7c88;padding:10px 12px;font-size:13px}}
.card b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border:1px solid #ded3bf;display:block;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:13px;background:#fffdf8}}
td,th{{border-bottom:1px solid #ded3bf;padding:7px 9px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:10px 14px;font-size:13px;margin:14px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:12px}}
footer{{margin-top:30px;color:#7a6f5c;font-size:12px}}</style></head><body><div class="wrap">
<h1>菩提無礙壺 × 舍利子空相水洗 · 已知案例雙分析</h1>
<div class="sub">STEP 26　|　把 step-25 投影不變量三元組原樣套到兩個真實案例　|　360 球面方向 + 360° 赤道環 · 1D/2D/3D/4D · 7 引擎　|　單文件零外鏈</div>
<div class="note"><b>一句話結論</b>：<b>軸向迴轉性 ≠ 球面各向同性</b>。舍利子空相水洗繞 Z 的 360 方位起伏僅 0.004603（迴轉不變成立），
但球面方向面積場極差比 1.2797、等周商 0.8077 —— 它是<b>有高度變化的迴轉體，不是球</b>。
三元組的 ② 與 ③ 各管一件事，不可互替。另把無礙壺 2D 真源與水洗六相真源的內部矛盾逐條登記，只讀分析、一行未改。</div>
<div class="cards">
<div class="card"><b>14/14</b>雙分析門全過</div>
<div class="card"><b>8/8</b>互證邊 + 閉環</div>
<div class="card"><b>360+360</b>球面方向 / 赤道環</div>
<div class="card"><b>7</b>引擎數未增</div></div>
<h2>一 · 對照板（四窗口）</h2>
<img src="{img}" alt="已知案例双分析对照板">
<h2>二 · 四體三元組同表</h2>
<table><tr><th>體</th><th>② 軸向 360 起伏</th><th>③ 球面面積場極差比</th><th>1D 等周商</th></tr>
<tr><td>球（理想 / step-25）</td><td>0.001624</td><td>1.0005</td><td>0.9978</td></tr>
<tr><td>正方體（理想 / step-25）</td><td>0.292893</td><td>1.6862</td><td>0.5236</td></tr>
<tr><td><b>舍利子空相水洗</b>（真實迴轉）</td><td><b>0.004603</b></td><td><b>1.2797</b></td><td>0.8077</td></tr>
<tr><td><b>無礙壺 3D 代理</b>（真實離散）</td><td>0.190356</td><td>1.4383</td><td>0.7283</td></tr></table>
<div class="note">Cauchy 恆等式在兩真實案例上<b>各自</b>成立（誤差 1.7e−05 / 5.3e−05），
迴轉適用性閘門把兩者分開：<b>水洗 True / 無礙壺代理 False</b>。
再次說明「經典定理自證」與「形制判別」是兩件事。</div>
<h2>三 · 2D 真源實測與代理網格紀律</h2>
<div class="note">無礙壺唯一結構真源三欄等寬 {TR["column_widths_px"]} px；
正/側墨線寬度比 <b>{TR["front_over_side_width"]:.4f}</b>（嘴把外伸使正視更寬），
而 3D 代理壺身 front/side 等寬 —— <b>口徑不同，只登記不互判</b>。
代理網格是通用通道的削角方柱壺身 + cross_view_part 聲明，<b>不是 2D 母版的三維重建</b>。</div>
<h2>四 · 真源同名異物與歷史矛盾（只登記）</h2>
<div class="note warn">
① 題頭 <code>A=120.0mm</code>（圖紙基準，配 U=10mm 網格）vs 概念 <code>B=120</code>（半寬 60×2，概念 mm）：數值相同、來源與量綱不同。<br>
② 水洗元素表「寬 200 / 高 250」vs spec「寬 120 / 高 108」兩套口徑並存（出圖只標內徑 200mm）。<br>
③ wire6 六相確為同版式（兩兩相關 {W6["corr_min"]:.3f}~{W6["corr_max"]:.3f}），
但圖像為帶嘴把蓮花瓣的菩提壺造型，掛在「舍利子空相水洗」案例名下，與元素表所述「無嘴無把盛水器」不一致 ——
<b>不改圖、不改名、不改 spec/dna/網格</b>。</div>
<h2>五 · 誠實邊界</h2>
<div class="note warn">只讀分析，未重畫任何真源圖；2D 像素測量含題頭文字與網格斷點噪聲，屬墨線/朱紅閾值實測而非理論輪廓；
Fibonacci 360 方向為均勻採樣、非嚴格球面積分；對稱群階為經典群論結論；
UNSET 未填；概念級、非工程圖紙。只深化既有 <code>projection-visibility</code> 技能，
<b>引擎仍 7、技能不增、增長形態仍 15</b>。</div>
<h2>六 · 證據與複跑</h2>
<div class="note"><code>scripts/case_dual_analysis.py</code> → <code>runs/case_dual_analysis/experiments.json</code>（含 360 逐度序列）<br>
<code>scripts/build_case_dual_board.py</code> → <code>design/09_已知案例雙分析_無礙壺與水洗.svg / .png</code><br>
<code>scripts/case_dual_gate.py</code> → <code>runs/case_dual_gate.json</code>（14/14）<br>
技能增量：<code>skills/projection-visibility/SKILL.md</code> §② 與 ③ 的分工</div>
<footer>萬有靈助 · 器物造像　|　STEP 26　|　已知案例雙分析：唯一結構真源 × 起點案例　|　本頁 1 張內嵌圖，0 個外部資源</footer>
</div></body></html>'''
p = ROOT / "case_dual_result.html"
p.write_text(H, encoding="utf-8")
ext = re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', H)
print(json.dumps({"file": str(p), "bytes": p.stat().st_size,
                  "embedded_images": H.count("data:image/png;base64,"),
                  "external_resource_refs": len(ext)}, ensure_ascii=False))
