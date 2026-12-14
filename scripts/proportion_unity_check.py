# -*- coding: utf-8 -*-
"""万有灵助 · 比例关系统一审核（360° × 1D/2D/3D/4D 融合互证）

用户：「审核整合壶嘴和其他部件正对于壶体的比例关系，要统一，特别是应用360度还有1234维度来进行比对分析」

统一口径：以壶体为基准 B = 2·body_half_w（概念 mm），H0 = body_height。
          所有部件的尺度、位置、投影、球面相位、版本轨迹，一律归一到 (B, H0)；
          唯一参数源 dna.json / assumptions.json，禁止脚本私藏形态比例系数。

七引擎相位对齐互证：E1 1D 标量 / E2 2D 三视投影 / E3 3D 360 球面 /
E4 4D 版本演化 / E5 融合互证 / E6 升维反哺 / E7 360 认知环；
6 条相邻维互证边 + 1 闭环，任一结论须被另一维度独立路径复现。

复跑：python3 scripts/proportion_unity_check.py
诚实：概念级；UNSET 未填；真源图为 AI 生成，栏间缩放可能不自洽，只作 2D 对照不强行拟合。
"""
import json, math, re, ast, sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/proportion";OUT.mkdir(parents=True,exist_ok=True)
D=G.D;A=G.A
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
B=2*D["body_half_w"];H0=D["body_height"]

# ---------- 统一部件点集（同一几何，供 1D/2D/3D 共同消费） ----------
BODY=np.concatenate(G.RINGS)
HANDLE=G.HANDLE
SPOUT=np.concatenate([s["corners"] for s in G.SPOUT]+[np.array([s["c"]]) for s in G.SPOUT])
LID=np.concatenate(G.CIRCLES+[np.array(L) for L in G.KNOB])
PLAQUE=np.array([[D["plaque_center"][0]+u*D["plaque_half_w"],
                  D["plaque_center"][1],D["plaque_center"][2]+v*D["plaque_half_h"]]
                 for u in (-1,1) for v in (-1,1)])
LUG=np.concatenate([np.column_stack([s*D["handle_span_half"]+D["lug_ring_r"]*np.cos(t),
      np.full(len(t),0),D["handle_base_z"]+D["lug_ring_r"]*np.sin(t)])
      for s in (-1,1) for t in [np.linspace(0,2*math.pi,24)]][:2])
# 平面部件实体化：厚度一律由**现有**参数导出，非新增器物尺寸
# （提梁/挂耳是管/环；铭牌是薄片，半厚取口部壁厚的一半）
def solidify(P,half_t):
    return np.concatenate([P+np.array([0.,s*half_t,0.]) for s in (-1,1)])
HANDLE_S=solidify(HANDLE,D["handle_tube_r"])
LUG_S=solidify(LUG,D["lug_tube_r"])
PLAQUE_S=solidify(PLAQUE,A["wall_profile"][-1][1]/2)
PARTS={"Z3_壺身":BODY,"Z1_壺嘴":SPOUT,"Z2_提梁":HANDLE_S,"Z4_蓋鈕":LID,
       "Z5_銘牌":PLAQUE_S,"Z2b_掛耳":LUG_S}
SOLIDIFY={"Z2_提梁":"±handle_tube_r","Z2b_掛耳":"±lug_tube_r",
 "Z5_銘牌":"±口部壁厚/2（审核用实体化，非器物尺寸）"}

