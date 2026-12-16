# -*- coding: utf-8 -*-
"""step-35 · 落实链对照板（吃一堑长一智 / 学即行），纯线段零圆椭圆原语"""
import json
from pathlib import Path
import cairosvg

ROOT=Path(__file__).resolve().parent.parent
R=json.loads((ROOT/"runs/claim_chain/registry.json").read_text(encoding="utf-8"))
G=json.loads((ROOT/"runs/claim_chain_gate.json").read_text(encoding="utf-8"))
INK,CYAN,SAND,RED,GOLD,PAPER,GREY="#2a2622","#4b7c88","#ded3bf","#b03a2e","#a8802f","#fffdf8","#b9a98a"
W,H=1400,1120
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="WenQuanYi Micro Hei, sans-serif">',
 f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
 f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
 f'<text x="50" y="64" font-size="23" fill="{INK}">吃一塹長一智 · 學即行　|　懸置聲明落實鏈</text>',
 f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 35　|　87 權威節點 / 1336 次敘述回響 / 1 條活斷裂當場修 / '
 f'反事實 3 紅 1 綠　|　機制輪，幾何與閾值零改動</text>',
 f'<line x1="50" y1="108" x2="1350" y2="108" stroke="{SAND}"/>']

def esc(t):return str(t).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def txt(x,y,t,sz=12,c=INK,anchor=None):
 a=f' text-anchor="{anchor}"' if anchor else ''
 s.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}"{a}>{esc(t)}</text>')
def line(x1,y1,x2,y2,c=INK,ww=1.2,dash=None):
 d=f' stroke-dasharray="{dash}"' if dash else ''
 s.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{ww}"{d}/>')
