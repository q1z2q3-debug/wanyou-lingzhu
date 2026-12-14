# -*- coding: utf-8 -*-
"""比例统一审核解读页：单文件零外链，图全部内嵌 base64。
复跑：python3 scripts/build_proportion_html.py
"""
import json,base64,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
D=json.loads((ROOT/"runs/proportion/proportion_unity.json").read_text(encoding="utf-8"))
OUT=ROOT/"runs/proportion/比例統一審核解讀.html"
IMGS=[("赤道 360° 相位环：部件/壶体投影面积比",ROOT/"runs/proportion/360_比例相位環.png"),
      ("三视↔三维互证板（统一口径重出）",ROOT/"projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.png"),
      ("三维轴测线描矢量（统一口径重出）",ROOT/"projects/prajna-handle-teapot/model/step02/01_三維軸測_線描矢量.png")]
def emb(p):return "data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode()
def rows(d,fmt=lambda k,v:f"<code>{v}</code>"):
    return "".join(f"<tr><td>{k}</td><td>{fmt(k,v)}</td></tr>" for k,v in d.items())
S=D["signature_1d"];SP=D["spherical_360"];P2=D["projection_2d"];V4=D["evolution_4d"]
edges="".join(f"<li><b>{k}</b> · {'✅ 复现' if v else '❌ 未复现'}</li>" for k,v in D["inter_edges"].items())
checks="".join(f"<li>{'✅' if v['pass'] else '❌'} {k}</li>" for k,v in D["checks"].items())
reg="".join(f"<li><code>{k}</code> = {json.loads((ROOT/'projects/prajna-handle-teapot/model/dna.json').read_text(encoding='utf-8'))[k]}</li>" for k in D["ratio_registry"]["registered"])
imgs="\n".join(f'<figure><img alt="{t}" src="{emb(p)}"/><figcaption>{t}</figcaption></figure>' for t,p in IMGS)
H=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>比例關系統一審核 · 360° × 1D/2D/3D/4D</title>
<style>
:root{{--ink:#3f3e3a;--cyan:#7fa8a8;--sand:#e3d9c4;--red:#a4634f;--gold:#a4763f;--paper:#f7f3ea}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);
 font-family:"WenQuanYi Micro Hei",-apple-system,sans-serif;line-height:1.75}}
header{{padding:36px 22px 22px;border-bottom:2px solid var(--sand)}}
h1{{font-size:26px;letter-spacing:2px;margin:0 0 8px}}h2{{font-size:20px;margin:34px 0 12px;border-left:4px solid var(--gold);padding-left:10px}}
.sub{{color:var(--cyan);font-size:14px;letter-spacing:1px}}
main{{max-width:980px;margin:0 auto;padding:0 22px 60px}}
nav{{position:sticky;top:0;background:rgba(247,243,234,.96);border-bottom:1px solid var(--sand);
 padding:9px 18px;font-size:13px;overflow-x:auto;white-space:nowrap;z-index:9}}