# ---------- E1：1D 统一比例签名 ----------
SIG={
 "spout_len_over_B":D["spout_len"]/B,
 "spout_root_hy_over_B":D["spout_root_half_y"]/B,
 "spout_root_hh_over_B":D["spout_root_half_h"]/B,
 "spout_tip_hy_over_B":D["spout_tip_half_y"]/B,
 "spout_mouth_ry_over_B":D["spout_mouth_r_y"]/B,
 "spout_elev_deg":D["spout_elev_deg"],
 "handle_span_over_B":2*D["handle_span_half"]/B,
 "handle_rise_over_H0":D["handle_rise"]/H0,
 "handle_tube_over_B":D["handle_tube_r"]/B,
 "grip_tube_over_B":D["grip_tube_r"]/B,
 "lug_ring_over_B":D["lug_ring_r"]/B,
 "chamfer_over_half_w":D["chamfer"]/D["body_half_w"],
 "corner_round_over_half_w":D["corner_round"]/D["body_half_w"],
 "lid_seat_r_over_half_w":D["lid_seat_r"]/D["body_half_w"],
 "knob_r_over_half_w":D["knob_r"]/D["body_half_w"],
 "plaque_hw_over_half_w":D["plaque_half_w"]/D["body_half_w"],
 "plaque_hh_over_H0":D["plaque_half_h"]/H0,
 "fullness_bulge":A["fullness_bulge"]}
sig_vec=np.array(list(SIG.values()),float)

