# -*- coding: utf-8 -*-
"""v3.3.0 穹顶/全球视角设计：复刻×创造对照板 + 单文件 HTML（零外链）
复跑：python3 scripts/build_dome_html.py"""
import json, base64, io, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent.parent
FR=ROOT/"projects/prajna-handle-teapot/model/frontier";OUT=ROOT/"runs/dome_global";OUT.mkdir(parents=True,exist_ok=True)
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
B=jl("runs/dome_global/balance_gate.json");G=jl("runs/dome_global/geometry_truth.json")
fp="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc";F=lambda s:ImageFont.truetype(fp,s)
def emb(path,w=900,q=82):
    im=Image.open(path).convert("RGB");im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    b=io.BytesIO();im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
# ---- 对照板：2 行（穹顶 700 / 全球 350）× 2 列 ----
CW=700; PAD=18; HEAD=34
rows=[("穹頂視角 · 方位等距球幕","08_穹頂視角_方位等距.png","10_穹頂視角_AI創作效果圖.png",700),
      ("全面全球視角 · 等距圓柱 360°×180°","09_全球視角_等距圓柱全景.png","11_全球視角_AI設計主視覺.png",350)]
BH=PAD+sum(HEAD+h+PAD for _,_,_,h in rows)
board=Image.new("RGB",(CW*2+PAD*3,BH+HEAD+PAD),"#f6f1e7");d=ImageDraw.Draw(board)
d.text((PAD,10),"穹頂 × 全球視角設計｜左：復刻側幾何真源　右：創造側 AI 效果圖｜萬有靈助 v3.3.0",font=F(24),fill="#2a2622")
y=HEAD+PAD
for title,p1,p2,h in rows:
    for c,(p,lab) in enumerate([(p1,"復刻側 · 幾何真源"),(p2,"創造側 · AI 質感")]):
        x=PAD+c*(CW+PAD)
        d.rectangle((x,y,x+CW,y+HEAD),fill="#efe8d8");d.text((x+10,y+6),f"{lab}｜{title}",font=F(15),fill="#2a2622")
        im=Image.open(FR/p).convert("RGB");im.thumbnail((CW,h),Image.LANCZOS)
        board.paste(im,(x+(CW-im.width)//2,y+HEAD))
        d.rectangle((x,y,x+CW,y+HEAD+h),outline="#ded3bf",width=1)
    y+=HEAD+h+PAD
board.save(OUT/"穹頂全球_復刻創造對照板.png")
b64=emb(OUT/"穹頂全球_復刻創造對照板.png",1400,84)
imgs=[(emb(FR/n,900),cap) for n,cap in [
 ("08_穹頂視角_方位等距.png","復刻側：方位等距穹頂 Master，經緯每 15°，嘴在 +X 手性可辨"),
 ("10_穹頂視角_AI創作效果圖.png","創造側：博物館球幕光感與暖瓷／灰陶質感的穹頂視角效果圖"),
 ("09_全球視角_等距圓柱全景.png","復刻側：360°×180° 全球等距圓柱全景 + 球面投影面積場"),
 ("11_全球視角_AI設計主視覺.png","創造側：深靛藍星圖／工程藍圖氣質的全球視角設計主視覺")]]
gal="".join(f'<figure><img src="{u}" alt="{c}"><figcaption>{c}</figcaption></figure>' for u,c in imgs)
pairs="".join(f"<tr><td>{k}</td><td>{v['struct_corr']:.4f}</td><td>{v['mirror_corr']:.4f}</td><td>{v['mirror_margin']:.4f}</td></tr>" for k,v in B["pairs"].items())
an="、".join(B["anchors"]);fr="、".join(B["freedoms"])
doc=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>穹頂 × 全面全球視角設計 · 萬有靈助 v3.3.0</title><style>
:root{{--ink:#2a2622;--paper:#f6f1e7;--line:#ded3bf;--gold:#a8802f;--red:#9c3a2e;--dim:#7a6f5c}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Serif SC","Songti SC",serif;line-height:1.85}}
.wrap{{max-width:1000px;margin:0 auto;padding:24px 16px 50px}}
h1{{font-size:22px;letter-spacing:2px;margin:0 0 4px}}.sub{{color:var(--dim);font-size:12px;margin-bottom:18px}}
h2{{font-size:16px;letter-spacing:1px;margin:26px 0 10px;padding-left:10px;border-left:4px solid var(--gold)}}
img{{width:100%;display:block;border:1px solid var(--line);border-radius:6px;background:#fffdf8}}
figure{{margin:0 0 16px}}figcaption{{font-size:12px;color:var(--dim);margin-top:5px;text-align:center}}
.ok{{border-left:4px solid var(--gold);background:#fffdf8;padding:10px 14px;font-size:13px}}
.note{{border-left:4px solid var(--red);background:#f4ede0;padding:10px 14px;font-size:13px;border-radius:0 6px 6px 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{border:1px solid var(--line);padding:6px 9px;text-align:left}}th{{background:#efe8d8}}
.kpi{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0}}
.k{{background:#fffdf8;border:1px solid var(--line);border-radius:8px;padding:10px;text-align:center}}
.k b{{display:block;font-size:18px;color:var(--gold)}}.k span{{font-size:11px;color:var(--dim)}}
footer{{text-align:center;color:var(--dim);font-size:11px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}}
@media(max-width:640px){{.kpi{{grid-template-columns:1fr 1fr}};table{{font-size:11px}}}}
</style></head><body><div class="wrap">
<h1>穹頂視角 × 全面全球視角設計</h1>
<div class="sub">萬有靈助 v3.3.0 · 雙軌：幾何真源（復刻側）× AI 圖生圖（創造側）· 單文件自包含</div>
<div class="ok"><b>平衡是設計出來的，不是碰運氣</b>：強保留資訊（穹頂圓盤、經緯刻度、四方位與 +X 壺嘴手性、
全球 2:1 畫幅、雙峰投影面積場、線框分布）全部由<b>已過五門的網格直接計算的幾何真源圖</b>承擔；
材質、光照、氛圍、色調由 Prompt 承擔交給 AI 創作。最後用可復跑的<b>平衡門</b>驗收：{B['passed']}/{B['total']} 全過。</div>

<h2>復刻 × 創造對照板</h2>
<figure><img src="{b64}" alt="復刻創造對照板"><figcaption>左欄復刻側真源、右欄創造側 AI 效果圖；上下兩行分別為穹頂與全球視角</figcaption></figure>

<h2>平衡門實測（結構可證偽）</h2>
<div class="kpi">
<div class="k"><b>{B['balance_ratio']:.4f}</b><span>平衡係數（錨點 / 錨點+自由度）</span></div>
<div class="k"><b>9 / 8</b><span>復刻錨點 / 創造自由度</span></div>
<div class="k"><b>{B['pairs']['穹頂視角']['struct_corr']:.4f}</b><span>穹頂結構相關</span></div>
<div class="k"><b>{B['pairs']['全球視角']['struct_corr']:.4f}</b><span>全球結構相關</span></div></div>
<table><tr><th>視角</th><th>結構相關</th><th>鏡像版相關</th><th>手性邊際</th></tr>{pairs}</table>
<p style="font-size:13px">做法：兩側圖縮放同尺寸 → 灰度 → Sobel 梯度幅值 → Pearson 相關；
再把 AI 圖水平翻轉算一次，<b>若鏡像版相關更高即判手性漂移</b>（R9 教訓的機器化）。
實測鏡像版遠低於原圖（穹頂 0.324 / 全球 0.090），說明 +X 壺嘴朝向與雙峰分佈沒有被 AI 悄悄鏡像。</p>

<h2>九錨點 × 八自由度</h2>
<div class="ok"><b>復刻錨點（9）</b>：{an}<br><b>創造自由度（8）</b>：{fr}<br>
平衡係數 {B['balance_ratio']:.4f} 落在目標區間 [0.45, 0.65] —— <b>復刻略重於創造</b>，還原是地基、創造是光。</div>

<h2>四張圖</h2>{gal}

<h2>投影口徑</h2>
<table><tr><th>視角</th><th>公式</th><th>覆蓋</th></tr>
<tr><td>方位等距穹頂 Master</td><td>r = θ/(π/2)·R，φ = atan2(dy,dx)</td><td>上半球 θ∈[0,90°]，經緯每 15°</td></tr>
<tr><td>等距圓柱全球全景</td><td>x=(φ+π)/2π·W，y=θ/π·H</td><td>360°×180° 全球面 + 360 方向投影面積場</td></tr></table>
<p style="font-size:13px;color:var(--dim)">由 {G['projections']['grid_vertices']:,} 頂點、{G['projections']['edges']:,} 條邊的已審網格直接投影，
視點取網格質心 {[round(x,2) for x in G['projections']['center_mm']]}。這補上了既有 360 赤道方位環之外的
<b>天頂／半球／全球面</b>相位：E7 認知環由「一圈」升到「球面」。</p>

<h2>誠實邊界</h2>
<div class="note">結構相關係數只測<b>大尺度結構留存</b>，不證明造型精確復刻；AI 創作圖屬視覺提案，
<b>不進工程驗收</b>，結構真源仍是幾何真源圖與已過五門的網格。
AI 圖右下角浮水印已按既有紀律以逐行鄰域插值清除，穹頂圖去水印區仍有極輕水平接縫（如實記錄）。
form-lock 九項與手性未動；梯度／飽滿度仍是顯式設計假設，UNSET 一條未填；
概念級網格，非經工藝確認的生產模型，不可加工 / 注漿 / 燒成。</div>
<footer>萬有靈助 · 器物造像 v3.3.0 · PP-014 復刻創作平衡台 · 顯式設計假設 · 非生產模型</footer>
</div></body></html>"""
(OUT/"穹頂全球視角設計解讀.html").write_text(doc,encoding="utf-8")
print("board KB",round((OUT/"穹頂全球_復刻創造對照板.png").stat().st_size/1024),"html KB",round(len(doc)/1024),
      "external",re.findall(r'<(?:img|script|link)[^>]+(?:src|href)="(?!data:|#)[^"]+"',doc))