PID=[0]
def panel(x,y,ww,hh,title):
 PID[0]+=1;cid=f'c{PID[0]}'
 s.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{PAPER}" stroke="{SAND}"/>')
 s.append(f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{ww}" height="{hh}"/></clipPath></defs>')
 s.append(f'<g clip-path="url(#{cid})">');txt(x+14,y+26,title,14,CYAN)
def end():s.append('</g>')

# ---- 1 一堑 ----
panel(40,136,660,430,"一 · 一塹（R68）：聲明與幾何之間斷了鏈")
chain=[("聲明","形制按實測建模、不取標註平均",CYAN),
       ("做到","口/腰、足/腰、赤道 0.523·H 由像素導出",CYAN),
       ("漏網","整體 H 仍用名義標註 250 → H/D 0.7143",RED),
       ("只登記","衝突寫進 label_vs_pixel_conflicts 就停在紙面",RED),
       ("門沒查","step-31/32/33 無一條驗整體 H/D",RED),
       ("結果","偏高 18.09%，到 step-34 才被用戶再指出",GOLD)]
for i,(k,v,col) in enumerate(chain):
 yy=186+i*54
 txt(60,yy,k,12,col)
 txt(160,yy,v[:46],11,INK)
 line(66,yy+10,66,yy+43,SAND,.9)
 line(160,yy+10,660,yy+10,"#efe8d8",.7)
txt(60,520,'病灶：不是圖錯，是「聲明 → 落點 → 產物 → 門」這條鏈沒有可機檢對象',11,RED)
end()

# ---- 2 一智 ----
panel(720,136,640,430,"二 · 一智：落實鏈四元組 + 8 類機檢")
for i,(k,v) in enumerate([
 ("claim","權威位點的懸置措辭（非敘述回響）"),
 ("disposition","active_layer 生效層 + inert_layer 明確不生效層"),
 ("evidence","產物欄位實讀 + 期望值逐條核對"),
 ("gate_item","綁定到具體門項，可復跑"),
]):
 yy=186+i*48
 txt(742,yy,k,12,CYAN);txt(900,yy,v[:44],10,INK)
 line(740,yy+10,1340,yy+10,"#efe8d8",.7)
txt(742,392,'8 類機檢：未綁定 0 / 生效證據一致 / 不生效層反噬 /',11,GOLD)
txt(742,410,'文本↔產物讀數一致 / 回響分離 / 權威位點 / 節點非平凡 / 排除顯式',11,GOLD)
txt(742,440,'判據對象定義：全庫 1336 次措辭絕大多數是 CHANGELOG/retro/progress 的',10,RED)
txt(742,458,'敘述回響；只收 87 個權威節點。若全掃即 R63 同族的檢測對象錯',10,RED)
txt(742,500,'新規則：只登記的衝突須聲明在哪層生效；整體尺度比值須進幾何門',11,CYAN)
end()

# ---- 3 即行 ----
panel(40,590,660,350,"三 · 即行：當場抓到一條仍活著的斷裂")
txt(60,632,'落實鏈剛接上，立刻在 step-34 自己的產物裡查出：',12,GOLD)
line(54,642,684,642,SAND)
txt(60,672,'runs/washer_ratio_truth/measurements.json 的 honesty 仍寫',11,INK)
txt(60,694,'「彼此不自洽（0.567 / 0.780）」—— 那是 grabCut 修正前的舊讀數',11,RED)
txt(60,722,'產物層實測：A=0.5664 / B=0.6494（逐欄位可讀）',11,CYAN)
txt(60,750,'處置：改生成器 honesty 綁定 A_axon_wire / B_render_product 欄位名，',11,INK)
txt(60,770,'不硬編碼數值以免再次過期；複跑整條鏈 + 門，未改幾何/閾值',11,INK)
txt(60,806,'反事實測試（記憶體注入、不寫盤）：',12,RED)
for i,(k,v) in enumerate(G["counterfactual"].items()):
 txt(80,832+i*24,f'{k}　{v}',10,RED if "判紅" in v else CYAN)
end()

# ---- 4 挂进链 ----
panel(720,590,640,350,"四 · 掛進複跑鏈：學不是寫在紙上")
for i,(k,v) in enumerate([
 ("掃描","scripts/claim_chain.py → runs/claim_chain/registry.json"),
 ("門","scripts/claim_chain_gate.py 20/20（含 3 組反事實）"),
 ("抽檢","agent/metacognition/audit.md 新增落實鏈條目"),
 ("技能","expert-panel / projection-visibility 各補一節"),
 ("復跑","每輪全門清單固定帶 claim_chain_gate"),
 ("不變","引擎 7 / 技能不增 / 增長形態 15 / 舊檔一字未改"),
 ("邊界","UNSET 未填、概念級非工程圖紙、全綠 ≠ 元認知滿意"),
]):
 yy=630+i*34
 txt(740,yy,k,11,CYAN);txt(870,yy,v[:52],10,GOLD if k in ("不變","邊界") else INK)
 line(735,yy+9,1345,yy+9,"#efe8d8",.7)
end()

txt(50,980,'三問自檢：ledger = G-69 / R68 落實鏈　|　基準 = step-34 v2 幾何與 20/20 門　|　'
           '不變清單 = 真源/幾何/閾值/舊檔/引擎 7/技能/增長形態 15/UNSET',12,GOLD)
txt(50,1006,'「學即行」的可證偽點：V1 未綁定、V2 名義值回流、V3 R68 塹重放 —— 三個變體全部判紅，'
            '實際版判綠',11,RED)
txt(50,1032,'誠實：87 節點為權威位點收斂、非窮盡全庫字面；反事實僅記憶體注入；'
            '機制輪未改任何器物數值；概念級非工程圖紙',11,CYAN)
txt(50,1058,'可跑證據：claim_chain.py / claim_chain_gate.py / build_claim_chain_board.py / '
            'build_claim_chain_html.py',11,INK)
s.append('</svg>')
svg="\n".join(s);assert "<circle" not in svg and "<ellipse" not in svg
p=ROOT/"design/17_落實鏈_吃一塹長一智"
p.with_suffix(".svg").write_text(svg,encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(),write_to=str(p.with_suffix(".png")),output_width=W,output_height=H)
print(json.dumps({"svg":str(p.with_suffix(".svg")),"png":str(p.with_suffix(".png")),
                  "line_tags":svg.count("<line"),"circle":0,"ellipse":0},ensure_ascii=False))
