# -*- coding: utf-8 -*-
"""step-23 · B 楔形分支从「104 行点列」升级为真封闭网格 + 独立复算路径
针对自评 C+：B 分支此前只到 curve_points_B.csv 点列、无面片、无拓扑自检；
且所有读数都由同一套生成函数派生（自产自销）。本脚本：
  数据源只用 design/curve_points_B.csv（导出数据），不调用 design_step22 / prajna_3d_views 的几何函数；
  由 8 断面 × 4 角点构造侧面 quad + 两端封口 → obj / stl / glb 三格式；
  跑 Euler / 边界边 / 非流形边自检；再从网格顶点独立反算上下缘角、俯视收敛、凸出，
  与 design/perfect_design.json 对照（第二条路径，弱化同源自证）。
复跑：python3 scripts/spout_form_B_mesh.py
"""
import base64, csv, json, math, struct, sys
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"design/B_mesh";OUT.mkdir(parents=True,exist_ok=True)
import numpy as np

# ---------- 1. 只读导出点列（独立数据源） ----------
rows=list(csv.DictReader(open(ROOT/"design/curve_points_B.csv",encoding="utf-8")))
secs=defaultdict(list)
for r in rows:
    if r["group"]=="B_wedge_section":secs[r["curve"]].append([float(r["x"]),float(r["y"]),float(r["z"])])
names=sorted(secs);S=[np.array(secs[n],float) for n in names]
N=len(S);M=len(S[0])
assert N==8 and M==4,(N,M)  # 实测：radial_sections=7 → 8 断面 × 4 角点

# ---------- 2. 构面：相邻断面同索引 quad → tri，两端封口 ----------
V=np.vstack(S);F=[]
for k in range(N-1):
    for j in range(M):
        a=k*M+j;b=k*M+(j+1)%M;c=(k+1)*M+(j+1)%M;d=(k+1)*M+j
        F.append([a,b,c]);F.append([a,c,d])
# 根部封口（反转）、口部封口
F.append([0,2,1]);F.append([0,3,2])
o=(N-1)*M
F.append([o,o+1,o+2]);F.append([o,o+2,o+3])
F=np.array(F,int)
# 拓扑自检：有向边配对
edges=defaultdict(int)
for f in F:
    for a,b in [(f[0],f[1]),(f[1],f[2]),(f[2],f[0])]:edges[(a,b)]+=1
boundary=sum(1 for (a,b),n in edges.items() if (b,a) not in edges)
nonmanifold=sum(1 for n in edges.values() if n>1)
E=len({tuple(sorted(e)) for e in edges})  # 无向边：有向 key 去重（前版误用 3F 当 E）
chi=len(V)-E+len(F)
TOPO={"V":int(len(V)),"E":E,"F":int(len(F)),"chi":int(chi),
 "boundary_edges":int(boundary),"nonmanifold_edges":int(nonmanifold),
 "watertight":boundary==0 and nonmanifold==0 and chi==2,
 "note":"沿导出点列构造，未做抽壳/壁厚/工程公差；概念级封闭网格，非工程壳体"}

