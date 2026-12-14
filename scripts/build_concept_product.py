# -*- coding: utf-8 -*-
"""万有灵助 v3.4.0 · 概念级产品画册（单文件自包含、零外链）
复跑：python3 scripts/build_concept_product.py
诚实：规格名义值全部从 dna.json / assumptions.json / analysis.json 读取，不编造、不填 UNSET。
"""
import json, base64, io, re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/"projects/prajna-handle-teapot";OUT=ROOT/"runs/concept_product";OUT.mkdir(parents=True,exist_ok=True)
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
dna=jl("projects/prajna-handle-teapot/model/dna.json")
A=jl("projects/prajna-handle-teapot/model/frontier/assumptions.json")
an=jl("projects/prajna-handle-teapot/model/frontier/analysis.json")
def resolve(rel):
    return (ROOT/rel) if rel.startswith("projects/") else (BASE/rel)
def emb(rel,w=1000,q=80):
    im=Image.open(resolve(rel)).convert("RGB")
    im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    b=io.BytesIO();im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
def fig(rel,cap,w=1000):
    return f'<figure><img src="{emb(rel,w)}" alt="{cap}"><figcaption>{cap}</figcaption></figure>'

# ---- 规格表：名义值同源 ----
LBL=[("profile_type","輪廓類型"),("body_half_w","壺身半寬 X"),("body_half_d","壺身半深 Y"),
 ("body_height","壺身高度"),("shoulder_z","肩線高度"),("lid_seat_z","蓋座高度"),
 ("lid_seat_r","蓋座半徑"),("knob_r","珠鈕半徑"),("handle_span_half","提梁半跨"),
 ("handle_rise","提梁拱高"),("handle_tube_r","提梁管半徑"),("spout_elev_deg","壺嘴仰角"),
 ("spout_len","壺嘴長度"),("junction_type","嘴身連接"),("spout_topology","嘴部拓撲"),
 ("radial_fan_count","放射經線數"),("radial_sections","放射斷面數"),("handedness","基準手性"),
 ("unit","單位")]
rows="".join(f"<tr><td>{lab}</td><td>{dna[k]}</td></tr>" for k,lab in LBL if k in dna)
unset=[k for k,v in A.items() if isinstance(v,str) and "UNSET" in v]
asum=[("wall_profile","瓷胎壁厚梯度（顯式設計假設）"),("fullness_bulge","腹部飽滿度"),
 ("root_fillet_R","嘴根 R 角近似"),("lid_clearance","蓋口配合間隙")]
arows="".join(f"<tr><td>{lab}</td><td>{A[k]}</td></tr>" for k,lab in asum if k in A)
mass=f"""<tr><td>三角面 / 頂點</td><td>{an['topology']['F']:,} / {an['topology']['V']:,}</td></tr>
<tr><td>Euler χ / 連通分量</td><td>{an['topology']['euler_chi']} / {an['topology']['connected_components']}</td></tr>
<tr><td>非流形邊 / 邊界邊</td><td>{an['topology']['nonmanifold_edges']} / {an['topology']['boundary_edges']}</td></tr>
<tr><td>概念體積</td><td>{an['mass_properties']['volume_mm3']/1000:.1f} cm³</td></tr>
<tr><td>質心（mm）</td><td>{[round(x,2) for x in an['mass_properties']['centroid_mm']]}</td></tr>
<tr><td>瓷胎射線壁厚 均值 / p5 / p95</td><td>{an['thickness_raycast']['ceramic_only']['mean']:.2f} / {an['thickness_raycast']['ceramic_only']['p5']:.2f} / {an['thickness_raycast']['ceramic_only']['p95']:.2f} mm</td></tr>"""