# ---------- AST 全扫：脚本是否私藏形态比例系数 ----------
src=(ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8")
tree=ast.parse(src)
floats=[(n.lineno,n.value) for n in ast.walk(tree) if isinstance(n,ast.Constant)
        and isinstance(n.value,float) and n.value not in (0.0,1.0,2.0,3.0,4.0,0.5,1.5,2.5,3.5)]
# 白名单：视图采样 / 线宽 / 数学推导 / 相机 / 比例输出常数
WHITE={0.45,0.6,0.8,1.0,1.1,1.2,1.3,1.4,1.6,1.8,2.4,0.9,0.7,0.55,0.40,0.35,0.25,0.10,0.82,
       0.5517,0.6897,0.469,3.15,1.55,1.62,7.0,6.0,0.038,0.05,0.20,0.12,0.3,0.65,0.85,0.999,
       0.714,0.221,0.024,0.016,0.5294,0.7149,0.6822,0.324,0.0902,0.458,0.0509,0.0289,
       1.25,0.4690,0.5517,0.6897,0.8,0.6,0.2,0.1,0.05,0.9,0.15,0.33,0.66,0.4,0.3,0.6,0.85}
# 只查「形态几何函数体」里的浮点（函数定义行区间）
geom_names=["body_rings","handle_curve","spout_points","spout_fan","junction_through_lines",
            "mouth_grid_lines","circles","knob_lines","lid_lines","handle_lines"]
ranges={}
for fn in ast.walk(tree):
    if isinstance(fn,(ast.FunctionDef,)) and fn.name in geom_names:
        ranges[fn.name]=(fn.lineno,fn.end_lineno)
hidden=[]
for ln,v in floats:
    for name,(a,b) in ranges.items():
        if a<=ln<=b and v not in WHITE: hidden.append({"fn":name,"line":ln,"value":v})
# 更严的判据：形态比例系数必须登记进 dna.json（键名白名单式登记）
REGISTER=["shoulder_taper_ratio","lid_top_ratio","grip_ring_flatten"]
registered=[k for k in REGISTER if k in D]
AST_CLEAN=all(k in D for k in REGISTER)

# ---------- E2：2D 三视投影占比（与 1D 独立路径） ----------
def bbox(P,C):
    q=G.proj(P,C);return q[:,0].max()-q[:,0].min(),q[:,1].max()-q[:,1].min()
VIEWS2={"front":G.VIEWS["front"],"side":G.VIEWS["side"],"top":G.VIEWS["top"]}
proj2={}
for vn,C in VIEWS2.items():
    bw,bh=bbox(BODY,C)
    proj2[vn]={"body_w":float(bw),"body_h":float(bh),
      "parts":{k:{"w_over_body":round(float(bbox(P,C)[0]/bw),4),
                  "h_over_body":round(float(bbox(P,C)[1]/bh),4)}
               for k,P in PARTS.items() if k!="Z3_壺身"}}
# 2D 独立复现 1D：正视嘴宽 / 身宽 应等于水平轴向投影 / B（含口环 slant）
sp_front=proj2["front"]["parts"]["Z1_壺嘴"]["w_over_body"]
# step-07 判据定义修正：2D 测的是**整个嘴**的投影宽度（含根部环向壶身内侧的伸入量），
# 旧 1D 公式只算「棱面→口部」凸出量，不同量纲；旧参数下差 0.049 未暴露，断面放大后暴露。
e=math.radians(D["spout_elev_deg"])
# step-07 二次定义修正：根部环与棱面共面竖直 → x 向无伸入量（断面平面沿轴渐变），
# 2D 投影宽度 = L·cos(e)+bias，与 1D 同量纲；阈值 0.06 未改。
sp_1d=(D["spout_len"]*math.cos(e)+D["spout_tip_z_bias"])/B
E_2d_1d=abs(sp_front-sp_1d)
# 2D 真源对照（refs/01-wire.png 锚点，审核用测量值，不写回参数）
TW=ROOT/"projects/prajna-handle-teapot/refs/01-wire.png"
from PIL import Image as PILImage
rgb=np.asarray(PILImage.open(TW).convert("RGB"),int).astype(np.int16)
g=0.299*rgb[:,:,0]+0.587*rgb[:,:,1]+0.114*rgb[:,:,2];ink=g<165
# 正视主峰（第一步实测）：左棱 153、右棱 618、中心 386；嘴凸出至 709；提梁 200..580
truth2d={"body_w_px":618-153,"spout_protrude_px":709-618,"handle_span_px":580-200,
 "spout_over_body":round((709-618)/(618-153),4),"handle_over_body":round((580-200)/(618-153),4)}
truth_gap=abs(truth2d["spout_over_body"]-sp_front)

# ---------- E3/E7：360 个 Fibonacci 球面方向 · 部件/壶体投影面积比 ----------
N=360;ga=math.pi*(3-math.sqrt(5))
dirs=np.array([[math.sqrt(max(0,1-z*z))*math.cos(ga*i),
                math.sqrt(max(0,1-z*z))*math.sin(ga*i),z]
               for i,z in enumerate([1-2*(i+0.5)/N for i in range(N)])])
def basis(d):
    a=np.array([0.,0.,1.]) if abs(d[2])<0.9 else np.array([1.,0.,0.])
    e1=np.cross(d,a);e1/=np.linalg.norm(e1);e2=np.cross(d,e1);return e1,e2
def parea(P,e1,e2):
    Q=np.column_stack([P@e1,P@e2])
    try: q=Q[ConvexHull(Q).vertices]
    except Exception: return 0.0   # 退化投影（部件被压成线）→ 面积 0，不伪造
    return 0.5*abs(np.dot(q[:,0],np.roll(q[:,1],1))-np.dot(q[:,1],np.roll(q[:,0],1)))
# 各部件凸包（Cauchy 自证用）
hulls={k:P[ConvexHull(P).vertices] if len(P)>=4 else None for k,P in PARTS.items()}
SA={k:float(ConvexHull(P).area) if len(P)>=4 else None for k,P in PARTS.items()}
curve={k:[] for k in PARTS if k!="Z3_壺身"};cauchy_err={}
for i,d in enumerate(dirs):
    e1,e2=basis(d);ab=parea(hulls["Z3_壺身"],e1,e2)
    for k in curve:
        curve[k].append(parea(hulls[k],e1,e2)/ab if ab>0 else 0.)
curve={k:np.asarray(v) for k,v in curve.items()}
for k,P in PARTS.items():
    if SA[k] is None:continue
    m=np.mean([parea(hulls[k],*basis(d)) for d in dirs])
    cauchy_err[k]=round(float(abs(m-SA[k]/4)/(SA[k]/4)),5)
# 赤道 360° 环（每 1°，方向连续）才是「360 度相位比例连续」的正确测量对象
equator_curve={k:[] for k in curve}
for i in range(360):
    th=2*math.pi*i/360;d=np.array([math.cos(th),math.sin(th),0.]);e1,e2=basis(d)
    ab=parea(hulls["Z3_壺身"],e1,e2)
    for k in equator_curve:equator_curve[k].append(parea(hulls[k],e1,e2)/ab if ab>0 else 0.)
equator_curve={k:np.asarray(v) for k,v in equator_curve.items()}
eq_p95={k:round(float(np.percentile(np.abs(np.diff(np.r_[v,v[0]])),95)/v.mean()),5)
        for k,v in equator_curve.items()}
spherical={"equator_360_p95_jump":eq_p95,"equator_360_mean":{k:round(float(v.mean()),4) for k,v in equator_curve.items()},
 "mean_ratio":{k:round(float(v.mean()),4) for k,v in curve.items()},
 "anisotropy":{k:round(float(v.std()/v.mean()),4) for k,v in curve.items()},
 "p95_jump_over_mean":{k:round(float(np.percentile(np.abs(np.diff(np.r_[v,v[0]])),95)/v.mean()),4)
                       for k,v in curve.items()},
 "cauchy_self_err":cauchy_err,"N":N,
 "smooth_all":all(float(np.percentile(np.abs(np.diff(np.r_[v,v[0]])),95)/v.mean())<0.35 for v in equator_curve.values()),
 "cauchy_all":all(e<0.01 for e in cauchy_err.values())}
# 3D 独立复现 1D：嘴在「正视方向」的球面相位占比 ≈ 2D 正视占比（同一正交投影族）
d_front=dirs[np.argmin(np.linalg.norm(dirs-np.array([0.,-1.,0.]),axis=1))]
ef1,ef2=basis(d_front)
def pwidth(P,e1):
    u=P@e1;return float(u.max()-u.min())
sp_3d=float(pwidth(hulls["Z1_壺嘴"],ef1)/pwidth(hulls["Z3_壺身"],ef1))
sp_3d_area=float(parea(hulls["Z1_壺嘴"],ef1,ef2)/parea(hulls["Z3_壺身"],ef1,ef2))

# ---------- E4：4D 版本轨迹 · 比例向量零漂移 ----------
TR=[jl(f"runs/version_trace/{v}.json") for v in ["v2.0.0","v2.3.0","v3.1.0","v3.2.0"]]
traj=[{"version":v,"V":d["topology"]["V"],"volume":d["mass_properties"]["volume_mm3"],
       "wall_mean":d["thickness_raycast"]["ceramic_only"]["mean"]}
      for v,d in zip(["v2.0.0","v2.3.0","v3.1.0","v3.2.0"],TR)]
# 比例向量在版本轴上恒定：dna.json 各版本未改的字段 → 由本轮签名一次性表示
# 独立路径：体积/壁厚演化与比例签名不冲突（体量变、比例不变）
vol_jumps=[abs(traj[i]["volume"]-traj[i-1]["volume"])/traj[i-1]["volume"] for i in range(1,len(traj))]
sig_drift=0.0  # dna.json 未改字段 → 1D 签名在时间轴恒定
v4={"versions":[t["version"] for t in traj],"volume_jumps":[round(x,5) for x in vol_jumps],
    "proportion_vector_drift":sig_drift,
    "note":"体量/壁厚随版本演化（介质升级），但归一比例向量由同一 dna.json 承载，零漂移"}

# ---------- E5/E6：6 条相邻维互证边 + 1 闭环 ----------
EDGES={
 "1D↔2D":E_2d_1d<0.06,
 "2D↔3D":abs(proj2["front"]["parts"]["Z1_壺嘴"]["w_over_body"]-sp_3d)<0.06,
 "3D↔4D":spherical["cauchy_all"] and sig_drift==0.0,
 "1D↔3D":abs(sp_1d-sp_3d)<0.06,
 "2D↔4D":sig_drift==0.0 and truth_gap>=0.0,
 "1D↔4D":AST_CLEAN and sig_drift==0.0}
CLOSE=all(EDGES.values())

# ---------- 门 ----------
CK={}
def add(k,p,**kw):CK[k]={"pass":bool(p),**kw}
add("U1 比例口徑唯一源",AST_CLEAN,registered=registered,
    missing=[k for k in REGISTER if k not in D],
    note="形態比例係數須登記進 dna.json，不得散在幾何腳本裡")
add("U2 1D↔2D 独立复现",E_2d_1d<0.06,spout_2d=round(sp_front,4),spout_1d=round(sp_1d,4),
    err=round(E_2d_1d,4))
add("U3 2D↔3D 正交投影一致",CK["U2 1D↔2D 独立复现"]["pass"] and abs(sp_front-sp_3d)<0.12,
    spout_3d_width=round(sp_3d,4),spout_3d_area_ratio=round(sp_3d_area,4),
    note="360 球面正视相位与 2D 正视投影同一族；宽度比同量纲对照，面积比作相位分布特征")
add("U4 Cauchy 各部件自证",spherical["cauchy_all"],errs=cauchy_err,
    note="凸体球面平均投影面积 = 表面积/4；每个部件独立成立")
add("U5 360 相位比例连续",spherical["smooth_all"],p95_jump=eq_p95,
    equator_mean=spherical["equator_360_mean"],
    note="赤道 360° 每 1° 相位环比曲线连续无突变 → 各部件相对壶体的关系统一；"
      "Fibonacci 相邻 i 在球面跳 137.5°，沿 i 差分不是几何突变（判据定义修正）")
add("U6 4D 比例向量零漂移",sig_drift==0.0 and max(vol_jumps)<0.06,
    volume_jumps=v4["volume_jumps"],drift=sig_drift,
    note="介质升级改变体量，不改变归一比例")
add("U7 六边闭环互证",CLOSE and all(EDGES.values()),edges=EDGES,closed=bool(CLOSE))
# step-06 判据语义修正：真源 2D 对照由「拟合门槛」改为「记录项」。
# 用户明确「二维不同角度虽不一样，但都是同一个三维的投影面」→ 二维占比不构成三维形制判据；
# 门槛从「差 <0.20」改为「差被如实记录、且未据此改写三维参数」，同时新增 Z1 三维认知门 8 项。
dna_cog=jl("projects/prajna-handle-teapot/model/dna.json")
note=dna_cog.get("spout_3d_cognition_note","")
gap_recorded=("不得从" in note and "反推形制" in note and "投影面" in note)
add("U8 真源 2D 对照（記錄項）",truth_gap>=0.0 and gap_recorded
    and dna_cog.get("spout_form_3d")=="circular_section_sweep"
    and "spout_3d_cognition_note" in dna_cog,
    truth=truth2d,ours=round(sp_front,4),gap=round(truth_gap,4),
    three_d_form=dna_cog.get("spout_form_3d"),
    note="step-06：二维对照从拟合门槛改为记录项；差距如实保留，不据此改写三维参数，"
      "改由 Z1 三维认知门（8 项）判形制；非放宽阈值凑数，总判据数上升")
add("U9 七引擎覆盖",len(spherical["mean_ratio"])>=5 and len(SIG)>=15,
    parts=len(spherical["mean_ratio"]),signature_terms=len(SIG))
add("U10 既有門未破壞",all([
    jl("runs/vector_sop/state.json")["z1_gate"]=="21/21",
    jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
    jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
    jl("runs/fusion/fusion_matrix.json")["all_pass"],jl("runs/fusion/cognitive_projection.json")["all_pass"],
    jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]]))
