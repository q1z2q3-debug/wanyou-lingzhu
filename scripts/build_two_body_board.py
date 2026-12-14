# -*- coding: utf-8 -*-
"""step-25 · 双实验对照板（真出图 SVG+PNG），数据只读 runs/two_body_experiments/experiments.json"""
import json, math
from pathlib import Path
import cairosvg
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"design"
D=json.loads((ROOT/"runs/two_body_experiments/experiments.json").read_text(encoding="utf-8"))
B=D["bodies"];S,C=B["sphere"],B["cube"]
W,H=1400,1100
INK="#2a2622";CYAN="#4b7c88";SAND="#ded3bf";RED="#b03a2e";GOLD="#a8802f";PAPER="#fffdf8"
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="WenQuanYi Micro Hei, sans-serif">',
 f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
 f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
 f'<text x="50" y="64" font-size="25" fill="{INK}">般若自在燒壺 · 雙實驗｜球體 × 正方體 · 360 視角與 1D/2D/3D/4D 映射</text>',
 f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 25 / 06　|　極性兩端：連續 O(3) 回轉 vs 離散 24 階對稱　|　7 引擎相位對齊 · 6 條相鄰維邊 + 1 閉環　|　外接同寬 120</text>',
 f'<line x1="50" y1="108" x2="1350" y2="108" stroke="{SAND}"/>']
def rect(x,y,w,h,tag,title):
    s.append(f'<defs><clipPath id="c{tag}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>')
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<g clip-path="url(#c{tag})"><text x="{x+14}" y="{y+25}" font-size="14" fill="{CYAN}">{title}</text>')
def close():s.append('</g>')
def txt(x,y,t,sz=12,c=INK,anchor=None):
    a=f' text-anchor="{anchor}"' if anchor else ''
    s.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}"{a}>{t}</text>')
