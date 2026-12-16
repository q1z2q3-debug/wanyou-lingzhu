# -*- coding: utf-8 -*-
"""step-34 · 长高比升级对照板（纯线段，零圆/椭圆原语）"""
import json
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "runs/washer_ratio_truth/measurements.json").read_text(encoding="utf-8"))
UP = json.loads((ROOT / "runs/washer_ratio_upgrade/upgrade.json").read_text(encoding="utf-8"))
V2 = json.loads((ROOT / "projects/bodhi-water-washer/ratio_profile/washer_ratio_v2.json").read_text(encoding="utf-8"))
S1 = json.loads((ROOT / "specs/washer_biconical_truth.json").read_text(encoding="utf-8"))
S2 = json.loads((ROOT / "specs/washer_biconical_v2_truth.json").read_text(encoding="utf-8"))

INK,CYAN,SAND,RED,GOLD,PAPER,GREY = "#2a2622","#4b7c88","#ded3bf","#b03a2e","#a8802f","#fffdf8","#b9a98a"
W,H = 1400,1120
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="WenQuanYi Micro Hei, sans-serif">',
   f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
   f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
   f'<text x="50" y="64" font-size="23" fill="{INK}">舍利子空相水洗 · 長高比升級（有效真源 0.6049）</text>',
   f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 34 / 06　|　舊版 0.7143 沿用名義標註 → 偏高 18.09%　|　'
   f'H 250 → 211.715、D=350 與三個形制比凍結　|　零圓/橢圓原語</text>',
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
    PID[0]+=1;cid=f'r{PID[0]}'
    s.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{ww}" height="{hh}"/></clipPath></defs>')
    s.append(f'<g clip-path="url(#{cid})">')
    txt(x+14,y+26,title,14,CYAN)
def end():s.append('</g>')

def outline(spec,ox,oy,sc,col,ww=1.8,dash=None):
    """正投影半轮廓：从底足到口沿的右半侧折线 + 镜像左半侧"""
    sec=spec["sections"]
    pts=[(q[1],q[0]) for q in sec]
    # 右半
    for (r1,z1),(r2,z2) in zip(pts,pts[1:]):
        line(ox+r1*sc,oy-z1*sc,ox+r2*sc,oy-z2*sc,col,ww,dash)
        line(ox-r1*sc,oy-z1*sc,ox-r2*sc,oy-z2*sc,col,ww,dash)
    # 底/口水平线
    line(ox-pts[0][0]*sc,oy-pts[0][1]*sc,ox+pts[0][0]*sc,oy-pts[0][1]*sc,col,ww,dash)
    line(ox-pts[-1][0]*sc,oy-pts[-1][1]*sc,ox+pts[-1][0]*sc,oy-pts[-1][1]*sc,col,ww,dash)

# ---- 1 改前/改后正投影叠加 ----
panel(40,136,660,430,"一 · 改前 / 改後正投影疊加（同一 D=350，只改 H）")
ox,oy,sc=370,480,0.92
line(ox,oy+40,ox,oy-300,SAND,.9,"4 4")
outline(S1,ox,oy,sc,RED,1.6,"5 4")
outline(S2,ox,oy,sc,CYAN,2.0)
# 高度标注
for x,label,col,z in [(100,"舊 H=250（0.7143）",RED,250),(100,"v2 H=211.715（0.6049）",CYAN,211.715)]:
    yy=oy-z*sc
    line(100,yy,660,yy,col,.7,"3 3")
    txt(60,yy+4,label,10,col)
txt(60,520,'紅虛線 = 舊版偏高；青實線 = 有效真源校正後',11,INK)
txt(60,542,'口/腰 0.6279、足/腰 0.5393、赤道 0.523·H、D=350 全部不變',10,GOLD)
end()

# ---- 2 四口径读数轴 ----
panel(720,136,640,430,"二 · 四類長高比口徑（並列登記，不取平均）")
vals=[(0.5664,"A 軸測線框 550/971","形制旁證",GREY),
      (0.6049,"C 有效正投影 369/610","出複刻數值",CYAN),
      (0.6494,"B 渲染實物 850/1309","形制旁證",GREY),
      (0.7143,"名義標註 250/350","舊幾何誤用",RED)]
x0,x1,y0=790,1330,220
def px(v):return x0+(v-0.50)/0.25*(x1-x0)
for v in [0.55,0.60,0.65,0.70]:
    xx=px(v);line(xx,y0,xx,y0+230,SAND,.6,"3 3");txt(xx,y0+250,f'{v:.2f}',9,GOLD,"middle")
