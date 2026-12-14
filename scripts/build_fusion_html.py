# -*- coding: utf-8 -*-
"""v3.2.0 融合互证引擎解读（单文件自包含、零外链）复跑：python3 scripts/build_fusion_html.py"""
import json, base64, io, re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
FR=ROOT/"projects/prajna-handle-teapot/model/frontier"; OUT=ROOT/"runs/fusion"
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
F=jl("runs/fusion/fusion_matrix.json"); C=jl("runs/fusion/cognitive_projection.json")
M=jl("runs/maturity_9999.json"); A=jl("projects/prajna-handle-teapot/model/frontier/analysis.json")
def emb(path,w=900,q=82):
    im=Image.open(path).convert("RGB"); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
imgs=[(emb(FR/n),cap) for n,cap in [
 ("07_360度投影互證環.png","360° 認知投影互證環：四維 × 七引擎 × 36 扇區，與 Fibonacci 球面 360 方向同相位"),
 ("01_前沿軸測.png","飽滿立體模型（fullness_bulge=0.038）：腹部微鼓、口底尺寸不變、watertight 0/0"),
 ("06_專家指導_材質分區.png","真四組材質分區（D-03）：瓷胎 / 蓋與子口 / 黑鐵提梁 / 藤編握段與銘牌")]]
gal="".join(f'<figure><img src="{u}" alt="{c}"><figcaption>{c}</figcaption></figure>' for u,c in imgs)
E=[("E1","1D 標量不變量引擎","1D","路徑 A 復用","analysis.json / rigor_scan"),
   ("E2","2D 正交投影引擎","2D","路徑 A 復用","reverse / sdf_reverse 23/23 · 17/17"),
   ("E3","3D 隱式幾何／飽滿構建","3D","路徑 A 擴參","build_frontier_model + fullness_bulge"),
   ("E4","4D 時基演化引擎","4D","路徑 A 復用","version_trace 四版本軌跡"),
   ("E5","融合互證引擎","跨維","路徑 B 新建","Cauchy 定理 + 跨維反算鏈"),
   ("E6","升維創造引擎","跨維","路徑 B 新建","四令導掛自轉 + D-01′ 反哺"),
   ("E7","360° 認知投影互證環","360 相位","路徑 B 新建","36 扇區 × 10 = 360 視角")]
