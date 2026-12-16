# -*- coding: utf-8 -*-
"""step-34 · v2 水洗 3D 可旋转页（长高比校正后几何 + 长高比对照面板）

以 step-33 升级版页面为基底：换成 v2 几何数据，追加「長高比對照」面板与
「對照舊版」显示层切换按钮（显示示意，不改几何数据 / 不写回 spec）。
旧页一字未改。
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "washer_3d_upgraded.html"
OUT = ROOT / "washer_3d_v2.html"
DATA = json.loads((ROOT / "runs/washer_3d_v2_data.json").read_text(encoding="utf-8"))
M = json.loads((ROOT / "runs/washer_ratio_truth/measurements.json").read_text(encoding="utf-8"))
V2 = json.loads((ROOT / "projects/bodhi-water-washer/ratio_profile/washer_ratio_v2.json").read_text(encoding="utf-8"))
h = SRC.read_text(encoding="utf-8")

def sub(old, new):
    global h
    assert old in h, old[:90]
    h = h.replace(old, new, 1)

# ---- 1. 换几何数据（只替换 const D = 那一行） ----
blob = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))
lines = h.splitlines(keepends=True)
di = next(i for i, l in enumerate(lines) if l.startswith("const D = "))
lines[di] = "const D = " + blob + ";\n"
h = "".join(lines)

# ---- 2. 文案 ----
sub('<title>舍利子空相水洗 · 升級版 3D 可旋轉（長寬比量綱面板）｜step-33</title>',
    '<title>舍利子空相水洗 · v2 3D 可旋轉（長高比真源校正 0.6049）｜step-34</title>')
sub('<h1>舍利子空相水洗 · 升級版 3D 可旋轉（長寬比量綱面板）</h1>',
    '<h1>舍利子空相水洗 · v2 3D 可旋轉（長高比真源校正）</h1>')
sub('<div class="sub">STEP 33　|　專家審核結論落地：25 個長寬比數值各帶量綱標籤　|　'
    '形制/網格/原頁一字未改　|　單文件零外鏈、零 3D 庫</div>',
    '<div class="sub">STEP 34　|　有效正投影真源 H/D = <b>0.6049</b>（舊版 0.7143 沿用名義標註，偏高 18.09%）　|　'
    'H 250 → 211.715、D=350 與三個形制比凍結　|　單文件零外鏈、零 3D 庫</div>')
sub('<div class="card"><b>512 / 1024</b>頂點 / 面</div></div>',
    '<div class="card"><b>0.6049</b>H / D（真源校正）</div>\n<div class="card"><b>512 / 1024</b>頂點 / 面</div></div>')
sub('<footer>萬有靈助 · 器物造像　|　STEP 33　|　升級版水洗 3D 可旋轉（舊檔一字未改）　|　本頁 0 個外部資源</footer>',
    '<footer>萬有靈助 · 器物造像　|　STEP 34　|　v2 水洗 3D 可旋轉（長高比校正；舊頁一字未改）　|　本頁 0 個外部資源</footer>')

# ---- 3. CSS 追加 ----
sub('</style>', '''
.rv{background:#fffdf8;border:1px solid #ded3bf;padding:12px 14px;margin:12px 0}
.rv h2{font-size:14px;margin:0 0 8px;color:#a8802f;letter-spacing:.5px}
.rvt{width:100%;border-collapse:collapse;font-size:11px}
.rvt th{color:#a8802f;text-align:left;border-bottom:1px solid #ded3bf;padding:5px 6px}
.rvt td{border-bottom:1px solid #efe8d8;padding:5px 6px}
.rvt tr.hi{background:#f3ece0}.rvt td.v{color:#a8802f;font-weight:bold}
.rvb{margin:10px 0}.rvb button{padding:6px 11px;font-size:12px}
.rvn{font-size:11px;color:#7a352c;background:#f7eee9;border-left:3px solid #b03a2e;padding:8px 11px;margin-top:10px}
</style>''')

# ---- 4. 面板 HTML（插在量綱面板之前） ----
rows = "".join(
    f'<tr class="{"hi" if n["id"] in ("V03","V05") else ""}"><td>{n["id"]}</td>'
    f'<td class="v">{n["value"]}</td><td>{n["kind"]}</td><td>{n["measure"][:62]}</td>'
    f'<td>{n["field"][:40]}</td></tr>' for n in V2["nodes"])
rules = "".join(f"<li>{x}</li>" for x in V2["rules"][:4])
panel = f'''<div class="rv" id="rv">
<h2>長高比對照　|　有效正投影真源 0.6049　·　舊版 0.7143（偏高 18.09%）</h2>
<div class="rvb"><button id="bOld">對照舊版（顯示層還原 0.7143）</button>
<button id="bV2" class="on">回到 v2（0.6049）</button><span id="rvState" style="font-size:11px;color:#4b7c88;margin-left:8px"></span></div>
<table class="rvt"><thead><tr><th>ID</th><th>值</th><th>口徑 kind</th><th>measure</th><th>source.field</th></tr></thead>
<tbody>{rows}</tbody></table>
<div class="rvn"><b>深入思考後的結論</b>：step-31 說「形制按實測比例建模、不取標註平均」，
三個形制比確由像素導出，但<b>整體 H 偷偷沿用了名義標註 250</b> —— 衝突只登記在
<code>label_vs_pixel_conflicts</code>，沒落進幾何層。屬 R19 家族在「標註口徑 ↔ 像素口徑」
整體尺度上的漏網，也是 R55 量綱錯配的近親。<br>
<b>本輪升級</b>：H 250 → 211.715（=0.6049×350），全部 z ×0.84686，<b>r 一項未動</b>；
D=350、口/腰 0.6279、足/腰 0.5393、赤道 0.523·H 全部凍結。<br>
<ul style="margin:6px 0 0;padding-left:20px">{rules}</ul></div>
</div>
'''
sub('<div class="rp" id="rp">', panel + '<div class="rp" id="rp">')

# ---- 5. 显示层对照 JS（追加在 </script> 前） ----
js = '''
// ---- step-34 长高比对照（显示层示意，不改 D / spec / 网格） ----
let rz = 1.0;                    // 显示层 z 缩放；v2=1，旧版=1/0.84686
const Z_OLD = 1/0.84686;
const rvState=document.getElementById('rvState');
function lbl(){rvState.textContent = rz===1?'当前 v2 · H/D 0.6049':'对照旧版 · H/D 0.7143（显示示意）';}
document.getElementById('bOld').onclick=()=>{rz=Z_OLD;lbl();draw();};
document.getElementById('bV2').onclick=()=>{rz=1.0;lbl();draw();};
lbl();
// 在不改原 project() 定义的前提下，用包装函数把 z 缩放注入所有顶点
const _proj = project;
project = function(p){return _proj([p[0],p[1],p[2]*rz]);};
draw();
'''
sub('</script>', js + '</script>')
# 原页面 project 是 function 声明，可被重新赋值；但 vm 严格模式外可行。
# 同时把 draw 调用一次以刷新


OUT.write_text(h, encoding="utf-8")
ext = re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', h)
print(json.dumps({"file":str(OUT),"bytes":OUT.stat().st_size,
                  "H_over_D":DATA["mesh"]["H_over_D"],"height":DATA["mesh"]["height"],
                  "ratio_nodes":len(V2["nodes"]),"panel":'id="rv"' in h,
                  "data_v2":'"H_over_D":0.6049' in h,
                  "external":len(ext),"circle":h.count("<circle"),"ellipse":h.count("<ellipse"),
                  "old_page_untouched":SRC.stat().st_size==64441},ensure_ascii=False))
