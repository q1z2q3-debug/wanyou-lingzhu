# -*- coding: utf-8 -*-
"""step-31 · 水洗形制结果展示（单文件零外链，内嵌对照板 + 3D 预览）"""
import base64, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "runs/washer_form_truth/measurements.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / "runs/washer_form_gate.json").read_text(encoding="utf-8"))
NEW = json.loads((ROOT / "specs/washer_biconical_truth.json").read_text(encoding="utf-8"))
F, T = M["front_view"], M["top_view"]

def b64(p): return "data:image/png;base64," + base64.b64encode((ROOT / p).read_bytes()).decode()
board = b64("design/13_水写真源形制_對照板.png")
prev = b64("design/12_水洗3D可旋轉_靜態預覽.png")
dev = "".join(f"<tr><td>{d['aspect']}</td><td>{str(d.get('old',''))[:46]}</td>"
              f"<td>{str(d.get('truth', d.get('truth_labeled', '')))[:46]}</td>"
              f"<td>{str(d['measure'])[:52]}</td></tr>"
              for d in M["deviations_from_old_spec"])
conf = "".join(f"<li><b>{c['quantity']}</b>：标注 {c['label']} / 实测 {c['measured']} —— {c['note']}</li>"
               for c in M["label_vs_pixel_conflicts"])
sec = "".join(f"<tr><td>{q[0]}</td><td>{q[1]}</td></tr>" for q in NEW["sections"])

HTML = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>水洗形制真源仲裁與重建｜雙錐菱形｜step-31</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:980px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
.sub{{color:#7a6f5c;font-size:13px;margin-bottom:16px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1;min-width:145px;background:#fffdf8;border-left:3px solid #4b7c88;padding:10px 12px;font-size:13px}}
.card b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border:1px solid #ded3bf;display:block;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:12px;background:#fffdf8}}
td,th{{border-bottom:1px solid #ded3bf;padding:6px 8px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:10px 14px;font-size:13px;margin:14px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:12px}}
footer{{margin-top:30px;color:#7a6f5c;font-size:12px}}</style></head><body><div class="wrap">
<h1>水洗形制真源仲裁與重建｜雙錐菱形</h1>
<div class="sub">STEP 31　|　用戶點名的 4 張圖為當前有效真源（R49）　|　舊直壁筒降歷史旁證　|　單文件零外鏈</div>
<div class="note"><b>結論</b>：水洗不是近直壁長筒，而是<b>雙錐菱形迴轉體</b>——
小圓口 → 上錐外擴 → 赤道腰線（最大徑，約 <b>0.523·H</b> 自底起）→ 下錐內收 → 矮圈足。
先前 step-24 修的是「等寬 ≠ 迴轉對稱」，把削角方柱改成真圓斷面，但<b>母線形制沒按真源重建</b>；
分類名 rotational 對、形制錯 —— R19 家族在形制層復發。本輪按用戶點名修正幾何層。</div>
<div class="cards">
<div class="card"><b>16/16</b>形制門全過</div>
<div class="card"><b>4 圖</b>有效真源</div>
<div class="card"><b>0.6279</b>口 / 腰（實測）</div>
<div class="card"><b>0.5393</b>足 / 腰（實測）</div>
<div class="card"><b>11.04°</b>真源放射網間隔</div></div>
<h2>一 · 真源測量与形制對照板</h2>
<img src="{board}" alt="水洗真源形制对照板">
<h2>二 · 重建後的 3D 可旋轉（靜態預覽）</h2>
<img src="{prev}" alt="新形制 3D 可旋转预览">
<div class="note">可交互版 → <a href="washer_3d.html">washer_3d.html</a>：
滑鼠/觸控拖拽旋轉、縮放、自動旋轉、三模式、線密度 n 滑塊 6~48；零 3D 庫、零外鏈、零圓/橢圓原語。</div>
<h2>三 · 偏差清單（每條帶 measure）</h2>
<table><tr><th>審核面</th><th>舊 spec</th><th>真源</th><th>measure</th></tr>{dev}</table>
<h2>四 · 新母線 8 斷面（z / 半徑，名義尺度）</h2>
<table><tr><th>z</th><th>r</th></tr>{sec}</table>
<div class="note">名義尺度：最大外徑 <b>350</b>、總高 <b>250</b>；口徑 <b>{NEW["nominal_scale"]["mouth_diameter"]}</b>、
足徑 <b>{NEW["nominal_scale"]["foot_diameter"]}</b>（按實測比導出，不遷就標註 200）、赤道 z=<b>{NEW["nominal_scale"]["equator_z"]}</b>。
<b>名義口徑聲明，非工程尺寸；UNSET 未填。</b></div>
<h2>五 · 線密度譜系不變 + 名義口徑衝突（只登記）</h2>
<div class="note">真源俯視放射網平均 <b>{T["radial_mean_gap_deg"]}°</b>，與項目 n=32 等角 <b>11.25°</b> 同族
（AI 估計噪聲內）；起伏 0.004604 / 解析上界 0.004815 / 外角 11.25° 一項未動。
<b>本次改的是母線形制，不是線密度</b>；引擎仍 7、技能不增、增長形態仍 15。</div>
<div class="note warn"><ul style="margin:0;padding-left:20px">{conf}</ul>
處置：按像素實測比例建模，不取標註平均、不改文字遷就；舊 <code>specs/washer_rotational.json</code>
降歷史旁證、不刪不改名；wire6 造型掛名等既有矛盾只登記不擅修。</div>
<h2>六 · 證據與複跑</h2>
<div class="note"><code>scripts/washer_form_truth.py</code> →
<code>runs/washer_form_truth/measurements.json</code> / <code>rebuild.json</code>、
<code>specs/washer_biconical_truth.json</code>、<code>runs/washer_biconical/</code>（通用通道複用，1024 面）<br>
<code>scripts/build_washer_form_board.py</code> → <code>design/13_水写真源形制_對照板.svg/.png</code><br>
<code>scripts/washer_form_gate.py</code> → <code>runs/washer_form_gate.json</code>（16/16）、
<code>scripts/washer_3d_runtime.js</code> 無頭真跑仍全綠</div>
<div class="note warn"><b>誠實</b>：AI 真源為微橢圓（環半徑方向起伏 ~7%）、標註與像素不自洽已逐條登記；
新網格為概念級迴轉網格、非 NURBS / 工程殼體；名義尺寸不構成加工依據；UNSET 未填。</div>
<footer>萬有靈助 · 器物造像　|　STEP 31　|　水洗形制真源仲裁與重建　|　本頁 2 張內嵌圖，0 個外部資源</footer>
</div></body></html>'''
p = ROOT / "washer_form_result.html"
p.write_text(HTML, encoding="utf-8")
ext = re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', HTML)
print(json.dumps({"file": str(p), "bytes": p.stat().st_size,
                  "embedded_images": HTML.count("data:image/png;base64,"),
                  "external_resource_refs": len(ext)}, ensure_ascii=False))
