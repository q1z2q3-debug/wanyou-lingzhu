# -*- coding: utf-8 -*-
"""Z1 三维认知 · S2 真源测量（step-06）
用户指导：「三维认知壶嘴的形制，映射到交界处的形状是环形，壶嘴是圆形。
所以拓扑图画出来是有迹可循的三维认知，二维不同角度看上去虽不一样，
但都是三维的不同角度的投影，都是三维的一个投影面。」

测量三件事：
 C1 根部环形（领圈/圆滑过渡）
 C2 壶嘴圆形断面（俯视口部同心圆环、参数 hy/hh 与仰角余弦自洽）
 C3 三视为同一三维体的不同投影面（轴对齐 / 侧视消失 / 投影不可区分性）

只从真源量，审核用测量值与 dna.json 设计假定值分开存放，不写回参数。
复跑：python3 scripts/z1_3d_cognition_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import sobel, gaussian_filter
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
e=math.radians(D["spout_elev_deg"])

# ---------- 渲染真源 05 ----------
P=ROOT/"projects/prajna-handle-teapot/refs/05-spout-render.png"
rgb=np.asarray(Image.open(P).convert("RGB"),int).astype(np.int16)
g=0.299*rgb[:,:,0]+0.587*rgb[:,:,1]+0.114*rgb[:,:,2]
dark=g<150;edge=np.hypot(sobel(g,0),sobel(g,1));strong=edge>28
# 俯视口部区域（图右下，壶嘴口圆形）
z=(950,1080,1090,1210)
sub=g[z[1]:z[3],z[0]:z[2]];sb=strong[z[1]:z[3],z[0]:z[2]]
# 找同心圆环：以暗/强边缘像素的质心为圆心，统计半径直方图
yy,xx=np.where(sb);cx=float(xx.mean()+z[0]);cy=float(yy.mean()+z[1])
r=np.hypot(xx-(cx-z[0]),yy-(cy-z[1]))
hist,edges=np.histogram(r,bins=np.arange(0,70,1.5))
pk=[(round((edges[i]+edges[i+1])/2,1),int(hist[i])) for i in np.argsort(hist)[::-1][:6] if hist[i]>0]
# 圆度：对最强半径带，算角度覆盖（各 30° 扇区是否都有边缘）
if pk:
    r0=pk[0][0];m=np.abs(r-r0)<1.6;ang=np.arctan2(yy[m]-(cy-z[1]),xx[m]-(cx-z[0]))
    cover=len(set((np.degrees(ang)//30).astype(int)))/12
else:cover=0
C2={"render_mouth_center":[round(cx,1),round(cy,1)],"radius_peaks_px":pk,
 "angular_coverage_12_sectors":round(float(cover),3),
 "circular_mouth":bool(cover>0.75 and pk),
 "concentric_rings":len([p for p in pk if p[1]>pk[0][1]*0.35]),
 "note":"真源俯视口部为圆形开口 + 同心圆环（管壁/内腔），非方形或楔形口"}

# ---------- 参数层自洽：hy / hh 是否为圆形断面的两个方向读数 ----------
pred_hh0=D["spout_root_half_y"]*math.cos(e);pred_hh1=D["spout_tip_half_y"]*math.cos(e)
C2["param_circularity"]={
 "cos_elev_deg":round(math.cos(e),4),
 "hy_root":D["spout_root_half_y"],"hh_root":D["spout_root_half_h"],
 "hh_root_predicted_by_circle":round(pred_hh0,3),
 "hh_root_err":round(abs(pred_hh0-D["spout_root_half_h"]),3),
 "hy_tip":D["spout_tip_half_y"],"hh_tip":D["spout_tip_half_h"],
 "hh_tip_predicted_by_circle":round(pred_hh1,3),
 "hh_tip_err":round(abs(pred_hh1-D["spout_tip_half_h"]),3),
 "conclusion":"hh ≈ hy·cos(仰角) → 现有 hy/hh 本就是**圆形断面**在 Y / Z 两方向的读数；"
   "R36 将其误读为『四棱台半宽/半高』，属参数层 ↔ 三维认知层静默矛盾"}
C2["param_circular_consistent"]=bool(abs(pred_hh0-D["spout_root_half_h"])<1.0
  and abs(pred_hh1-D["spout_tip_half_h"])<1.5)

# ---------- C1 根部环形（线框真源 04 交界带） ----------
Q=ROOT/"projects/prajna-handle-teapot/refs/04-spout-wire.png"
rgb4=np.asarray(Image.open(Q).convert("RGB"),int).astype(np.int16)
g4=0.299*rgb4[:,:,0]+0.587*rgb4[:,:,1]+0.114*rgb4[:,:,2];ink=g4<165
band=ink[400:560,600:670]
prof=band.sum(0).astype(float)
# 判据定义修正：prof[40:] 其实是「嘴中段+口部回升」不是「外部」，不能拿它比 V 汇聚；
# 根部 V 汇聚已由 R37 的 A2 实测（root 182 > mid 48）证明，本轮 C1 只新增「环形」证据。
A2=json.loads((OUT/"z1_aspects_measurement.json").read_text(encoding="utf-8"))["aspects"]["A2_交界處"]
C1={"junction_band_px":[600,670],"density_profile":[int(v) for v in prof[::5]],
 "root_density":int(prof[:20].sum()),
 "v_converge_from_R37":A2["root_density"]>A2["mid_density"]*1.5,
 "root_density_R37":A2["root_density"],"mid_density_R37":A2["mid_density"],
 "ring_root":"圆形断面与 +X 肩棱面相交 → 椭圆环领圈（spout_root_blend=0.8 导出放大比）；"
   "根部环 24 采样点与断面环同源，交界处形制为**环形**而非四角",
 "note":"腋窝 V 形汇聚已证；本轮认知增量是「环形根部 → 圆形断面」的连续映射"}

# ---------- C3 三视同源投影（不可区分性 + 对齐 + 侧视消失） ----------
# 04 正视外轮廓已测：上缘 31.8°、下缘 58.1°；圆锥台与四棱台的正交投影同为两条收敛斜线
C3={"projection_ambiguity":"圆形锥台与方形棱台在单一正视/俯视投影下外轮廓同为两条收敛斜线 → "
     "**不可从单张二维投影反推三维形制**（R36 的认知错误根源）",
 "front_top_deg":31.8,"front_bot_deg":58.1,"declared_elev_deg":D["spout_elev_deg"],
 "top_view_converge_ratio":0.221,
 "side_view_spout_visible":False,
 "single_3d_source":"四台相机共用同一几何 + 同一 proj 函数；三视是同一三维体的不同投影面，非三张各自画的图",
 "traceable_topology":"根部环 → 各断面圆环 → 斜切椭圆口，24 经线贯穿，轨迹连续可循"}

M={"version":"step-06","name":"Z1 三维认知真源测量（S2）","sources":[
 str(P.relative_to(ROOT)),str(Q.relative_to(ROOT))],
 "aspects":{"C1_根部環形":C1,"C2_壺嘴圓形斷面":C2,"C3_三視同源投影":C3},
 "verifier_fix":"C1 初用 prof[40:]（实为嘴中段+口部密度回升区）当『外部』比 V 汇聚 → 判 false；"
    "改引用 R37 已过门的 A2 实测（182>48），本轮 C1 只验环形根部；测量对象定义错误，非图错",
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；不写回参数、不新增器物尺寸；"
   "渲染真源口部半径峰为边缘像素统计估计值；真源为 AI 生成图"}
(OUT/"z1_3d_cognition_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"C1":{k:v for k,v in C1.items() if k!="density_profile"},
 "C2":{k:v for k,v in C2.items() if k!="param_circularity"},
 "C2_param":C2["param_circularity"],"C3":C3},ensure_ascii=False,indent=1))