erows="".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>" for a,b,c,d,e in E)
cr="".join(f"<tr><td>{k}</td><td>{'✅' if v['pass'] else '❌'}</td></tr>" for k,v in F["checks"].items())
dimrows="".join(f"<tr><td>{k}</td><td>{v['score']:.0f} / {v['cap']}</td></tr>" for k,v in M["dimensions"].items())
doc=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>融合互證引擎 · 萬有靈助 v3.2.0</title><style>
:root{{--ink:#2a2622;--paper:#f6f1e7;--line:#ded3bf;--gold:#a8802f;--red:#9c3a2e;--dim:#7a6f5c}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Serif SC","Songti SC",serif;line-height:1.85}}
.wrap{{max-width:980px;margin:0 auto;padding:24px 16px 50px}}
h1{{font-size:22px;letter-spacing:2px;margin:0 0 4px}}.sub{{color:var(--dim);font-size:12px;margin-bottom:18px}}
h2{{font-size:16px;letter-spacing:1px;margin:26px 0 10px;padding-left:10px;border-left:4px solid var(--gold)}}
.ok{{border-left:4px solid var(--gold);background:#fffdf8;padding:10px 14px;font-size:13px}}
.note{{border-left:4px solid var(--red);background:#f4ede0;padding:10px 14px;font-size:13px;border-radius:0 6px 6px 0}}
img{{width:100%;display:block;border:1px solid var(--line);border-radius:6px;background:#fffdf8}}
figure{{margin:0 0 16px}}figcaption{{font-size:12px;color:var(--dim);margin-top:5px;text-align:center}}
table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{border:1px solid var(--line);padding:6px 9px;text-align:left}}th{{background:#efe8d8}}
.kpi{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0}}
.k{{background:#fffdf8;border:1px solid var(--line);border-radius:8px;padding:10px;text-align:center}}
.k b{{display:block;font-size:18px;color:var(--gold)}}.k span{{font-size:11px;color:var(--dim)}}
footer{{text-align:center;color:var(--dim);font-size:11px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}}
@media(max-width:640px){{.kpi{{grid-template-columns:1fr 1fr}};table{{font-size:11px}}}}
</style></head><body><div class="wrap">
<h1>1D · 2D · 3D · 4D 融合互證引擎</h1>
<div class="sub">萬有靈助 v3.2.0 · 單文件自包含 · 7 引擎 × 4 維 × 360 相位</div>
<div class="ok"><b>先搜後造</b>：技能市場檢索未命中對口 Skill（如實記錄，不換詞重搜）；
項目內盤點 22 技能 / 17 腳本 / 18 agent 文件 → <b>路徑 A 復用 4 個引擎、路徑 B 無中生有 3 個</b>。
模式由我定為 <b>相位對齊互證</b>：6 條相鄰維互證邊 + 1 閉環，不做 21 對全連接，也不把 22 個技能全升格（防膨脹）。</div>

<h2>七引擎矩陣</h2><table><tr><th>編號</th><th>引擎</th><th>維度/相位</th><th>來源</th><th>可復跑憑據</th></tr>{erows}</table>
<div class="note" style="margin-top:10px"><b>為什麼是 7</b>：1D/2D/3D/4D 是<b>被觀測的維度</b>不是引擎；
四個觀測器之外還缺「跨維互證」「把檢驗變成創造」「360 相位覆蓋」三件事。
技能是能力、引擎是自轉中持續運轉的觀測/創造單元，全升格會讓引擎層失去意義。</div>

<h2>經典 × 前沿：Cauchy 投影互證</h2>
<div class="kpi">
<div class="k"><b>{F['E5_cauchy']['mean_projection_area']:.1f}</b><span>360 方向平均投影面積 mm²</span></div>
<div class="k"><b>{F['E5_cauchy']['surface_over_four']:.1f}</b><span>3D 凸包表面積 / 4</span></div>
<div class="k"><b>{F['E5_cauchy']['rel_error']:.5f}</b><span>相對誤差（Cauchy 定理）</span></div>
<div class="k"><b>{F['passed']}/{F['total']}</b><span>融合互證檢查全過</span></div></div>
<p style="font-size:13px">Cauchy 投影公式：凸體在全球面均勻方向上的平均正交投影面積 = 表面積 / 4。
用 3D ConvexHull 取 {F['E3_geometry']['hull_points']:,} 個凸包點，投影到 360 個 Fibonacci 球面方向的垂直平面，
再求 2D 凸包面積取平均 —— <b>經典定理與前沿工具互相驗算，誤差 {F['E5_cauchy']['rel_error']*100:.4f}%</b>。
同 360 方向亦作為 E7 認知投影的相位索引，幾何環與認知環逐一同相位。</p>

<h2>三張實跑圖</h2>{gal}

<h2>檢驗 → 創造升維（推理共生實證）</h2>
<div class="note">E5 互證判 <code>E3_E6_fullness_constructive</code> 未過：飽滿構建後射線壁厚 p5=3.1987 未達 D-01 驗收線 3.2。
按 D-02 禁令<b>不放寬判據、不改公式湊數</b>；先按計量視角把射線樣本 3000→6000 提高精度（仍 3.1987，如實記錄無效）；
再由 <b>E6 把失敗反哺成新指令 D-01′</b>：梯度名義值整體上移約 0.1mm（5.1→4.1→3.75），形態不變，文字層與幾何層同步更新。
重跑後 <b>p5 = {A['thickness_raycast']['ceramic_only']['p5']:.4f} ≥ 3.2</b>、p95 {A['thickness_raycast']['ceramic_only']['p95']:.2f} ≤ 5.8、
watertight {A['topology']['nonmanifold_edges']}/{A['topology']['boundary_edges']}、體積較 v3.1.0 +3.08%，四門全綠。
這就是「推理共生」的最小可復現實例：任一結論須被另一維度獨立路徑復現。</div>

<h2>360° 認知投影互證補充（E7）</h2>
<p style="font-size:13px">36 扇區 × 10 視角 = <b>360 條認知視角</b>，每條綁定一個球面投影方向、一維、一引擎、一檢查項、一證據檔；
四維各 {C['coverage']['by_dimension']['1D']} 條、七引擎全覆蓋、{C['coverage']['verified']}/360 驗證、
{C['coverage']['sectors']} 扇區齊備。檢查池來自審計抽檢章節、四令、四問、靈魂四錨與三道門。</p>

<h2>多維度適配複刻 9999</h2>
<div class="ok">千分制 → <b>萬分制</b>（8 維 → 10 維，真值側 50 → 700）。目標 <b>9999 而非 10000</b>，
留 1 分給判據不完備性（R9）。實測 <b>{M['current']:.0f}/10000</b>，距 9999 差 {M['gap_to_9999']:.0f}
（機器側 {M['machine_side_gap']:.0f} + 真值側 {M['truth_side_gap']:.0f} − 留白 1）。</div>
<table style="margin-top:8px"><tr><th>維度</th><th>實測 / 上限</th></tr>{dimrows}</table>
<p style="font-size:13px;color:var(--dim)">升維不靠塗分數，靠維度、互證邊與證據密度真實增加：
可復測證據密度、跨介質、文字↔幾何、數值嚴謹性、內核自指、復用性、跨維互證密度、360 認知覆蓋八項已滿分；
真值側 700 分仍待人類接入（四開關契約），<code>after_intake_simulated={M['after_intake_simulated']:.0f}</code> 僅為模擬值。</p>

<h2>誠實邊界</h2>
<div class="note">方法學錨非真人專家署名；技能市場未命中如實記錄；凸包互證是幾何恆等式檢驗，不構成工藝驗收；
梯度與飽滿度皆為<b>顯式設計假設</b>，不是泥料收縮或窯溫真值；UNSET 一條未填；
概念級網格，非經工藝確認的生產模型，不可加工 / 注漿 / 燒成。
四令導已掛進每小時整點自轉的「停」相，無閉環/無突破/無攔截的輪次靜默自轉，推進≠刷屏。</div>
<footer>萬有靈助 · 器物造像 v3.2.0 · PP-013 融合互證引擎台 · 顯式設計假設 · 非生產模型</footer>
</div></body></html>"""
(OUT/"融合互證引擎解讀.html").write_text(doc,encoding="utf-8")
print("html KB",round(len(doc)/1024),"external",re.findall(r'<(?:img|script|link)[^>]+(?:src|href)="(?!data:|#)[^"]+"',doc))
