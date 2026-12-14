# -*- coding: utf-8 -*-
"""万有灵助 v3.3.0 · 穹顶视角 / 全面全球视角几何真源（复刻侧，零 AI 漂移）

经典投影：方位等距穹顶（azimuthal equidistant / dome master）、等距圆柱全球投影（equirectangular 360×180）
前沿工具：3D 网格方向球面化 + 360 方向投影面积场插值 + 经纬网叠合
诚实：这两张图由已过五门的网格直接计算，是 AI 图生图的**结构参考**，不是工程图纸；UNSET 未填。
复跑：python3 scripts/dome_global_view.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parent.parent
FR=ROOT/"projects/prajna-handle-teapot/model/frontier"; OUT=ROOT/"runs/dome_global";OUT.mkdir(parents=True,exist_ok=True)
fp="/usr/share/fonts/truetype/wqy/wqy-microhei.ttc";F=lambda s:ImageFont.truetype(fp,s)
def jl(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
M=jl("projects/prajna-handle-teapot/model/frontier/viewer_mesh.json")
V=np.asarray(M["v"],float); FS=np.asarray(M["f"],int)
A=jl("projects/prajna-handle-teapot/model/frontier/assumptions.json")
an=jl("projects/prajna-handle-teapot/model/frontier/analysis.json")
center=np.array(an["mass_properties"]["centroid_mm"],float)
D=V-center; D/=np.linalg.norm(D,axis=1)[:,None]
TH=np.arccos(np.clip(D[:,2],-1,1)); PH=np.arctan2(D[:,1],D[:,0])
PHI=jl("runs/fusion/phase_index.json")["projection"]
sd=np.array([p["dir"] for p in PHI]); sa=np.array([p["area"] for p in PHI])
st=np.arccos(np.clip(sd[:,2],-1,1)); sp=np.arctan2(sd[:,1],sd[:,0])

def edges():
    e=np.concatenate([FS[:,[0,1]],FS[:,[1,2]],FS[:,[2,0]]],0);e.sort(1)
    return np.unique(e,axis=0)
E=edges()

# ---------- 1 穹顶 master（上半球方位等距） ----------
SZ=1400; CX=CY=700; R=600
im=Image.new("RGB",(SZ,SZ),"#f6f1e7");d=ImageDraw.Draw(im)
d.ellipse((CX-R,CY-R,CX+R,CY+R),fill="#fffdf8",outline="#a8802f",width=3)
for k in range(1,7):
    r=R*k/6; d.ellipse((CX-r,CY-r,CX+r,CY+r),outline="#ded3bf",width=1)
    d.text((CX+r+4,CY-10),f"{k*15}°",font=F(15),fill="#9a8c72")
for k in range(0,24):
    a=2*math.pi*k/24; x=CX+R*math.cos(a); y=CY+R*math.sin(a)
    d.line((CX,CY,x,y),fill="#ece3d1",width=1)
# 器物边（上半球实线，下半球淡点不混入穹顶）
up=TH<=math.pi/2+1e-6
for a,b in E:
    if not(up[a] and up[b]): continue
    ra=TH[a]/(math.pi/2)*R; rb=TH[b]/(math.pi/2)*R
    pa=(CX+ra*math.cos(PH[a]),CY+ra*math.sin(PH[a])); pb=(CX+rb*math.cos(PH[b]),CY+rb*math.sin(PH[b]))
    if abs(PH[a]-PH[b])>math.pi: continue
    d.line((pa,pb),fill="#4a7c8c",width=1)
# 方位与手性
for lab,ang in [("北 +Y",-math.pi/2),("東 +X（壺嘴）",0),("南 −Y",math.pi/2),("西 −X",math.pi)]:
    x=CX+(R+34)*math.cos(ang);y=CY+(R+34)*math.sin(ang)
    d.text((x-40,y-10),lab,font=F(17),fill="#2a2622")
d.ellipse((CX-5,CY-5,CX+5,CY+5),fill="#9c3a2e")
d.text((CX+10,CY+8),"天頂 Zenith",font=F(16),fill="#9c3a2e")
d.text((40,34),"穹頂視角 · 方位等距球幕 Master",font=F(30),fill="#2a2622")
d.text((40,78),"由 SDF 網格直接投影｜上半球 θ∈[0,90°]｜經緯每 15°｜嘴在 +X 手性可辨",font=F(17),fill="#7a6f5c")
d.text((40,SZ-52),"萬有靈助 v3.3.0 · 復刻側真源（零 AI 漂移）· 非工程圖紙",font=F(16),fill="#a8802f")
im.save(FR/"08_穹頂視角_方位等距.png")

# ---------- 2 全面全球视角：等距圆柱 360×180 + 投影面积场 ----------
W,H=1600,800
gx,gy=np.meshgrid(np.arange(W),np.arange(H))
qt=gy/(H-1)*math.pi; qp=gx/(W-1)*2*math.pi-math.pi
qv=np.stack([np.sin(qt)*np.cos(qp),np.sin(qt)*np.sin(qp),np.cos(qt)],axis=2).reshape(-1,3)
tree=cKDTree(sd);_,idx=tree.query(qv)
field=sa[idx].reshape(H,W)
lo,hi=np.percentile(field,[2,98]); nrm=np.clip((field-lo)/(hi-lo+1e-9),0,1)
# 蓝→米→金 色阶（投影面积场）
c1=np.array([74,124,140]);c2=np.array([246,241,231]);c3=np.array([168,128,47])
col=np.where(nrm[...,None]<0.5,c1+(c2-c1)*(nrm[...,None]*2),c2+(c3-c2)*((nrm[...,None]-0.5)*2))
col=np.clip(col,0,255).astype(np.uint8)
im2=Image.fromarray(col,"RGB");d2=ImageDraw.Draw(im2)
for k in range(0,25):
    x=int(k/24*(W-1)); d2.line((x,0,x,H),fill=(222,211,191),width=1)
for k in range(0,13):
    y=int(k/12*(H-1)); d2.line((0,y,W,y),fill=(222,211,191),width=1)
for a,b in E:
    xa=(PH[a]+math.pi)/(2*math.pi)*(W-1); ya=TH[a]/math.pi*(H-1)
    xb=(PH[b]+math.pi)/(2*math.pi)*(W-1); yb=TH[b]/math.pi*(H-1)
    if abs(xa-xb)>W/2: continue
    d2.line((xa,ya,xb,yb),fill=(42,38,34),width=1)
# 刻度与标注
for k in range(0,25,4):
    x=int(k/24*(W-1)); lab=f"{k*15-180}°"; d2.text((x+4,H-26),lab,font=F(15),fill=(42,38,34))
for k in range(0,13,2):
    y=int(k/12*(H-1)); d2.text((8,y+2),f"θ{k*15}°",font=F(14),fill=(42,38,34))
d2.rectangle((0,0,W,42),fill=(246,241,231))
d2.text((18,9),"全面全球視角 · 等距圓柱全景（360° × 180°）＋ 球面投影面積場",font=F(23),fill=(42,38,34))
d2.text((W-420,14),"萬有靈助 v3.3.0 · 復刻側真源",font=F(16),fill=(168,128,47))
im2.save(FR/"09_全球視角_等距圓柱全景.png")

RPT={"version":"v3.3.0","kind":"几何真源（复刻侧）","projections":{
 "dome_master":{"file":"08_穹頂視角_方位等距.png","formula":"r = θ/(π/2)·R, φ=atan2(dy,dx), 上半球","grid":"经/纬每 15°","edges":int(len(E))},
 "equirect_global":{"file":"09_全球視角_等距圓柱全景.png","formula":"x=(φ+π)/2π·W, y=θ/π·H","coverage":"360°×180° 全球面","area_field":"360 Fibonacci 方向投影面积最近邻插值"},
 "grid_vertices":int(len(V)),"edges":int(len(E)),"center_mm":center.tolist()},
 "form_lock":["profile_type","chamfer","handle_span_half","handle_rise","spout_elev_deg","spout_len","junction_type","spout_topology","handedness"],
 "honesty":"由已过五门的网格直接计算；作 AI 图生图的结构参考；非工程图纸；UNSET 未填"}
(OUT/"geometry_truth.json").write_text(json.dumps(RPT,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"dome":"08_穹頂視角_方位等距.png","global":"09_全球視角_等距圓柱全景.png",
 "edges":len(E),"vertices":len(V),"center":center.round(2).tolist(),
 "area_field_range":[round(float(lo),1),round(float(hi),1)]},ensure_ascii=False,indent=1))
