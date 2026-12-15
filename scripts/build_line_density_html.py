# -*- coding: utf-8 -*-
"""step-28 · 用起来结果展示（单文件零外链，内嵌纯线段设计板）"""
import base64, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "runs/line_density_design/experiments.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / "runs/line_density_gate.json").read_text(encoding="utf-8"))
PNG = ROOT / "design/10_線分布律驅動設計板.png"
img = "data:image/png;base64," + base64.b64encode(PNG.read_bytes()).decode()
L, A, DD = D["spectrum"], D["anchors"], D["dual_density"]
rows = "".join(f"<tr><td>n={n}</td><td>{L[str(n)]['azimuth_ripple']:.6f}</td>"
               f"<td>{L[str(n)]['turn_angle_deg']:.1f}°</td></tr>"
               for n in [4, 6, 8, 12, 16, 24, 32, 48])
H = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>用起來｜圓 = 線取極限 · 線分布律驅動設計｜step-28</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:960px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;letter-spacing:1px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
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
<h1>用起來｜圓 = 線取極限 · 線分布律驅動設計</h1>
<div class="sub">STEP 28　|　認知落地為真圖、可導入點列與機檢門　|　全圖零圓/橢圓原語，只有線段　|　單文件零外鏈</div>
<div class="note"><b>一句話</b>：不再把「圓」當本體，而是把<b>段數 n 當成可調設計參數</b>。
交付 SVG 由 <b>309 條線段</b>構成，<code>&lt;circle&gt;</code> / <code>&lt;ellipse&gt;</code> 標籤數為 <b>0</b>；
圓口、同心蓋圈、放射網格、經線、斷面環一律由 <code>ring_segments(n)</code> 等角線段生成。
減本體不減要求——線的等角、密度、連續反而成了必須可機檢的項。</div>
<div class="cards">
<div class="card"><b>14/14</b>用起來門全過</div>
<div class="card"><b>0</b>圓/橢圓原語</div>
<div class="card"><b>8 檔</b>線密度譜系</div>
<div class="card"><b>214 行</b>可導入線段點列</div></div>
<h2>一 · 線分布律驅動設計板</h2>
<img src="{img}" alt="线分布律驱动设计板">
<h2>二 · 線譜系：1−cos(π/n) 收斂讀數</h2>
<table><tr><th>段數</th><th>360° 方位起伏</th><th>相鄰段外角</th></tr>{rows}</table>
<div class="note"><b>n=4 → 0.292893</b> 與正方體/舊削角方柱實測逐位吻合；
<b>n=32 → 0.004604</b> 與 step-24 真圓斷面回轉實測逐位吻合。
兩者是同一條收斂曲線上的極限殘差，不是兩種形制的屬性。
解析值是連續方位的上界，360 個整數度方位未必採到精確極值，故實測 ≤ 解析且差值有界（最大 0.003304）。</div>
<h2>三 · 三個已知案例 = 譜系上的三個坐標</h2>
<table><tr><th>案例</th><th>線密度</th><th>讀數依據</th></tr>
<tr><td>菩提無礙壺</td><td>16</td><td>俯視 16 條放射網格線 + 8 稜輪廓</td></tr>
<tr><td>舍利子空相水洗</td><td>32</td><td>step-24 circle_profile(32) 等角線段斷面環</td></tr>
<tr><td>般若自在烧壶</td><td>24</td><td>dna.json <code>radial_fan_count</code> 經線貫穿</td></tr></table>
<h2>四 · 同一幾何 · 兩種線密度</h2>
<div class="note">俯視口部只切 <b>n=8 / n=24</b>，根部半軸 (13.333, 17.953) → 口部 (8, 8) 不變。
低密度貼近真源 AI 圖的視覺收斂畫法，高密度保住拓撲線框的可循跡經線。
<b>Z1 遺留「收斂比 0.221 vs 0.714」改述為線密度不同的視覺讀數</b>：
這是認知重述與可切換呈現，<b>不是數值閉合</b> —— 不改 <code>spout_len</code> / <code>tip_z_bias</code> / 形制聲明，不降閾值，不勾選舊判據。</div>
<h2>五 · 五項機檢與誠實邊界</h2>
<div class="note">等角性（段長標準差 &lt;1e−9）· 密度梯度（dna 半軸驅動）· 切線連續（外角 90°→7.5°）·
跨視貫穿（同一組線段投影三視）· 零圓原語。復刻側還原線分布律，創造側只疊光色材質（PP-014）。</div>
<div class="note warn">譜系為平面等角 n 段線、單位外接半徑；低/高密度是同一幾何的呈現切換、<b>非兩把壺</b>；
step-25 球為 Fibonacci 球面凸包，赤道環 0.001624 不屬平面譜系口徑；
不新增引擎/技能/增長形態，不改 dna / spec / 2D 真源 / wire6 / 既有網格 / 閾值；
UNSET 未填；概念級、非工程圖紙。</div>
<h2>六 · 證據與複跑</h2>
<div class="note"><code>scripts/line_density_design.py</code> → <code>runs/line_density_design/experiments.json</code>、
<code>design/line_points.csv</code>（214 行純線段端點）<br>
<code>scripts/build_line_density_board.py</code> → <code>design/10_線分布律驅動設計板.svg / .png</code><br>
<code>scripts/line_density_gate.py</code> → <code>runs/line_density_gate.json</code>（14/14）</div>
<footer>萬有靈助 · 器物造像　|　STEP 28　|　用起來：認知落地　|　本頁 1 張內嵌圖，0 個外部資源</footer>
</div></body></html>'''
p = ROOT / "line_density_result.html"
p.write_text(H, encoding="utf-8")
ext = re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', H)
print(json.dumps({"file": str(p), "bytes": p.stat().st_size,
                  "embedded_images": H.count("data:image/png;base64,"),
                  "external_resource_refs": len(ext)}, ensure_ascii=False))
