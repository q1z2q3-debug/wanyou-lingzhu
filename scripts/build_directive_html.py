# -*- coding: utf-8 -*-
"""万有灵助 v3.1.0 · 专家指导设计：前后对照板 + 单文件 HTML 解读（零外链）
复跑：python3 scripts/build_directive_html.py
"""
import json, base64, io, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent.parent
FR=ROOT/"projects/prajna-handle-teapot/model/frontier"
ED=ROOT/"runs/expert_directive"; ED.mkdir(parents=True,exist_ok=True)
after=json.loads((FR/"analysis.json").read_text(encoding="utf-8"))
before=json.loads((ED/"before/analysis.json").read_text(encoding="utf-8"))
fp="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
F=lambda s:ImageFont.truetype(fp,s)
def emb(path,w=760,q=82):
    im=Image.open(path).convert("RGB"); h=round(im.height*w/im.width)
    im=im.resize((w,h),Image.LANCZOS); b=io.BytesIO(); im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode(),(w,h)

# ---- 前后对照板：2 列 × 3 行 ----
cells=[(ED/"before/01_前沿軸測.png","指導前 · 軸測 (v2.3.0)",FR/"01_前沿軸測.png","指導後 · 軸測 (v3.1.0)"),
       (ED/"before/03_壁厚熱圖.png","指導前 · 壁厚熱圖（恆定 4.0）",FR/"03_壁厚熱圖.png","指導後 · 壁厚熱圖（梯度 5.0→3.6）"),
       (FR/"01_前沿軸測.png","form-lock 基準未動",FR/"06_專家指導_材質分區.png","新增 · 材質分區（D-03）")]
CW,CH=760,820; PAD,HEAD=18,34
board=Image.new("RGB",(CW*2+PAD*3,(CH+HEAD)*3+PAD*4),"#f6f1e7");d=ImageDraw.Draw(board)
items=[]
for r,(p1,t1,p2,t2) in enumerate(cells):
    for c,(p,tt) in enumerate([(p1,t1),(p2,t2)]):
        im=Image.open(p).convert("RGB");im.thumbnail((CW,CH),Image.LANCZOS)
        x=PAD+c*(CW+PAD); y=PAD+r*(CH+HEAD+PAD)
        d.rectangle((x,y,x+CW,y+HEAD),fill="#efe8d8");d.text((x+12,y+7),tt,font=F(20),fill="#2a2622")
        board.paste(im,(x,y+HEAD));d.rectangle((x,y,x+CW,y+HEAD+CH),outline="#ded3bf",width=1)
        items.append((p,tt))
board.save(ED/"專家指導_前後對照板.png")
b64,(bw,bh)=emb(ED/"專家指導_前後對照板.png",1400,84)
a64,_=emb(FR/"06_專家指導_材質分區.png",900,84)

def num(v): return f"{v:.2f}"
bT,bA=before["thickness_raycast"]["ceramic_only"],after["thickness_raycast"]["ceramic_only"]
rows=f"""| 項 | 指導前 | 指導後 |
|---|---|---|
| 壁厚模型 | 恆定 4.0 | 梯度 5.0 → 3.6（顯式設計假設） |
| 瓷胎壁厚均值 | {num(bT['mean'])} | {num(bA['mean'])} |
| p5 / p95 | {num(bT['p5'])} / {num(bT['p95'])} | {num(bA['p5'])} / {num(bA['p95'])}（p95 收窄） |
| 體積 cm³ | {before['mass_properties']['volume_mm3']/1000:.1f} | {after['mass_properties']['volume_mm3']/1000:.1f} |
| glb primitives | 1（分區未生效） | **{after['expert_directives']['material_primitives']}**（真分區） |
| 敏感性項 | 1 | 2（dV/d梯度 = {after['sensitivity']['dVolume_dWallGradient_lowres']:,.0f}） |
| 分析圖 | 5 | 6 |
| watertight | 0 / 0 | {after['topology']['nonmanifold_edges']} / {after['topology']['boundary_edges']} |"""
tbl="".join("<tr>"+"".join(f"<td>{c}</td>" for c in l.strip("|").split("|"))+"</tr>" for l in rows.splitlines()[2:])

D=[("科學家 · D-01","把恆定 4.0 壁厚改成沿高度梯度：底 5.0 → 腹 4.0 → 口 3.6。底厚以承燒成變形與自重，口輕以利斷水；用射線壁厚 p5/p95 與 watertight 驗收，不得破流形。","`wall_profile` 進假設表；`body_inner` 只讀參數","p5 ≥ 3.2、p95 ≤ 5.8、watertight 0/0"),
   ("編程大佬 · D-02","把梯度外置到假設表，場函數只讀參數；新增 dV/d(梯度幅度) 敏感性一項；三道反算門全綠才算指導落地，不許改公式湊數。","梯度幅度可調、敏感性入 `analysis.json`","23/23 · 17/17 · 11/11"),
   ("設計師 · D-03","九項鎖定與手性一律不許動。把材質分區從名義三組做成真四組；軸測預覽須能一眼辨出分區，讓視覺重心落在拱頂與嘴根之間。","按面重心分 4 組 primitive + 新分區軸測圖","glb 4 primitives、form-lock 九項未動"),
   ("教授 · D-04","把「指令 → 參數 → 驗證 → 產物」固化成一張 Design Directive Card 模板；下一個器物只需換 spec + 換指令即可復用。","`templates/Design-Directive-Card.md`","模板六欄齊備、可被通道 spec 引用")]