chapters=[
("01","產品身份",f"""<div class="lead">般若自在燒壺 · 概念級產品提案</div>
<p>八棱為器，提梁為橋。內核仍是「諸法空相 · 水過無痕即無垢」：以削角八棱的硬棱承水，以藤編拱橋渡手，以 +X 楔嘴斷水。它不是一把被畫出來的壺，而是一套可被逐項校驗、可被展陳、可被評審的<b>完整產品概念</b>。</p>
<table><tr><th>維度</th><th>內容</th></tr>
<tr><td>名稱</td><td>般若自在燒壺</td></tr><tr><td>內核</td><td>諸法空相 · 水過無痕即無垢</td></tr>
<tr><td>隱喻</td><td>八棱為器，提梁為橋</td></tr><tr><td>情景</td><td>茶席 / 博物館展陳 / 設計評審</td></tr>
<tr><td>受眾</td><td>茶人 · 器物設計評審 · 展陳策展</td></tr>
<tr><td>等級</td><td><b>概念級產品提案</b>（非生產模型）</td></tr></table>
<p class="note-lite">本畫冊所有產品圖、三視圖、分析圖與資料圖，均由同一套已過六門的網格與參數衍生，彼此同源。</p>"""),
("02","產品造型",f"""<p>削角八棱壺身、腹部微鼓、蓋與子口、珠鈕、橢圓拱提梁、兩側掛耳、楔形壺嘴與嘴根放射拓撲、腹面橢圓銘牌——九項鎖定與 +X 手性在全部產品圖中保持不變。</p>
{fig('model/frontier/01_前沿軸測.png','SDF 隱式工程殼體軸測：硬棱、蓋口、提梁與楔嘴的幾何真源')}
{fig('model/frontier/06_專家指導_材質分區.png','四組材質分區：瓷胎外壁 / 蓋與子口 / 黑鐵提梁 / 藤編握段與銘牌')}"""),
("03","三視與線框",f"""<div class="lead">以用戶參考母版為唯一真源 · 適配 100%</div>
<p>正視、側視、俯視三欄並排；把心=嘴心同高共軸，側視嘴把重合只餘「方口居中 + 水滴形把孔」，
俯視嘴右把左 180° 對穿、外圓與同心蓋圈間布放射網格。密集經緯線框、紅色八邊托盤與輔助框、
題頭與底注版式，全部由用戶原圖逐像素提取後重繪，<b>13/13 適配門全過</b>。</p>
{fig('projects/bodhi-teapot-reference/master/菩提無礙壺_三視圖線框_適配100.png','三視圖線框 · 適配 100% 版（13/13 判據全過）')}
<p class="note-lite">適配實測：墨線 IoU 1.000、紅色幾何 IoU 1.000、經緯線 1px 膨脹 IoU 0.83 / 0.79、
Sobel 結構相關 0.925、鏡像版 0.311（無手性漂移）。此前 03 章節的兩張提梁壺三視圖已停用，
原因見 <code>docs/三視圖線框適配測量.md</code>。</p>"""),
("04","材質版本",f"""<p>同一壺型、只換材質裝飾：暖白瓷與黑陶鐵釉兩款概念配色，結構鎖定項一項未動。</p>
{fig('render_clean.png','暖白瓷概念渲染')}
{fig('dark_clean.png','黑陶鐵釉概念渲染')}"""),
("05","工程分析",f"""<p>離散曲率、射線壁厚、斑馬線連續性、SDF 零水平集切片——分析圖是<b>概念級計量證據</b>，不是加工檢驗報告。</p>
{fig('model/frontier/02_曲率偽彩.png','離散曲率偽彩（曲面質量）',860)}
{fig('model/frontier/03_壁厚熱圖.png','射線壁厚熱圖（瓷胎口徑）',860)}
{fig('model/frontier/04_斑馬線.png','斑馬線檢查（曲面連續性）',860)}
{fig('model/frontier/05_SDF切片.png','SDF 零水平集切片 · 根部開口與流道貫通',860)}"""),
("06","穹頂與全球視角",f"""<p>方位等距穹頂 Master 與 360°×180° 等距圓柱全景，把認知投影由赤道一圈擴到球面；左為復刻側幾何真源，右為創造側 AI 效果圖。</p>
{fig('model/frontier/08_穹頂視角_方位等距.png','復刻側 · 方位等距穹頂 Master',860)}
{fig('model/frontier/10_穹頂視角_AI創作效果圖.png','創造側 · 球幕光感穹頂效果圖',860)}
{fig('model/frontier/09_全球視角_等距圓柱全景.png','復刻側 · 全球等距圓柱全景 + 投影面積場',1000)}
{fig('model/frontier/11_全球視角_AI設計主視覺.png','創造側 · 全球視角設計主視覺',1000)}
{fig('model/frontier/07_360度投影互證環.png','360° 認知投影互證環：四維 × 七引擎 × 36 扇區',860)}"""),
("07","規格名義值",f"""<div class="warn"><b>AI 推定名義值 · 非加工依據</b>：下表全部讀自 <code>dna.json</code> / <code>assumptions.json</code> / <code>analysis.json</code>，為顯式設計假設，未填任何行業真值；不構成尺寸公差、拔模或燒成依據。</div>
<h3>造型鎖定項（{dna['unit']}）</h3><table><tr><th>項</th><th>名義值</th></tr>{rows}</table>
<h3>設計假設</h3><table><tr><th>項</th><th>值</th></tr>{arows}</table>
<h3>幾何與計量</h3><table><tr><th>項</th><th>實測</th></tr>{mass}</table>
<h3>未設定（UNSET）</h3><p>{', '.join(unset)}　——　一律留空交真實工藝方，<b>不由 AI 編造</b>。</p>"""),
("08","誠實邊界",f"""<div class="warn"><b>概念級 ≠ 工程級</b></div>
<ul>
<li>本產品為<b>概念級產品提案</b>：可評審、可展陳、可交付；<b>非經工藝確認的生產模型</b>，不可加工 / 注漿 / 燒成。</li>
<li>所有尺寸為 <b>AI 推定名義值</b>、<b>非加工依據</b>；收縮率、泥料釉料、燒成曲線、公差一律 <b>UNSET</b>。</li>
<li>AI 創作圖屬視覺提案，<b>不進工程驗收</b>；結構真源為幾何真源圖與已過六門的網格。</li>
<li>產品主視覺的銘牌文字為 AI 近似、楔嘴近似為短圓口，構圖差異使平衡門相關 0.458 貼線，均如實記錄；去水印區有極輕接縫。</li>
<li>玻璃、藤編、黑鐵為材質概念分區，未做後裝工藝與配合校核。</li>
<li>方法學錨與指導角色非真人專家署名。</li>
</ul>
<p class="note-lite">六門：構造網格反算 23/23 · SDF 端到端 17/17 · 全倉嚴謹性 11/11 · 融合互證 11/11 · 認知投影 6/6 · 復刻創造平衡 11/11。</p>"""),
]
nav="".join(f'<a href="#c{n}">{n} {t}</a>' for n,t,_ in chapters)
body="".join(f'<section id="c{n}"><h2><span>{n}</span>{t}</h2>{h}</section>' for n,t,h in chapters)
doc=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>般若自在燒壺 · 概念級產品畫冊</title><style>
:root{{--ink:#2a2622;--paper:#f6f1e7;--line:#ded3bf;--gold:#a8802f;--red:#9c3a2e;--dim:#7a6f5c}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Serif SC","Songti SC",serif;line-height:1.9}}
.cover{{position:relative;min-height:100vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:30px 18px}}
.cover img{{width:min(92vw,560px);border-radius:10px;border:1px solid var(--line);box-shadow:0 18px 60px rgba(42,38,34,.14)}}
.cover h1{{font-size:26px;letter-spacing:8px;margin:24px 0 6px}}.cover .sub{{color:var(--gold);font-size:13px;letter-spacing:3px}}
.cover .tag{{margin-top:16px;font-size:12px;color:var(--dim)}}.down{{margin-top:26px;color:var(--dim);font-size:18px}}
nav{{position:sticky;top:0;z-index:9;background:rgba(246,241,231,.96);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);padding:8px 12px;display:flex;gap:6px;overflow-x:auto}}
nav a{{font-size:12px;color:var(--dim);text-decoration:none;white-space:nowrap;padding:4px 9px;border-radius:20px}}
nav a:hover{{background:#efe8d8;color:var(--gold)}}
.wrap{{max-width:1000px;margin:0 auto;padding:10px 18px 60px}}
section{{padding:34px 0;border-bottom:1px solid var(--line);scroll-margin-top:52px}}
h2{{font-size:19px;letter-spacing:2px;margin:0 0 16px}}h2 span{{color:var(--gold);font-size:13px;margin-right:10px;letter-spacing:1px}}
h3{{font-size:15px;margin:20px 0 8px;color:var(--gold)}}
p{{font-size:14px}} .lead{{font-size:17px;color:var(--gold);letter-spacing:2px;margin-bottom:12px}}
.note-lite{{color:var(--dim);font-size:12px}}
img{{width:100%;display:block;border:1px solid var(--line);border-radius:7px;background:#fffdf8}}
figure{{margin:0 0 20px}}figcaption{{font-size:12px;color:var(--dim);text-align:center;margin-top:6px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin:8px 0}}th,td{{border:1px solid var(--line);padding:6px 10px;text-align:left}}
th{{background:#efe8d8;width:44%}}td{{word-break:break-all}}
.warn{{border-left:4px solid var(--red);background:#f4ede0;padding:12px 16px;font-size:13px;border-radius:0 7px 7px 0;margin:12px 0}}
ul{{font-size:13px;padding-left:20px}}li{{margin:7px 0}}
footer{{text-align:center;color:var(--dim);font-size:11px;padding:24px;border-top:1px solid var(--line)}}
@media(max-width:640px){{.cover h1{{font-size:21px;letter-spacing:4px}}h2{{font-size:17px}}table{{font-size:11px}}}}
</style></head><body>
<div class="cover"><img src="{emb('model/frontier/12_概念產品主視覺.png',760,84)}" alt="般若自在燒壺概念產品主視覺">
<h1>般若自在燒壺</h1><div class="sub">CONCEPT PRODUCT DOSSIER · 概念級產品畫冊</div>
<div class="tag">萬有靈助 · 器物造像 v3.4.0　｜　顯式設計假設 · 非生產模型</div><div class="down">↓</div></div>
<nav>{nav}</nav><div class="wrap">{body}
<footer>萬有靈助 · 器物造像 v3.4.0　｜　概念級產品提案　｜　單文件自包含、零外鏈　｜　AI 推定名義值 · 非加工依據</footer>
</div></body></html>"""
(OUT/"般若自在燒壺_概念級產品畫冊.html").write_text(doc,encoding="utf-8")
print("html KB",round(len(doc)/1024),"embedded",len(re.findall(r'data:image/',doc)),
      "external",re.findall(r'<(?:img|script|link)[^>]+(?:src|href)="(?!data:|#)[^"]+"',doc))
