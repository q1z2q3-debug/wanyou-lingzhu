# -*- coding: utf-8 -*-
"""万有灵助 · 器物造像 v2.0.0 —— Pages 子路径可视化画廊生成器
单文件自包含：所有图片内嵌 base64，零外部资源依赖（G-08 教训的预防性检查）。
导航链接允许同源相对路径与 GitHub Release 绝对地址；不作为「外部资源引用」计。
复跑：python3 scripts/build_gallery.py
"""
import base64, io, json, re
from pathlib import Path
from PIL import Image
from string import Template

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"gallery"; OUT.mkdir(exist_ok=True)
P=ROOT/"projects"

def emb(rel,width,q=76):
    p=ROOT/rel
    im=Image.open(p).convert("RGB"); w,h=im.size
    im=im.resize((width,round(h*width/w)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()

CASES=[
{"id":"case-01","no":"01","name":"舍利子空相水洗","dir":"projects/bodhi-water-washer/",
 "asset":"case-01-bodhi-water-washer.zip",
 "body":"扁腹、出腰、收锥、矮圈足的盛水器",
 "core":"诸法空相，不生不灭，不垢不净，不增不减",
 "meta":"水洗承水而不留痕，水过无痕即「无垢」",
 "scene":"置于禅桌，承净水、净手、供养舍利子",
 "role":"起点案例：确立「灵魂卡 → 元素表 → 母版 → 换视角 → 排版 → 只标一个数 → 复核」七步法，以及只标内径 200mm 的尺寸纪律。",
 "evolution":"v0.1 → v0.5：从单张立体图到三视图，再到可复用的技能与模板库。",
 "imgs":[("projects/bodhi-water-washer/wire6/ru.png","六相线框 · 其一"),
         ("projects/bodhi-water-washer/wire6/zs.png","六相线框 · 其二"),
         ("projects/bodhi-water-washer/wire6/dh.png","六相线框 · 其三")],
 "bound":"概念设计图，非工程图纸；铭文逐字不变，尺寸线仅「内径 200mm」。"},
{"id":"case-02","no":"02","name":"菩提無礙壺 · 校正母版","dir":"projects/bodhi-teapot-reference/",
 "asset":"case-02-bodhi-teapot-reference.zip",
 "body":"把左嘴右、嘴把共轴的圆腹壶",
 "core":"共轴且对称（COLLINEAR & SYMMETRIC）",
 "meta":"正视分居两端 / 侧视前后重合 / 俯视二者均可见",
 "scene":"正投影设计板，正视·侧视·俯视三栏，模数 U=10mm",
 "role":"唯一结构真源。R9 发现手性盲区后，把「把左嘴右」写进 form-lock，闭环 TASK-010；共轴≠重叠的语义辨析亦出自此例。",
 "evolution":"v0.8.2 → v0.9.x：从读图辨析到手性入锁，使「同一壶型」可被机器校验。",
 "imgs":[("projects/bodhi-teapot-reference/master/master_clean.png","校正母版 · 把左嘴右"),
         ("projects/prajna-handle-teapot/refs/01-wire.png","结构真源参照 · 线框")],
 "bound":"概念设计图，非工程图纸；主尺寸线留白，未点名不擅自补数值。"},
{"id":"case-03","no":"03","name":"六棱分格亚克力容器","dir":"projects/hex-acrylic-organizer/",
 "asset":"case-03-hex-acrylic-organizer.zip",
 "body":"正六棱柱磨砂半透明亚克力分格容器（案头收纳 / 清供器）",
 "core":"一分为六，六归一；秩序生于空腔",
 "meta":"格而不隔，透明见心——隔板分格，但光仍可穿过",
 "scene":"案头，侧光穿过磨砂棱面，内部六格隐约可见",
 "role":"抽象出正六棱柱投影规则：正视（平面朝前）宽 2a、侧视（竖棱朝前）宽 √3·a，两者不等宽；仅俯视出现内外六边形与六条放射隔板；方形铭牌只存在于正面。",
 "evolution":"v0.7.2：首次「我在你指出前发现自己错了」的实证，通用投影技能与否定式禁令由此而来。",
 "imgs":[("projects/hex-acrylic-organizer/views/render_clean.png","渲染版三视图"),
         ("projects/hex-acrylic-organizer/views/wire_clean.png","白模线框三视图")],
 "bound":"概念设计效果图，非工程图纸；网格密度不代表真实布线。"},
{"id":"case-04","no":"04","name":"般若自在烧壶（提梁壶）","dir":"projects/prajna-handle-teapot/",
 "asset":"case-04-prajna-handle-teapot.zip",
 "body":"圆角方棱鼓腹提梁烧壶，白瓷 / 黑陶双相",
 "core":"提得起，放得下；一梁跨空，水火在中",
 "meta":"藤缠铁骨，柔不折刚；铭「般若自在」是器，也是用器的人",
 "scene":"炭火侧光，提梁拱成一道空弧，壶腹留白只落一行竖铭",
 "role":"主战场。三视图 → 三形态对照板 → 三维网格 → 工程化壳体 → 顶级 SDF 隐式场 watertight 壳体；14 步流水线、五张工程分析图、连续多轮 P0 纠正的复盘 R19~R24 全在此例。",
 "evolution":"v0.9.1 → v2.0.0：介质四次跃迁（二维图 → 三角网格 → 纯线拓扑 → 带壁厚壳体 → SDF 隐式场 + 可复测工程分析）。",
 "imgs":[("projects/prajna-handle-teapot/三形態對照板.png","三形态对照板"),
         ("projects/prajna-handle-teapot/model/frontier/01_前沿軸測.png","SDF 隐式工程壳体 · 轴测"),
         ("projects/prajna-handle-teapot/model/frontier/02_曲率偽彩.png","离散曲率伪彩"),
         ("projects/prajna-handle-teapot/model/frontier/03_壁厚熱圖.png","射线壁厚热图"),
         ("projects/prajna-handle-teapot/model/engineering/工程剖面示意.png","工程剖面示意 · 连接处到壶口")],
 "bound":"工艺常数为显式设计假设，UNSET 项未填；非经工艺确认的生产模型，不可加工 / 注浆 / 烧成。"},
]

BASE_CSS="""
:root{--ink:#2a2622;--paper:#f6f1e7;--line:#ded3bf;--gold:#a8802f;--red:#9c3a2e;--dim:#7a6f5c}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Serif SC","Songti SC",serif;line-height:1.85}
.wrap{max-width:960px;margin:0 auto;padding:24px 16px 54px}
a{color:var(--gold);text-decoration:none}
h1{font-size:23px;letter-spacing:3px;margin:2px 0 4px}
h2{font-size:16px;letter-spacing:1px;margin:26px 0 10px;padding-left:10px;border-left:4px solid var(--gold)}
.sub{color:var(--dim);font-size:12px;margin-bottom:16px}
.top{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;font-size:12px;color:var(--dim);border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:16px}
img{width:100%;display:block;border:1px solid var(--line);border-radius:6px;background:#fffdf8}
figure{margin:0 0 14px}figcaption{font-size:12px;color:var(--dim);margin-top:5px;text-align:center}
.ok{border-left:4px solid var(--gold);background:#fffdf8;padding:10px 14px;font-size:13px}
.note{border-left:4px solid var(--red);background:#f4ede0;padding:10px 14px;font-size:13px;border-radius:0 6px 6px 0}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.card{background:#fffdf8;border:1px solid var(--line);border-radius:9px;overflow:hidden;display:block;color:inherit;transition:transform .15s}
.card:hover{transform:translateY(-2px)}
.card .cap{padding:11px 13px 13px}
.card .no{font-size:11px;color:var(--gold);letter-spacing:2px}
.card .nm{font-size:16px;margin:2px 0 4px}
.card .cc{font-size:12px;color:var(--dim);line-height:1.6}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0}
.k{background:#fffdf8;border:1px solid var(--line);border-radius:8px;padding:10px;text-align:center}
.k b{display:block;font-size:19px;color:var(--gold)}.k span{font-size:11px;color:var(--dim)}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}th{background:#efe8d8}
.soul{background:#fffdf8;border:1px solid var(--line);border-radius:9px;padding:14px 16px;font-size:13px}
.soul div{margin:5px 0}.soul b{color:var(--gold);display:inline-block;min-width:4.5em}
.btn{display:inline-block;border:1px solid var(--gold);color:var(--gold);border-radius:6px;padding:6px 12px;font-size:12px;margin:4px 6px 4px 0}
footer{text-align:center;color:var(--dim);font-size:11px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}
@media(max-width:640px){.grid,.kpi{grid-template-columns:1fr 1fr}.kpi{grid-template-columns:1fr 1fr}}
"""

def shell(title,body,top_extra=""):
    return Template("""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>$title</title><style>"""+BASE_CSS+"""</style></head><body><div class="wrap">
<div class="top"><span><a href="../index.html">← 仓库文件索引</a> · <a href="index.html">画廊首页</a></span>
<span>萬有靈助 · 器物造像 v2.0.0 · <a href="https://github.com/q1z2q3-debug/wanyou-lingzhu">GitHub</a>$top_extra</span></div>
$body
<footer>萬有靈助 · 器物造像 v2.0.0 · 四案例可視化畫廊 · 單文件自包含</footer>
</div></body></html>""").substitute(title=title,body=body,top_extra=top_extra)

# ---- 首页 ----
cards=""
for c in CASES:
    thumb=emb(c["imgs"][0][0],560,74)
    cards+=f'''<a class="card" href="{c['id']}.html"><img src="{thumb}" alt="{c['name']}">
<div class="cap"><div class="no">CASE {c['no']}</div><div class="nm">{c['name']}</div>
<div class="cc">{c['core']}<br>{c['role'][:52]}…</div></div></a>'''
index_body=f'''<h1>器物造像 · 四案例可視化畫廊</h1>
<div class="sub">從一張水洗圖，到 SDF 隱式場 watertight 工程殼體 —— 四個案例，四段方法論的來路</div>
<div class="ok"><b>畫廊口徑</b>：四個案例各自成頁，圖片全部內嵌（零外鏈，單文件雙擊亦可看）；
導航連結指向同源頁面與 GitHub Release。每個案例包可在 <a href="https://github.com/q1z2q3-debug/wanyou-lingzhu/releases/tag/v2.0.0">Release v2.0.0</a> 下載。</div>
<div class="kpi"><div class="k"><b>4</b><span>案例項目</span></div><div class="k"><b>20</b><span>技能</span></div>
<div class="k"><b>11</b><span>PP 登記</span></div><div class="k"><b>43</b><span>TASK</span></div></div>
<h2>四個案例</h2><div class="grid">{cards}</div>
<h2>方法論的來路</h2>
<table><tr><th>案例</th><th>核心貢獻</th><th>版本線</th></tr>
'''+''.join(f'<tr><td>{c["no"]} {c["name"]}</td><td>{c["role"][:70]}…</td><td>{c["evolution"]}</td></tr>' for c in CASES)+'''</table>
<h2>誠實邊界</h2><div class="note">全部為概念設計圖／工程視角假設模型。工藝常數是顯式設計假設，
收縮率、泥料釉料、燒成曲線、公差一律 UNSET 未填；<b>非經工藝確認的生產模型，不可直接加工、注漿或燒成</b>。</div>'''
(OUT/"index.html").write_text(shell("器物造像 · 四案例可視化畫廊",index_body),encoding="utf-8")

# ---- 四个子页 ----
for i,c in enumerate(CASES):
    figs="".join(f'<figure><img src="{emb(rel,900,77)}" alt="{cap}"><figcaption>{cap}</figcaption></figure>' for rel,cap in c["imgs"])
    prev=CASES[i-1]["id"] if i>0 else "index"
    nxt=CASES[i+1]["id"] if i<len(CASES)-1 else "index"
    body=f'''<h1>CASE {c['no']} · {c['name']}</h1>
<div class="sub">`{c['dir']}` · 案例包 <a href="https://github.com/q1z2q3-debug/wanyou-lingzhu/releases/download/v2.0.0/{c['asset']}">{c['asset']}</a></div>
<h2>靈魂卡四句</h2><div class="soul">
<div><b>本體</b>{c['body']}</div><div><b>內核</b>{c['core']}</div>
<div><b>隱喻</b>{c['meta']}</div><div><b>情景</b>{c['scene']}</div></div>
<h2>在項目中的角色</h2><div class="ok">{c['role']}<br><span style="color:var(--dim)">{c['evolution']}</span></div>
<h2>可視化資產</h2><div class="grid">{figs}</div>
<h2>邊界</h2><div class="note">{c['bound']}</div>
<p style="font-size:12px;color:var(--dim);margin-top:18px">
<a class="btn" href="{prev}.html">← 上一案例</a><a class="btn" href="{nxt}.html">下一案例 →</a>
<a class="btn" href="index.html">畫廊首頁</a><a class="btn" href="https://github.com/q1z2q3-debug/wanyou-lingzhu/blob/main/docs/案例與Release索引.md">案例索引</a></p>'''
    (OUT/f"{c['id']}.html").write_text(shell(f"CASE {c['no']} · {c['name']}",body),encoding="utf-8")

# ---- 预防性检查：图片资源不得有外链 ----
bad=[]
for f in OUT.glob("*.html"):
    s=f.read_text(encoding="utf-8")
    ext=re.findall(r'<(?:img|script|link)[^>]+(?:src|href)="(?!data:|#)([^"]+)"',s)
    if ext: bad.append((f.name,ext))
    print(f.name,round(len(s)/1024),"KB","img external:",ext or "[]")
assert not bad, f"外链资源未清除: {bad}"
w=json.dumps({"cases":[c["id"] for c in CASES],"images_embedded":True,"external_resource_refs":0},ensure_ascii=False)
(OUT/"gallery-check.json").write_text(w,encoding="utf-8")
print("gallery-check: embedded images, 0 external resource refs")