cards="".join(f'<div class="dc"><div class="dn">{n}</div><div class="di">{i}</div><div class="dm">落點 {p}<br>驗收 {v}</div></div>' for n,i,p,v in D)

doc=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>專家指導設計 · 般若自在燒壺 v3.1.0</title><style>
:root{{--ink:#2a2622;--paper:#f6f1e7;--line:#ded3bf;--gold:#a8802f;--red:#9c3a2e;--dim:#7a6f5c}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Serif SC","Songti SC",serif;line-height:1.85}}
.wrap{{max-width:1000px;margin:0 auto;padding:24px 16px 50px}}
h1{{font-size:22px;letter-spacing:2px;margin:0 0 4px}}.sub{{color:var(--dim);font-size:12px;margin-bottom:18px}}
h2{{font-size:16px;letter-spacing:1px;margin:26px 0 10px;padding-left:10px;border-left:4px solid var(--gold)}}
img{{width:100%;display:block;border:1px solid var(--line);border-radius:6px;background:#fffdf8}}
.ok{{border-left:4px solid var(--gold);background:#fffdf8;padding:10px 14px;font-size:13px}}
.note{{border-left:4px solid var(--red);background:#f4ede0;padding:10px 14px;font-size:13px;border-radius:0 6px 6px 0}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.dc{{background:#fffdf8;border:1px solid var(--line);border-radius:9px;padding:12px 14px;font-size:13px}}
.dn{{color:var(--gold);font-size:14px;letter-spacing:1px;margin-bottom:5px}}
.di{{font-weight:bold;margin-bottom:7px}}.dm{{color:var(--dim);font-size:12px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{border:1px solid var(--line);padding:6px 9px;text-align:left}}th{{background:#efe8d8}}
figcaption{{font-size:12px;color:var(--dim);margin-top:5px;text-align:center}}figure{{margin:0 0 14px}}
footer{{text-align:center;color:var(--dim);font-size:11px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}}
@media(max-width:640px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<h1>專家指導設計 · 般若自在燒壺</h1>
<div class="sub">萬有靈助 v3.1.0 · 單文件自包含 · 指令驅動，不是提問驅動</div>
<div class="ok"><b>你說的是對的</b>：v3.0.0 把四類視角歸約成「四問」去<b>審判據</b>，那是指導的準備，不是指導本身。
本輪把它們翻轉成<b>四條祈使指令</b>，直接下達設計現場：改了壁厚模型、參數結構、材質分區與敏感性，
並全量重跑網格與五張分析圖。<b>角色是方法學錨點（自設指導角色），不是真人專家署名。</b></div>

<h2>四條指令（祈使句）</h2><div class="grid">{cards}</div>

<h2>指導前 → 指導後</h2>
<figure><img src="{b64}" alt="專家指導前後對照板"><figcaption>前 / 後對照：軸測、壁厚熱圖、材質分區（v2.3.0 → v3.1.0）</figcaption></figure>
<table><tr><th>項</th><th>指導前</th><th>指導後</th></tr>{tbl}</table>
<div class="note" style="margin-top:10px"><b>D-03 自查抓到的實質問題</b>：舊 glb 只有 <b>1 個 primitive</b>，
三組 MATS 只是宣告、分區從未在產物裡生效 —— 又一處文字層↔幾何層靜默矛盾（R19/R26 家族）。
本輪按面重心做真四組，且 <b>form-lock 九項鎖定與手性一項未動</b>。</div>

<h2>材質分區（新增第 6 張分析圖）</h2><img src="{a64}" alt="材質分區軸測">

<h2>三道門與誠實邊界</h2>
<div class="ok">構造網格反算 <b>23/23</b> · SDF 端到端 <b>17/17</b>（零水平集殘差 p95 = 0.0304） ·
全倉嚴謹性 <b>11/11</b> · 千分制成熟度 925/1000。</div>
<div class="note" style="margin-top:10px">梯度壁厚是<b>顯式設計假設</b>，不是泥料收縮或窯溫真值；
UNSET 一條未填、收縮率不編造；概念級網格，非經工藝確認的生產模型，不可加工 / 注漿 / 燒成。
千分制真值側 45 分仍待人類接入（四開關契約），<b>不因本輪指導而自評</b>。</div>
<footer>萬有靈助 · 器物造像 v3.1.0 · PP-012 專家指導台 · 顯式設計假設 · 非生產模型</footer>
</div></body></html>"""
(ED/"專家指導設計解讀.html").write_text(doc,encoding="utf-8")
print("board",round(board.size[0]),"x",round(board.size[1]),"| html KB",round(len(doc)/1024),
      "| external",re.findall(r'<(?:img|script|link)[^>]+(?:src|href)="(?!data:|#)[^"]+"',doc))
