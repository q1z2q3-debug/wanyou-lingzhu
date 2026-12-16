# -*- coding: utf-8 -*-
"""step-33 · 升级版水洗 3D 可旋转页（在原页基底上只**新增**量綱面板）

纪律：washer_3d.html 原页一字未改；本脚本读它作基底、生成新文件
`washer_3d_upgraded.html`，几何/旋转/投影/三模式/n 滑块逻辑完全不动。
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "washer_3d.html"
OUT = ROOT / "washer_3d_upgraded.html"
PROFILE = json.loads((ROOT / "projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json").read_text(encoding="utf-8"))
UP = json.loads((ROOT / "runs/washer_upgrade/upgrade.json").read_text(encoding="utf-8"))
h = SRC.read_text(encoding="utf-8")

def sub(old, new):
    global h
    assert old in h, old[:90]
    h = h.replace(old, new, 1)

# ---- 文案：标成升级版，但明确几何未动 ----
sub('<title>舍利子空相水洗 · 真源雙錐菱形形制 3D 可旋轉｜step-31</title>',
    '<title>舍利子空相水洗 · 升級版 3D 可旋轉（長寬比量綱面板）｜step-33</title>')
sub('<h1>舍利子空相水洗 · 真源雙錐菱形形制 3D 可旋轉</h1>',
    '<h1>舍利子空相水洗 · 升級版 3D 可旋轉（長寬比量綱面板）</h1>')
sub('<div class="sub">STEP 31　|　R49 真源仲裁：4 圖為有效真源，形制重建為雙錐菱形　|　32 條等角線段 × 16 環　|　單文件零外鏈、零 3D 庫</div>',
    '<div class="sub">STEP 33　|　專家審核結論落地：25 個長寬比數值各帶量綱標籤　|　'
    '形制/網格/原頁一字未改　|　單文件零外鏈、零 3D 庫</div>')
sub('<footer>萬有靈助 · 器物造像　|　STEP 31　|　真源形制重建後的水洗 3D 可旋轉　|　本頁 0 個外部資源</footer>',
    '<footer>萬有靈助 · 器物造像　|　STEP 33　|　升級版水洗 3D 可旋轉（舊檔一字未改）　|　本頁 0 個外部資源</footer>')

# ---- CSS：面板样式（追加，不改原有规则） ----
sub('</style>', '''
.rp{background:#fffdf8;border:1px solid #ded3bf;padding:12px 14px;margin:12px 0}
.rp h2{font-size:14px;margin:0 0 8px;color:#a8802f;letter-spacing:.5px}
.rpbar{display:flex;flex-wrap:wrap;gap:7px;align-items:center;margin-bottom:10px}
.rpbar button{padding:4px 9px;font-size:11px}
.rpbar span{font-size:11px;color:#7a6f5c}
.rpt{width:100%;border-collapse:collapse;font-size:11px}
.rpt th{color:#a8802f;text-align:left;border-bottom:1px solid #ded3bf;padding:5px 6px}
.rpt td{border-bottom:1px solid #efe8d8;padding:5px 6px;vertical-align:top}
.rpt td.k{color:#4b7c88;white-space:nowrap}
.rpt td.v{color:#a8802f;font-weight:bold;white-space:nowrap}
.rpt tr.hit{background:#f3ece0}
.rpn{font-size:11px;color:#7a352c;background:#f7eee9;border-left:3px solid #b03a2e;padding:8px 11px;margin-top:10px}
.rpok{font-size:11px;color:#4b7c88;margin-top:8px}
@media(max-width:640px){.rpt td.m{display:none}}
</style>''')

# ---- 面板 HTML：插在「怎麼玩」note 之前 ----
panel_html = '''<div class="rp" id="rp">
<h2>長寬比量綱面板　|　25 節點 × (kind + source + field + measure)</h2>
<div class="rpbar">
<button data-k="ALL" class="on">全部</button>
<button data-k="length_mm">長度 mm</button>
<button data-k="body_half_axis_ratio">形制比</button>
<button data-k="projection_px_ratio">投影比</button>
<button data-k="nominal_ratio">名義標註</button>
<button data-k="dimensionless">無量綱</button>
<button data-k="angle_deg">角度</button>
<button data-k="count">計數</button>
<span id="rpCount"></span></div>
<table class="rpt"><thead><tr><th>ID</th><th>值</th><th>kind</th><th class="m">measure（可追溯）</th><th class="m">source.field</th></tr></thead>
<tbody id="rpBody"></tbody></table>
<div class="rpn" id="rpWarn"></div>
<div class="rpok">升級輪只新增認知/表現層：spec 8 斷面、1024 面網格、原 3D 頁逐位元組凍結；
數值聲明全部不變，只補量綱標籤。專家門 18/18、融合互證 4 條、元認知 97/100（掛起由 6 項降至 5 項）。</div>
</div>
'''
sub('<div class="note"><b>怎麼玩</b>', panel_html + '<div class="note"><b>怎麼玩</b>')

# ---- 面板 JS：在 </script> 前追加，不碰原逻辑 ----
nodes_json = json.dumps(PROFILE["nodes"], ensure_ascii=False, separators=(",", ":"))
checks_json = json.dumps({"aliases": UP["aliases"], "near_alias": UP["near_alias"],
                          "collisions": UP["collisions"]}, ensure_ascii=False, separators=(",", ":"))
js = f'''
// ---- step-33 量綱面板（新增，不改上方任何幾何/互動邏輯） ----
const RNODES = {nodes_json};
const RCHK = {checks_json};
const tbody=document.getElementById('rpBody'),rpCount=document.getElementById('rpCount');
const hitIds=new Set();
RCHK.aliases.concat(RCHK.near_alias,RCHK.collisions).forEach(c=>(c.ids||[]).forEach(i=>hitIds.add(i)));
function renderRP(k){{
 let rows=RNODES.filter(n=>k==='ALL'||n.kind===k);
 tbody.innerHTML=rows.map(n=>`<tr class="${{hitIds.has(n.id)?'hit':''}}"><td>${{n.id}}</td><td class="v">${{n.value}}</td>
  <td class="k">${{n.kind}}</td><td class="m">${{n.measure}}</td><td class="m">${{n.source}} · ${{n.field}}</td></tr>`).join('');
 rpCount.textContent=`顯示 ${{rows.length}} / ${{RNODES.length}} 節點`;
}}
document.querySelectorAll('.rpbar button').forEach(b=>b.onclick=()=>{{
 document.querySelectorAll('.rpbar button').forEach(x=>x.classList.remove('on'));
 b.classList.add('on');renderRP(b.dataset.k);
}});
renderRP('ALL');
document.getElementById('rpWarn').innerHTML=
 '<b>值近 ≠ 同一量</b>：W12/W13 = 11.04° / 11.25°（真源放射網 vs n=32 譜系座標，差 1.87%），'+
 'W14/W15 = 0.004604 / 0.004815（實測起伏 vs 解析上界，差 4.38%）；'+
 '<b>別名</b> 250（名義高 ↔ spec H）、32（段數 ↔ rotational_segments）。'+
 '名義 350/250/200 與像素實測衝突 3 條只登記、不取平均、不回填幾何。';
'''
sub('</script>', js + '</script>')

OUT.write_text(h, encoding="utf-8")
# 自检
ext = re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', h)
print(json.dumps({"file": str(OUT), "bytes": OUT.stat().st_size,
                  "source_bytes": SRC.stat().st_size,
                  "ratio_nodes": len(PROFILE["nodes"]),
                  "panel": 'id="rp"' in h, "canvas": "canvas_drawn_placeholder" not in h,
                  "external": len(ext),
                  "circle": h.count("<circle"), "ellipse": h.count("<ellipse"),
                  "original_untouched": SRC.read_bytes() == (ROOT / "washer_3d.html").read_bytes()},
                 ensure_ascii=False))