# ---------- 3. 独立反算（第二路径，不调用几何生成函数） ----------
def ztop(sec):return float(sec[:,2].max())
def zbot(sec):return float(sec[:,2].min())
def xc(sec):return float(np.mean(sec[:,0]))
xs=[xc(s) for s in S];tp=[ztop(s) for s in S];bt=[zbot(s) for s in S]
ta=math.degrees(math.atan2(tp[-1]-tp[0],xs[-1]-xs[0]))
ba=math.degrees(math.atan2(bt[-1]-bt[0],xs[-1]-xs[0]))
# 俯视投影 y 跨度收敛（真源口径：墨线跨度比）
y0=S[0][:,1].max()-S[0][:,1].min();y1=S[-1][:,1].max()-S[-1][:,1].min()
conv=float(y1/y0)
PD=json.loads((ROOT/"design/perfect_design.json").read_text(encoding="utf-8"))
body_half_w=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))["body_half_w"]
# 凸出：口部最外 x - 身最外 x（身最外用根部断面 x 作第二路径基准）
prot=float((S[-1][:,0].max()-S[0][:,0].min())/(2*body_half_w))  # 口径登记：与 step-17 正视口径不同，见独立说明
REC={"top_edge_deg":round(ta,3),"bottom_edge_deg":round(ba,3),"axis_deg":round((ta+ba)/2,3),
 "top_view_span_ratio":round(conv,4),"span_root":round(float(y0),4),"span_tip":round(float(y1),4),
 "protrude_approx":round(prot,4),
 "compare":{"top":round(PD["forms"]["B"]["top_edge_deg"],3),"bot":round(PD["forms"]["B"]["bottom_edge_deg"],3),
   "conv":round(PD["forms"]["B"]["top_view_converge"],4)},
 "path":"独立路径：curve_points_B.csv → 网格顶点 → 数值反算；未调用 design_step22/prajna_3d_views 几何函数",
 "honesty":"凸出 approx 为「口部 x - 根部 x」口径，与 step-17 正视凸出/身宽不同量纲，仅作形状量级参照，不冒充 0.221"}

# ---------- 4. 三格式导出 ----------
with open(OUT/"B_wedge_spout.obj","w",encoding="utf-8") as f:
    f.write("# step-23 B wedge spout · 概念级封闭网格（由 curve_points_B.csv 导出点列构造）\n")
    for p in V:f.write(f"v {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
    for t in F:f.write(f"f {t[0]+1} {t[1]+1} {t[2]+1}\n")
with open(OUT/"B_wedge_spout.stl","w",encoding="utf-8") as f:
    f.write("solid B_wedge_spout\n")
    for t in F:
        a,b,c=V[t];n=np.cross(b-a,c-a);ln=np.linalg.norm(n);n=n/ln if ln else n
        f.write(f"facet normal {n[0]:.6f} {n[1]:.6f} {n[2]:.6f}\n outer loop\n")
        for p in (a,b,c):f.write(f"vertex {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
        f.write("endloop\nendfacet\n")
    f.write("endsolid B_wedge_spout\n")
# 最小 glb：glTF 2.0 + 内嵌 bin（POSITION float32 + indices uint16）
pos=V.astype("<f4").tobytes();idx=F.astype("<u2").tobytes();bin_=pos+idx
pad=(-len(bin_))%4;bin_+=b"\x00"*pad
gltf={"asset":{"version":"2.0","generator":"step-23"},
 "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],
 "meshes":[{"primitives":[{"attributes":{"POSITION":0},"indices":1,"mode":4}]}],
 "buffers":[{"byteLength":len(bin_)}],
 "bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(pos),"target":34962},
                {"buffer":0,"byteOffset":len(pos),"byteLength":len(idx),"target":34963}],
 "accessors":[{"bufferView":0,"componentType":5126,"count":len(V),"type":"VEC3",
               "min":V.min(0).tolist(),"max":V.max(0).tolist()},
              {"bufferView":1,"componentType":5123,"count":len(F)*3,"type":"SCALAR"}]}
js=json.dumps(gltf,separators=(",",":")).encode("utf-8");js+=b" "*((-len(js))%4)
total=12+8+len(js)+8+len(bin_)
glb=struct.pack("<III",0x46546C67,2,total)+struct.pack("<II",len(js),0x4E4F534A)+js+struct.pack("<II",len(bin_),0x004E4942)+bin_
(OUT/"B_wedge_spout.glb").write_bytes(glb)

R={"version":"step-23","name":"B 楔形分支封闭网格 + 独立复算","source":"design/curve_points_B.csv",
 "topology":TOPO,"independent_recompute":REC,
 "formats":["B_wedge_spout.obj","B_wedge_spout.stl","B_wedge_spout.glb"],
 "honesty":"概念级封闭网格（genus 0），未抽壳/未加壁厚/未跑 SDF；UNSET 未填；"
   "独立路径弱化同源自证，但仍非外部真值验证（无实测/无真人评审）"}
(OUT/"B_mesh_report.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"topology":TOPO,"recompute":REC,"glb_bytes":len(glb)},ensure_ascii=False,indent=2))