line(x0,y0+115,x1,y0+115,INK,1.2)
for i,(v,lab,role,col) in enumerate(vals):
    yy=y0+40+i*45;xx=px(v)
    line(xx,yy-9,xx,yy+9,col,2.2)
    txt(760,yy+4,lab[:26],10,col)
    txt(1120,yy+4,role,9,INK)
txt(760,500,'三份真源讀數落在 [0.566, 0.649]，有效正投影 0.6049 居中；',10,GOLD)
txt(760,518,'名義 0.7143 明顯偏高 —— 不是「差不多」，是 18.09% 的系統偏差',10,RED)
end()

# ---- 3 认知根因链 ----
panel(40,590,660,350,"三 · 深入思考：錯在哪一層")
steps=[
 ("step-31 聲明","形制按實測比例建模、不取標註平均"),
 ("確實做到","口/腰 0.6279、足/腰 0.5393、赤道 0.523·H 由像素導出"),
 ("漏網","整體 H 仍用名義標註 250 → H/D = 0.7143"),
 ("只登記","衝突寫進 label_vs_pixel_conflicts，未落進幾何層"),
 ("門沒查","step-31/step-32/step-33 的門無一條驗整體 H/D"),
 ("本輪落實","H = 0.6049×350 = 211.715，z×0.84686，r 一項未動"),
]
for i,(k,v) in enumerate(steps):
    yy=640+i*38
    col=RED if k in ("漏網","只登記","門沒查") else (GOLD if k=="本輪落實" else CYAN)
    txt(60,yy,k,11,col);txt(170,yy,v[:44],10,INK)
    if i<5:line(66,yy+8,66,yy+30,SAND,.8)
txt(60,884,'定性：R19 家族（文字↔幾何）在「標註口徑↔像素口徑」整體尺度的漏網；R55 量綱錯配近親',10,RED)
end()

# ---- 4 升级清单 ----
panel(720,590,640,350,"四 · 升級內容與凍結清單")
for i,(k,v) in enumerate([
 ("有效真源","step-31 四真源組的渲染三視正視圖（0.6049）"),
 ("重申 / 新增","圖34 軸測線框（A）、圖35 陶瓷渲染實物（B）作形制旁證"),
 ("新 spec","specs/washer_biconical_v2_truth.json（8 斷面 z 縮放）"),
 ("新網格","runs/washer_biconical_v2/ 1024 面 / 512 頂點 / 旋轉不變性 True"),
 ("新 3D","washer_3d_v2.html（含長高比對照與舊版切換）"),
 ("凍結","D=350、三個形制比、赤道位置、32 段、壁參數、舊檔、閾值"),
 ("不變","引擎 7 / 技能不增 / 增長形態 15 / UNSET 未填"),
]):
    yy=630+i*34
    txt(740,yy,k,11,CYAN);txt(870,yy,v[:52],10,INK if k not in ("凍結","不變") else GOLD)
    line(735,yy+9,1345,yy+9,"#efe8d8",.7)
end()

txt(50,980,'三問自檢：ledger = G-68 / R19 整體尺度漏網　|　基準 = 有效正投影真源 0.6049（A/B 只作旁證）　|　'
           '不變清單 15 項落盤',12,GOLD)
txt(50,1006,'新規則：只登記的標註↔像素衝突須聲明在哪層產物生效；整體尺度類比值須進幾何門驗收項',11,RED)
txt(50,1032,'誠實：軸測/產品視角讀數含俯角、口面展開與陰影，彼此不自洽仍只登記；v2 為概念級網格非工程殼體',11,CYAN)
txt(50,1058,'可跑證據：washer_ratio_measure.py / washer_ratio_upgrade.py / build_washer_3d_v2.py / '
            'washer_3d_v2_runtime.js / washer_ratio_gate.py',11,INK)
s.append('</svg>')
svg="\n".join(s)
assert "<circle" not in svg and "<ellipse" not in svg
p=ROOT/"design/16_水洗長高比升級_對照板"
p.with_suffix(".svg").write_text(svg,encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(),write_to=str(p.with_suffix(".png")),output_width=W,output_height=H)
print(json.dumps({"svg":str(p.with_suffix(".svg")),"png":str(p.with_suffix(".png")),
                  "line_tags":svg.count("<line"),"circle":0,"ellipse":0},ensure_ascii=False))