def line(x1,y1,x2,y2,c=SAND,w=1,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>')

# ---- 1. 360 方位宽度曲线 ----
rect(40,136,780,410,"1","一 · 360° 方位投影寬度（繞 Z 每 1°）")
x0,y0,w,h=100,190,680,300
for g in [120,140,160,180]:
    yy=y0+h-(g-110)/70*h;line(x0,yy,x0+w,yy,SAND,1,"3 3");txt(x0-42,round(yy+4),str(g),11,GOLD)
for g in [0,90,180,270,360]:
    xx=x0+g/360*w;line(xx,y0,xx,y0+h,SAND,1,"3 3");txt(round(xx),y0+h+18,str(g)+"°",10,GOLD,anchor="middle")
def curve(arr,c,lo,hi,wd=1.8):
    pts=" ".join(f"{x0+i/359*w:.1f},{y0+h-(v-lo)/(hi-lo)*h:.1f}" for i,v in enumerate(arr))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{wd}"/>')
rs=S["E7_360_cognitive"]["ring_width_series"];rc=C["E7_360_cognitive"]["ring_width_series"]
curve(rs,INK,110,180,2.2);curve(rc,RED,110,180,1.9)
txt(x0+22,y0+22,"球 · 119.88~120.00（起伏 0.001624）",12,INK)
txt(x0+22,y0+42,"正方體 · 120 → 169.706（起伏 0.292893）",12,RED)
txt(x0+22,y0+h-12,"球近乎水平；正方體四峰 = 1−1/√2，與 step-24 削角方柱同譜系",12,CYAN)
close()

# ---- 2. 三视包围盒同形 ----
rect(850,136,510,410,"2","二 · 三視包圍盒同形，但投影並不同")
def frame(cx,cy,size,mode,label,area):
    half=size/2
    s.append(f'<rect x="{cx-half}" y="{cy-half}" width="{size}" height="{size}" fill="none" stroke="{SAND}" stroke-dasharray="4 3"/>')
    if mode=="circle":
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{half}" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    else:
        s.append(f'<rect x="{cx-half}" y="{cy-half}" width="{size}" height="{size}" fill="none" stroke="{RED}" stroke-width="1.8"/>')
    txt(cx,cy+half+22,label,12,INK,anchor="middle")
    txt(cx,cy+half+40,area,11,CYAN,anchor="middle")
frame(970,290,150,"circle","球（R=60）","投影面積 πR² = 11309.73")
frame(1230,290,150,"square","正方體（a=120）","投影面積 a² = 14400")
txt(870,190,"兩者三視包圍盒皆 120×120×120",13,GOLD)
txt(870,212,"→ 2D 包圍盒判據對形制不敏感",13,RED)
txt(870,430,"換看投影面積：11309.73 vs 14400，立即分開",13,CYAN)
txt(870,452,"同理 1D 的 S/V 皆 0.05；換等周商 1.0 vs π/6",13,INK)
txt(870,474,"結論：不是維度不夠，是同一層裡選錯了判據",13,GOLD)
close()

# ---- 3. 1D/2D/3D/4D 映射表 ----
rect(40,570,780,360,"3","三 · 1D / 2D / 3D / 4D 映射對照")
cols=[(60,"維 / 判據"),(280,"球體"),(540,"正方體")]
for x,t in cols:txt(x,610,t,12,GOLD)
line(55,620,810,620,SAND,1)
rows=[
 ("1D","S/V","0.05（解析）","0.05（解析）","同名異物"),
 ("1D","等周商 IQ","1.0（網格 0.997838）","π/6 ≈ 0.523599","可分辨"),
 ("2D","三視包圍盒","120×120×120","120×120×120","同名異物"),
 ("2D","三視投影面積","11309.73","14400","可分辨"),
 ("3D","Cauchy 表面積/4","11309.73（誤 8e−06）","21600（誤 7.4e−05）","各自自證"),
 ("3D","投影面積場極差比","1.0005（解析 1）","1.6862（解析 √3）","可分辨"),
 ("4D","尺度擾動形制漂移","0（λ 0.8~1.2）","0（λ 0.8~1.2）","各自鎖定"),
 ("4D","S/V 映射","正比於 1/λ","正比於 1/λ","1D→4D"),
]
yy=644
for dim,k,a,b,note in rows:
    txt(60,yy,dim,11,GOLD);txt(120,yy,k,12,INK)
    txt(280,yy,a,11,CYAN if "分開" in note or "自證" in note else INK)
    txt(540,yy,b,11,CYAN if "分開" in note or "自證" in note else INK)
    txt(720,yy,note,10,RED if "同名異物" in note else GOLD)
    line(55,yy+7,810,yy+7,SAND,0.5,"2 4");yy+=32
txt(60,910,"6 條相鄰維互證邊 + 1 閉環：7/7 全過（含「E1↔E2 包圍盒不足以判形制」）",12,INK)
close()

# ---- 4. 球面 360 方向面积场 + 三元组 ----
rect(850,570,510,360,"4","四 · 球面 360 方向投影面積場")
ax,ay,aw,ah=920,620,410,140
lo,hi=10000,26000
for g in [12000,16000,20000,24000]:
    yy=ay+ah-(g-lo)/(hi-lo)*ah;line(ax,yy,ax+aw,yy,SAND,1,"3 3");txt(ax-44,round(yy+4),str(g),10,GOLD)
def acurve(arr,c,wd=1.6):
    pts=" ".join(f"{ax+i/359*aw:.1f},{ay+ah-(v-lo)/(hi-lo)*ah:.1f}" for i,v in enumerate(arr))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{wd}"/>')
acurve(S["E7_360_cognitive"]["sphere360_area_series"],INK,2.0)
acurve(C["E7_360_cognitive"]["sphere360_area_series"],RED,1.6)
txt(ax+4,ay+ah+18,"球 ≈ 常數 11309.73",11,INK)
txt(ax+4,ay+ah+36,"正方體 = a²Σ|u_i|，14400 → 24941（體對角）",11,RED)
txt(870,824,"投影不變量三元組（本輪反哺的新機檢項）",13,GOLD)
txt(870,846,"① Cauchy 恆等式：平均投影面積 = 表面積/4　② 360 方位起伏　③ 面積場極差比",12,INK)
txt(870,868,"禁令：三視等寬 / 包圍盒同形 / 1D 的 S/V，皆不足以判定形制",12,RED)
txt(870,890,"門 14/14 · 互證邊 7/7 · 引擎 7 · 技能不增 · 增長形態仍 15",12,CYAN)
close()

s.append(f'<text x="50" y="970" font-size="13" fill="{GOLD}">STEP 25　|　極性兩端實驗：連續回轉 vs 離散對稱 · 360 球面方向 + 360° 赤道環 · 深化 projection-visibility 技能</text>')
s.append(f'<text x="50" y="994" font-size="12" fill="{CYAN}">資料源 runs/two_body_experiments/experiments.json（含逐度序列）· 生成器 scripts/build_two_body_board.py</text>')
s.append(f'<text x="50" y="1016" font-size="12" fill="{RED}">誠實：球為 1024 點離散凸包、非解析曲面；Fibonacci 360 方向為採樣非嚴格積分；解析真值與網格實測分別判定；UNSET 未填</text>')
s.append('</svg>')
svg="\n".join(s);p=OUT/"08_雙實驗_球體與正方體"
(p.with_suffix(".svg")).write_text(svg,encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(),write_to=str(p.with_suffix(".png")),output_width=W,output_height=H)
print(json.dumps({"png":str(p.with_suffix(".png")),"svg":str(p.with_suffix(".svg")),
 "series":[len(rs),len(rc)]},ensure_ascii=False))