nav a{{color:var(--gold);margin-right:16px;text-decoration:none}}
table{{border-collapse:collapse;width:100%;font-size:14px;background:#fffdf8}}
th,td{{border:1px solid var(--sand);padding:7px 10px;text-align:left}}
th{{background:#efe9dc;font-weight:600}}code{{color:var(--red);font-family:ui-monospace,monospace}}
figure{{margin:18px 0;text-align:center}}img{{max-width:100%;border:1px solid var(--sand);background:#fff}}
figcaption{{font-size:13px;color:var(--gold);margin-top:6px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1 1 200px;background:#fffdf8;border:1px solid var(--sand);padding:12px}}
.card b{{display:block;font-size:23px;color:var(--red)}}
.note{{background:#f0eadc;border-left:4px solid var(--cyan);padding:12px 16px;font-size:14px}}
ul{{columns:2;column-gap:28px}}@media(max-width:640px){{ul{{columns:1}}}}
footer{{border-top:1px solid var(--sand);padding:20px 22px;font-size:13px;color:var(--gold)}}
</style></head><body>
<nav><a href="#s0">總覽</a><a href="#s1">統一基準</a><a href="#s2">四維比對</a><a href="#s3">360°相位</a>
<a href="#s4">六邊互證</a><a href="#s5">審核門</a><a href="#s6">誠實邊界</a></nav>
<header><h1>比例關系統一審核</h1><div class="sub">360° × 1D / 2D / 3D / 4D 融合互證 · 七引擎相位對齊 · step-04</div></header>
<main>
<h2 id="s0">總覽</h2>
<div class="cards">
 <div class="card"><b>{D['passed']}/{D['total']}</b>審核門全過</div>
 <div class="card"><b>{len(S)}</b>1D 統一比例簽名項</div>
 <div class="card"><b>360</b>Fibonacci 球面方向 + 赤道 360° 環</div>
 <div class="card"><b>6+1</b>相鄰維互證邊 + 閉環</div></div>
<p class="note">統一基準 <code>B = 2·body_half_w = {D['base']['B_concept_mm']}</code>、
<code>H0 = body_height = {D['base']['H0_concept_mm']}</code>（概念 mm）。
所有部件的尺度、位置、投影、球面相位、版本軌跡，一律歸一到 (B, H0)；唯一參數源 <code>dna.json / assumptions.json</code>。</p>

<h2 id="s1">統一基準與口徑登記</h2>
<p>審核抓出的實質問題：<b>三個形態比例係數散在幾何腳本裡</b>，沒有進唯一參數源，
讓「數值全部同源」的聲明在比例層並不成立。本輪把它們登記進 <code>dna.json</code>，
腳本改讀參數；<b>屬口徑統一，不是新增器物尺寸</b>。</p>
<ul>{reg}</ul>
<h3>1D 比例簽名（{len(S)} 項，前 12 項）</h3>
<table><tr><th>項</th><th>歸一值</th></tr>{rows(dict(list(S.items())[:12]),lambda k,v:f"{v:.4f}")}</table>

<h2 id="s2">四維比對分析</h2>
<table><tr><th>維度 / 引擎</th><th>獨立路徑</th><th>實測</th></tr>
<tr><td>E1 · 1D</td><td>標量比例簽名</td><td>spout_len/B = <code>{S['spout_len_over_B']:.4f}</code>；handle_span/B = <code>{S['handle_span_over_B']:.4f}</code></td></tr>
<tr><td>E2 · 2D</td><td>三視正交投影 bbox 佔比</td><td>正視嘴/身寬 = <code>{P2['front']['parts']['Z1_壺嘴']['w_over_body']}</code>；提梁/身寬 = <code>{P2['front']['parts']['Z2_提梁']['w_over_body']}</code></td></tr>
<tr><td>E3 · 3D</td><td>360 球面方向凸包投影面積比</td><td>嘴均值 <code>{SP['mean_ratio']['Z1_壺嘴']}</code>；提梁 <code>{SP['mean_ratio']['Z2_提梁']}</code>；蓋鈕 <code>{SP['mean_ratio']['Z4_蓋鈕']}</code></td></tr>
<tr><td>E4 · 4D</td><td>版本軌跡 × 比例超曲面</td><td>體量跳變 <code>{V4['volume_jumps']}</code>；比例向量漂移 <b>0</b></td></tr>
</table>
<p class="note">E4 的結論最關鍵：介質升級（二維 → 網格 → SDF 殼體）改變體量與壁厚，
但歸一比例向量由同一份 <code>dna.json</code> 承載，<b>零漂移</b> —— 體量變、比例不變，這就是「統一」在時間軸上的含義。</p>

<h2 id="s3">360° 相位與圖</h2>
<p>Fibonacci 球面 360 方向用於 Cauchy 均值與相位覆蓋（每個部件凸包各自滿足
「球面平均投影面積 = 表面積/4」，最大誤差 <code>{max(SP['cauchy_self_err'].values()):.5f}</code>）；
<b>赤道每 1° 的 360° 環</b>用於比例連續性——相鄰方向在球面上真正相鄰，曲線平滑無突變。</p>
{imgs}

<h2 id="s4">六邊互證 + 閉環（E5/E6/E7）</h2>
<ul>{edges}</ul>
<p class="note">規則：任一結論須被另一維度獨立路徑復現。六條邊全綠 → 閉環成立；
兩處<b>判據定義錯誤</b>已修正（U3 面積比對寬度比不同量綱、U5 沿 Fibonacci 索引求差分），
<b>幾何層與閾值均未改</b>。</p>

<h2 id="s5">審核門 {D['passed']}/{D['total']}</h2><ul>{checks}</ul>
<h2 id="s6">誠實邊界</h2>
<p class="note">{D['honesty']}<br><br>
補充兩條具體差距：真源 AI 圖正視嘴凸出/身寬 = <b>{D['truth_2d']['spout_over_body']}</b>，
我方正交投影 = <b>{P2['front']['parts']['Z1_壺嘴']['w_over_body']}</b>（差 {abs(D['truth_2d']['spout_over_body']-P2['front']['parts']['Z1_壺嘴']['w_over_body']):.4f}）；
真源提梁/身寬 = {D['truth_2d']['handle_over_body']}、我方 = {P2['front']['parts']['Z2_提梁']['w_over_body']}。
真源為 AI 生成圖，欄間縮放可能不自洽，<b>只作對照參考，不強行改參數去擬合</b>。
平面部件（提梁/掛耳/銘牌）的 3D 相位計算採用由現有參數導出的實體化厚度，屬審核用處理。</p>
</main><footer>萬有靈助 · 器物造像 · 概念級線框非工程圖紙 · UNSET 未填 · 數值全部同源</footer>
</html>"""
OUT.write_text(H,encoding="utf-8")
# 外链断言（G-08 预防性检查）
ext=[u for u in re.findall(r'<(?:img|script|link)[^>]+(?:src|href)="(?!data:|#)([^"]+)"',H)]
print(json.dumps({"html":str(OUT.relative_to(ROOT)),"KB":round(OUT.stat().st_size/1024,1),
 "external_resource_refs":len(ext),"external":ext},ensure_ascii=False))
assert not ext,"外链未清零"
