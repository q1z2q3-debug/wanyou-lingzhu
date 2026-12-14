# -*- coding: utf-8 -*-
"""step-23 迭代成果板：量纲机检 / B 网格拓扑 / 独立复算（真出图）"""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
import numpy as np, cairosvg
OUT=ROOT/"design"
W,H=G.W,G.H
INK,CYAN,SAND,RED,GOLD=G.INK,G.CYAN,G.SAND,G.RED,G.GOLD
DIM=json.loads((OUT/"dimension_registry.json").read_text(encoding="utf-8"))
BM=json.loads((OUT/"B_mesh/B_mesh_report.json").read_text(encoding="utf-8"))
# 从 obj 独立读网格（第三路径：导出文件 → 图）
vs=[];fs=[]
for l in (OUT/"B_mesh/B_wedge_spout.obj").read_text(encoding="utf-8").splitlines():
    if l.startswith("v "):vs.append([float(x) for x in l.split()[1:4]])
    elif l.startswith("f "):fs.append([int(x)-1 for x in l.split()[1:4]])
V=np.array(vs);F=np.array(fs)
E=set()
for f in F:
    for a,b in [(f[0],f[1]),(f[1],f[2]),(f[2],f[0])]:E.add(tuple(sorted((a,b))))
def head(t,s):return G.head(t,s)
def poly(q,c=INK,w=1.0,dash=None):return G.poly(q,c,w,dash)
def label(x,y,t,size=14,c=INK):return G.label(x,y,t,size,c)
def fit(x,y,w,h,C,pts,pad=26):
    q=G.proj(np.asarray(pts,float),C,1.0,(0,0),True)
    x0,x1=float(q[:,0].min()),float(q[:,0].max());y0,y1=float(q[:,1].min()),float(q[:,1].max())
    sc=min((w-2*pad)/max(x1-x0,1e-6),(h-2*pad)/max(y1-y0,1e-6))
    return sc,(x+w/2-sc*(x0+x1)/2,y+h/2-sc*(y0+y1)/2)
def box(x,y,w,h,title,tag):
    return [f'<defs><clipPath id="d{tag}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>',
      f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fffdf8" stroke="{SAND}" stroke-width="1"/>',
      f'<g clip-path="url(#d{tag})">',label(x+14,y+25,title,15,CYAN)]
def dr(buf,L,C,sc,off,c=INK,w=0.7):
    for q in L:buf.append(poly(G.proj(np.asarray(q,float),C,sc,off,True),c,w))
EDGES=[[V[a],V[b]] for a,b in E]

s=head("般若自在燒壺 · 迭代成果板｜量綱機檢 · B 網格 · 獨立複算",
 "STEP 23 / 06　|　自評差項的落地：同名異物可機檢 · 點列升級封閉網格 · 第二路徑複算　|　UNSET 未填")

# 左：量纲机检
s+=box(40,140,620,420,"一 · 量綱機檢（補自審盲區）","1")
y=180
for t_,c,sz in [("同名異物 collision",GOLD,16),("0.221 承載 3 種量綱",RED,15)]:
    s.append(label(60,y,t_,sz,c));y+=28
for k in ["projection_px_ratio 投影像素跨度比","protrude_ratio 正視凸出比","body_half_axis_ratio 本體半軸比"]:
    s.append(label(72,y,"· "+k,13,INK));y+=24
y+=10
for t_,c,sz in [(f'全庫掃描 0.221：{DIM["checks"]["scan_files_with_0221"]} 檔案',INK,14),
 (f'未標註量綱：{len(DIM["checks"]["untagged_files"])} 檔案',CYAN,14),
 ("規則：kind + source + measure 三元組",GOLD,13),
 ("禁止靜默混用 / 取平均 / 抄寫不標",RED,13),
 ("異名同量 alias 抄寫鏈已登記",INK,13)]:
    s.append(label(60,y,t_,sz,c));y+=26
s.append('</g>')

# 右上：B 网格三视
for x,y,w,h,title,tag,C in [(700,140,310,200,"B 網格 · 正視","2",G.VIEWS["front"]),
 (1020,140,310,200,"B 網格 · 俯視","3",G.VIEWS["top"]),
 (700,360,310,200,"B 網格 · 軸測","4",G.VIEWS["iso"]),
 (1020,360,310,200,"B 網格 · 側視","5",G.VIEWS["side"])]:
    s+=box(x,y,w,h,title,tag);sc,off=fit(x,y,w,h,C,V,22)
    dr(s,EDGES,C,sc,off,INK,0.8)
    s.append('</g>')

# 右中：拓扑
s+=box(700,580,620,180,"二 · B 分支網格拓樸（點列 → 真面片）","6")
T=BM["topology"]
s.append(label(716,620,f'V {T["V"]} / E {T["E"]} / F {T["F"]} · χ={T["chi"]}（genus 0）',15,GOLD))
s.append(label(716,648,f'邊界邊 {T["boundary_edges"]} · 非流形邊 {T["nonmanifold_edges"]} · watertight={T["watertight"]}',14,CYAN))
s.append(label(716,676,"obj / stl / glb 三格式；未抽殼、未加壁厚、未跑 SDF",13,INK))
s.append(label(716,702,"獨立讀取 obj 出圖（第三路徑：導出檔 → 圖證）",13,RED))
s.append('</g>')

# 左下：独立复算
s+=box(40,590,620,330,"三 · 獨立複算對照（弱化自產自銷）","7")
R=BM["independent_recompute"]
y=628
for t_,c,sz in [("路徑：curve_points_B.csv → 網格頂點 → 反算",GOLD,14),
 (f'上/下緣 {R["top_edge_deg"]} / {R["bottom_edge_deg"]}°　軸 {R["axis_deg"]}°',INK,14),
 (f'對 perfect_design：{R["compare"]["top"]}/{R["compare"]["bot"]}°　逐位吻合',CYAN,13),
 (f'俯視跨度 {R["span_root"]}→{R["span_tip"]}　比 {R["top_view_span_ratio"]}',INK,14),
 (f'對 perfect_design：{R["compare"]["conv"]}　精確命中',CYAN,13),
 ("",INK,12),("自產自銷仍在：非外部真值驗證",RED,14),
 ("無實測 / 無真人評審 / UNSET 未填",RED,13),
 ("『優秀』已同步；此板為『差』項的迭代",GOLD,13)]:
    if t_:s.append(label(56,y,t_,sz,c))
    y+=26
s.append('</g>')

s.append(label(716,736,"四窗口為壺嘴部件單獨投影；整壺側視嘴消失由 Z1-19 約束",12,GOLD))
s.append('</g>')
s+=G.tail("STEP 23　|　量綱機檢 · B 網格 · 獨立複算 · 概念級非工程圖紙")
p=OUT/"06_迭代成果_量綱與B網格.svg";p.write_text("\n".join(s),encoding="utf-8")
cairosvg.svg2png(bytestring="\n".join(s).encode("utf-8"),write_to=str(p.with_suffix(".png")),output_width=W,output_height=H)
print(json.dumps({"svg":str(p),"png":str(p.with_suffix(".png")),"edges_drawn":len(EDGES)},ensure_ascii=False))