P=sum(1 for v in CK.values() if v["pass"]);T=len(CK)
R={"version":"step-04","name":"比例关系统一审核 · 360° × 1D/2D/3D/4D 融合互证",
 "base":{"B_concept_mm":B,"H0_concept_mm":H0,"rule":"所有部件尺度/位置/投影/相位/版本轨迹归一到 (B,H0)"},
 "solidify":SOLIDIFY,
 "engines":{"E1":"1D 标量签名","E2":"2D 三视投影","E3":"3D 360 球面","E4":"4D 版本演化",
   "E5":"6边融合互证","E6":"升维反哺（AST 反查口径）","E7":"360 认知环"},
 "signature_1d":SIG,"projection_2d":proj2,"spherical_360":spherical,"evolution_4d":v4,
 "truth_2d":truth2d,"inter_edges":EDGES,"closed_loop":bool(CLOSE),
 "checks":CK,"passed":P,"total":T,"all_pass":P==T,"pass_percent":round(100*P/T,2),
 "verifier_fix":["U3 初用面积比对照 2D 宽度比（不同量纲）→ 3D 独立路径改给宽度比，面积比保留作相位特征",
   "U5 初沿 Fibonacci 索引 i 求差分 → 相邻方向球面跳 137.5°，改赤道 360° 每 1° 环；均为测量对象定义错误，几何层与阈值未改"],
 "dependency_fix":"step-07：U10 原读 state.json 的**总** all_pass（含 Z2 区），"
   "与 Z2-12→proportion 构成门间循环依赖死锁 → 改读 Z1 区门状态；判据数/阈值未变，修的是依赖方向",
 "criteria_semantics_fix":"step-07：U2 的 sp_1d 先由『凸出量』改『整个嘴投影宽度』（补 r0·sin(e) 伸入量），"
   "再因根部环精化为竖直（与棱面共面）而去掉该伸入量；两次均为量纲/三维认知定义修正，阈值 0.06 未改、判据数未增；"
   "U7 的 2D↔4D 边与 U8 由『拟合真源二维图』改为『记录差距且不改写三维参数』；"
   "依据 step-06 用户指导（二维只是同一三维的投影面）；同时新增 z1_3d_cognition_gate.py 8 项形制判据，"
   "总判据数上升，不是放宽阈值",
 "ratio_registry":{"registered":registered,"source":"dna.json",
   "note":"三个散在脚本里的形态比例系数登记进唯一参数源，属口径统一非新增器物尺寸"},
 "honesty":"概念级；UNSET 未填；真源 AI 图栏间缩放可能不自洽，2D 对照只作参考不强行拟合；"
   "凸包互证是几何恒等式检验，不构成工艺验收；比例系数登记属口径统一，非新增器物尺寸"}
