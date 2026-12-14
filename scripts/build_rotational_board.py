# -*- coding: utf-8 -*-
"""step-24 · 回转体重建对照板（真出图 SVG+PNG）"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np, cairosvg
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"design";OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/"scripts"))
from asset_to_mesh_pipeline import rotational_applicability
W,H=1400,1100
INK="#2a2622";CYAN="#4b7c88";SAND="#ded3bf";RED="#b03a2e";GOLD="#a8802f";PAPER="#fffdf8"
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="WenQuanYi Micro Hei, sans-serif">',
   f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
   f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
   f'<text x="50" y="66" font-size="26" fill="{INK}">般若自在燒壺 · 回轉體重建對照板｜等寬 ≠ 回轉對稱</text>',
   f'<text x="50" y="96" font-size="14" fill="{CYAN}">STEP 24 / 06　|　舍利子空相水洗 · 真圓斷面繞 Z 回轉　|　借鑒 suyuan-cad 5% 對稱閘門口徑（獨立實現）</text>',
   f'<line x1="50" y1="112" x2="1350" y2="112" stroke="{SAND}"/>']
def rect(x,y,w,h,tag,title):
    s.append(f'<defs><clipPath id="c{tag}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>')
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<g clip-path="url(#c{tag})"><text x="{x+14}" y="{y+26}" font-size="15" fill="{CYAN}">{title}</text>')
def close():s.append('</g>')
def txt(x,y,t,sz=13,c=INK):
    s.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}">{t}</text>')
def load_obj(txt_):
    V=[];F=[]
    for l in txt_.splitlines():
        if l.startswith('v '):V.append([float(v) for v in l.split()[1:4]])
        elif l.startswith('f '):F.append([int(v.split('//')[0])-1 for v in l.split()[1:4]])
    return np.array(V),np.array(F)
new=load_obj((ROOT/"runs/washer_rotational/mesh.obj").read_text(encoding="utf-8"))
old=load_obj(subprocess.check_output(
  ["git","-c","safe.directory=*","show","HEAD:runs/washer_rotational/mesh.obj"],text=True))
A=rotational_applicability(new[0].reshape(-1,1,3) if False else np.concatenate(
  [np.array([[new[0][a],new[0][b],new[0][c]]]) for a,b,c in new[1]],0))
O=rotational_applicability(np.concatenate([np.array([[old[0][a],old[0][b],old[0][c]]]) for a,b,c in old[1]],0))
def widths(V):
    Q=np.unique(np.round(V,5),axis=0);o=[]
    for d in range(360):
        t=math.radians(d);u=np.array([math.cos(t),math.sin(t),0]);p=Q@u;o.append(p.max()-p.min())
    return np.array(o)
WN,WO=widths(new[0]),widths(old[0])
# 1. 360 方位曲线
rect(40,140,780,400,"1","一 · 360 方位投影寬度（繞 Z 每 1°）")
x0,y0,w,h=90,190,690,300
for gy in [120,140,160,180]:
    yy=y0+h-(gy-110)/(180-110)*h
    s.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+w}" y2="{yy:.1f}" stroke="{SAND}" stroke-dasharray="3 3"/>')
    txt(x0-38,round(yy+4),str(gy),11,GOLD)
for gx in [0,90,180,270,360]:
    xx=x0+gx/360*w
    s.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y0+h}" stroke="{SAND}" stroke-dasharray="3 3"/>')
    txt(round(xx-12),y0+h+20,str(gx)+"°",11,GOLD)
def curve(arr,c,wd=2.0):
    pts=" ".join(f"{x0+i/359*w:.1f},{y0+h-(v-110)/70*h:.1f}" for i,v in enumerate(arr))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{wd}"/>')
curve(WO,RED,1.8);curve(WN,INK,2.2)
txt(x0+30,y0+24,"舊 · 削角方柱（峰值 169.71）",13,RED)
txt(x0+30,y0+46,"新 · 真圓斷面（119.45 ~ 120.00）",13,INK)
txt(x0+30,y0+h-14,"起伏 0.292893 → 0.004604（5% 閘門）",13,CYAN)
close()
# 2. 俯视同心圆（新）
rect(850,140,510,400,"2","二 · 新網格俯視（同心圓，非削角方）")
cx,cy=1105,350;sc=1.9
for rr in [60,56,44,40]:
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{rr*sc:.1f}" fill="none" stroke="{INK}" stroke-width="1"/>')
for k in range(32):
    t=2*math.pi*k/32
    s.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx+60*sc*math.cos(t):.1f}" y2="{cy+60*sc*math.sin(t):.1f}" stroke="{SAND}" stroke-width="0.6"/>')
s.append(f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{RED}"/>')
txt(870,508,"32 段等角圓 · 方位等角比 1.000（舊 6.999）",13,CYAN)
txt(870,530,"同 z 斷面按半徑分簇：16 簇，簇內圓度 0.0",13,INK)
close()
# 3. 轴测线框（新网格边）
rect(40,570,780,330,"3","三 · 新網格軸測線框（讀導出 obj 出圖）")
def iso(P):
    C=np.array([[0.866,-0.866,0],[0.5,0.5,-0.816]])
    return P@C.T
Q=np.unique(np.round(new[0],4),axis=0)
E=set()
for a,b,c in new[1]:
    for u,v in [(a,b),(b,c),(c,a)]:E.add(tuple(sorted((u,v))))
k2i={tuple(np.round(v,4)):i for i,v in enumerate(Q)}
E2={(k2i[tuple(np.round(new[0][u],4))],k2i[tuple(np.round(new[0][v],4))]) for u,v in E}
P=iso(Q);mn=P.min(0);mx=P.max(0);sc=min(680/(mx[0]-mn[0]),250/(mx[1]-mn[1]))*0.86
off=np.array([450,730])-(mn+mx)/2*sc
for u,v in E2:
    p,q=P[u]*sc+off,P[v]*sc+off
    s.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{INK}" stroke-width="0.55" opacity="0.75"/>')
txt(60,875,"4 分件 / 1024 面 / 3072 頂點 —— 與重建前同構，僅輪廓換成真圓",13,CYAN)
close()
# 4. 数值 + 门
rect(850,570,510,330,"4","四 · 判據與誠實邊界")
rows=[("繞軸起伏",f'{O["azimuth_ripple"]:.6f} → {A["azimuth_ripple"]:.6f}'),
 ("方位等角比",f'{O["max_angular_gap_ratio"]:.4f} → {A["max_angular_gap_ratio"]:.4f}'),
 ("斷面圓度",f'{A["symmetry_error"]:.6f}'),
 ("適用性閘門",f'{O["applicable"]} → {A["applicable"]}'),
 ("反算門","23/23 → 26/26（+3 項）"),
 ("重建門","12/12"),
 ("引擎 / 技能","7 / 23（未新增）"),
 ("真源 spec","一行未改")]
y=620
for k,v in rows:
    txt(870,y,k,13,GOLD);txt(1070,y,v,13,INK);y+=30
txt(870,y+6,"借鑒口徑、獨立實現；外部 Apache-2.0 源碼未引入",12,RED)
txt(870,y+28,"32 邊形離散使起伏非嚴格 0；概念級網格、非 B-Rep",12,RED)
txt(870,y+50,"工藝常數 UNSET 未填",12,RED)
close()
s.append(f'<text x="50" y="960" font-size="14" fill="{GOLD}">STEP 24　|　只管回轉體：真圓斷面重建 · 適用性閘門 · 文字層對齊 · 不新增引擎/技能</text>')
s.append(f'<text x="50" y="986" font-size="13" fill="{CYAN}">資料源：runs/washer_rotational/mesh.obj（新）+ HEAD 歷史 obj（對照）· 生成器 scripts/build_rotational_board.py</text>')
s.append('</svg>')
p=OUT/"07_回轉體重建_等寬與對稱.png"
svg="\n".join(s)
(OUT/"07_回轉體重建_等寬與對稱.svg").write_text(svg,encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(),write_to=str(p),output_width=W,output_height=H)
print(json.dumps({"png":str(p),"edges":len(E2),"new_ripple":round(A["azimuth_ripple"],6),"old_ripple":round(O["azimuth_ripple"],6)},ensure_ascii=False))