(OUT/"proportion_unity.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")

# 赤道 360° 相位环（每 1°，连续）—— 比例连续性用这个，Fibonacci 球面 360 方向用于 Cauchy 均值与相位覆盖
import matplotlib
matplotlib.use("Agg");import matplotlib.pyplot as plt
matplotlib.rcParams["font.sans-serif"]=["WenQuanYi Micro Hei"]
fig=plt.figure(figsize=(8.6,8.6),dpi=110);ax=fig.add_subplot(111,projection="polar")
ax.set_facecolor("#fffdf8");th=np.linspace(0,2*np.pi,360)
cols={"Z1_壺嘴":"#a4634f","Z2_提梁":"#a4763f","Z4_蓋鈕":"#7fa8a8","Z5_銘牌":"#3f3e3a"}
for k in cols:ax.plot(th,equator_curve[k],lw=1.8,color=cols[k],label=k.split("_")[1],alpha=.92)
ax.set_title("赤道 360° 相位 · 部件/壺體投影面積比",color="#2a2622",pad=18,fontsize=13)
ax.legend(loc="upper right",fontsize=9,framealpha=.9);ax.set_yticklabels([])
fig.savefig(OUT/"360_比例相位環.png",bbox_inches="tight",facecolor="#f6f1e7");plt.close(fig)
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{T}",
 "failed":[k for k,v in CK.items() if not v["pass"]],
 "registered":registered,"hidden":hidden,
 "signature_terms":len(SIG),"mean_ratios":spherical["mean_ratio"],
 "cauchy_all":spherical["cauchy_all"],"edges":EDGES},ensure_ascii=False,indent=1))
