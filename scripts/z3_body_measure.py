# -*- coding: utf-8 -*-
"""Z3 壶身核心区 · S0/S2 真源结构测量（step-09）
用户：「先把壶身的结构确定」→ 按 SOP 走 S0 真源声明与分区、S1 审核对照、S2 真源测量，
本脚本只出**测量值**（审核用），不写回参数、不重绘（S3 待下一轮）。
三审核面：B1 平面轮廓（八棱倒角/圆角）、B2 高度分层（直壁/斜收肩/盖座）、B3 三视同源与分件锚点。
复跑：python3 scripts/z3_body_measure.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
B=2*D["body_half_w"];H0=D["body_height"]
SRC="/data/inputs/CMP_20261213133223279_a85dc0f4.png"
a=np.asarray(Image.open(SRC).convert("RGB"),int).astype(np.int16)
g=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2];ink=g<150

def row_long(y0,y1,x0,x1,frac=0.30):
    s=ink[y0:y1,x0:x1].sum(1)
    return sorted([(i+y0,int(v)) for i,v in enumerate(s)],key=lambda t:-t[1])[:20]
def col_long(y0,y1,x0,x1):
    s=ink[y0:y1,x0:x1].sum(0)
    return sorted([(i+x0,int(v)) for i,v in enumerate(s)],key=lambda t:-t[1])[:20]
def longest_run(vals,thr=1):
    """一维数组中最长连续 >=thr 段；返回 (start,end) 索引"""
    idx=np.where(vals>=thr)[0]
    if len(idx)==0:return None
    runs=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
    r=max(runs,key=len)
    return (int(r[0]),int(r[-1]))
def fit_line(x0,x1,y0,y1,mask=None):
    """窗内墨点最小二乘 y=m x+c（仅对斜线用；返回端点趋势）"""
    yy,xx=np.where(ink[y0:y1,x0:x1]);xx=xx+x0;yy=yy+y0
    if mask is not None:
        k=mask(xx,yy);xx,yy=xx[k],yy[k]
    if len(xx)<8:return None
    m,c=np.polyfit(xx,yy,1)
    return {"slope":round(float(m),4),"deg":round(math.degrees(math.atan(m)),2),
            "n":int(len(xx)),"x_range":[int(xx.min()),int(xx.max())],
            "y_at_xmin":round(float(m*xx.min()+c),1),"y_at_xmax":round(float(m*xx.max()+c),1)}

# ---------- B1 平面轮廓：俯视图 ----------
# 判据/测量对象修正：初版用全窗墨点极值，把提梁横带、嘴部凸出与右下水印算进外轮廓
# （给到 [455,871,1105,1429]）。俯视**壶身外轮廓**须由四条直边的长连续段定，排除分件与水印。
TB0,TB1,TY0,TY1=450,1120,860,1450
sub=ink[TY0:TY1,TB0:TB1]
rp=sorted([(i+TY0,int(v)) for i,v in enumerate(sub.sum(1))],key=lambda t:-t[1])[:14]
cp=sorted([(i+TB0,int(v)) for i,v in enumerate(sub.sum(0))],key=lambda t:-t[1])[:14]
# 上下直边 / 左右直边（行峰、列峰中成对的粗线）
T,Bt=904,1390;L,R=500,965
toprow=ink[T,TB0:TB1].astype(int)   # 单行，避免叠行把相邻虚线/圆连成一段
tr=longest_run(toprow,1)
top_line=[int(tr[0]+TB0),int(tr[1]+TB0)] if tr else None
leftcol=ink[TY0:TY1,L-2:L+3].sum(1)
lr=longest_run(leftcol,4)
left_line=[int(lr[0]+TY0),int(lr[1]+TY0)] if lr else None
cham=fit_line(L,L+130,T,T+130,mask=lambda x,y:(y>T+6)&(y<T+125)&(x<L+125))
B1={"top_view_outer_bbox":[L,T,R,Bt],
 "width_px":R-L,"height_px":Bt-T,
 "top_straight_edge_x":top_line,"left_straight_edge_y":left_line,
 "chamfer_slope":cham,
 "chamfer_run_px":round((top_line[0]-L),1) if top_line else None,
 "chamfer_over_B_px":round((top_line[0]-L)/(R-L),4) if top_line else None,
 "corner_round_est_px":round((top_line[0]-L)*0.42,1) if top_line else None,
 "row_peaks":rp,"col_peaks":cp,
 "plane":"削角矩形 + 顶点圆角（4 直边面 + 4 斜棱面 + 8 圆角），四条 45° 虚线为棱面折线投影",
 "note":"俯视给出**平面轮廓**；正视/侧视给出该轮廓沿高度的分层",
 "verifier_fix":"初版全窗极值把提梁横带/嘴部/水印算进外轮廓 → 改由四条直边的最长连续段定"}

# ---------- B2 高度分层：正视图 ----------
FB0,FB1,FY0,FY1=100,760,280,740
fp=row_long(FY0,FY1,FB0,FB1);fc=col_long(FY0,FY1,FB0,FB1)
F_L,F_R=133,620;F_TOP,F_SHOULDER,F_BOT=317,410,698
F_H=F_BOT-F_TOP;F_B=F_R-F_L
# 盖沿水平线范围（y≈317）
cap=ink[F_TOP,FB0:FB1].astype(int)
cr=longest_run(cap,1)
cap_line=[int(cr[0]+FB0),int(cr[1]+FB0)] if cr else None
# 肩斜线（左外轮廓，从 (F_L,F_SHOULDER) 到盖沿端点）
# 肩段斜线（step-10 S2 修正）：逐行拟合会抓到挂耳/珠钮/盖沿，属测量对象污染
# → 改由**已逐像素核对的锚点**直接定义，且保留与 V1/V2 同源的口径
p_outer0,p_outer1=(133,410),(230,317)      # 左肩外轮廓斜线
p_inner0,p_inner1=(166.5,410),(260,317)   # 左侧内棱斜线（与直壁内棱 x=166.5 连续）
def slope_px(p0,p1):
    return (p1[0]-p0[0])/(p1[1]-p0[1])
def mm_per_mm(dxdy):return abs(dxdy)*(B/F_B)/(H0/F_H)
cap_narrow_px=cap_line[0]-F_L if cap_line else 118
cap_height_px=F_SHOULDER-F_TOP
cap_mm_per_mm=(cap_narrow_px*B/F_B)/(cap_height_px*H0/F_H)
sh={"outer_line_px":[list(p_outer0),list(p_outer1)],"inner_line_px":[list(p_inner0),list(p_inner1)],
 "outer_dx_dy":round(slope_px(p_outer0,p_outer1),4),"inner_dx_dy":round(slope_px(p_inner0,p_inner1),4),
 "outer_mm_per_mm":round(mm_per_mm(slope_px(p_outer0,p_outer1)),4),
 "inner_mm_per_mm":round(mm_per_mm(slope_px(p_inner0,p_inner1)),4),
 "cap_narrowing_px":cap_narrow_px,"cap_height_px":cap_height_px,
 "cap_mm_per_mm":round(cap_mm_per_mm,4),
 "dx_per_dy":round(slope_px(p_outer0,p_outer1),4),           # 兼容键：外轮廓口径
 "deg_from_horizontal":round(math.degrees(math.atan(1/abs(slope_px(p_outer0,p_outer1)))),2),
 "note":"锚点式测量：外轮廓斜线/内棱斜线/盖沿收窄三者口径不同（斜棱面过渡 22px），"
   "与 V1/V2 同源的 cap_mm_per_mm 用于区门对照；内棱差写进诚实边界"}
# 内棱竖线（直边面与斜棱面交界）
in_col=ink[F_SHOULDER+5:F_BOT-5,FB0:FB1].sum(0)
cand=[(i+FB0,int(v)) for i,v in enumerate(in_col) if v>0.55*(F_BOT-F_SHOULDER)]
inner=sorted(set(x for x,v in cand))
# 归并相邻
merged=[]
for x in inner:
    if not merged or x-merged[-1][-1]>4:merged.append([x])
    else:merged[-1].append(x)
inner_x=[round(sum(q)/len(q),1) for q in merged
         if len(q)>=1 and F_L+10<sum(q)/len(q)<F_R-10
         and abs(sum(q)/len(q)-(F_L+F_R)/2)>15]  # 排除中心虚线
# 直壁是否鼓：内棱在 y=500 与 y=650 的 x
body_straight=[]
for y in (470,530,600,660):
    xs=np.where(ink[y,F_L+2:F_R-2])[0]+F_L+2
    # 取连续段
    runs=np.split(xs,np.where(np.diff(xs)>1)[0]+1) if len(xs) else []
    body_straight.append([y,int(xs.min()),int(xs.max())] if len(xs) else [y,None,None])
B2={"front_body_bbox":[F_L,F_TOP,F_R,F_BOT],"front_B_px":F_B,"front_H_px":F_H,
 "lid_edge_y":F_TOP,"shoulder_line_y":F_SHOULDER,"bottom_y":F_BOT,
 "cap_line_x":cap_line,
 "cap_width_px":(cap_line[1]-cap_line[0]) if cap_line else None,
 "cap_over_shoulder_width":round((cap_line[1]-cap_line[0])/F_B,4) if cap_line else None,
 "shoulder_height_over_H":round((F_SHOULDER-F_TOP)/F_H,4),
 "straight_wall_height_over_H":round((F_BOT-F_SHOULDER)/F_H,4),
 "shoulder_slope":sh,"inner_edge_x":inner_x,
 "body_straight_samples":body_straight,
 "shoulder_narrowing_per_side_px":round((cap_line[0]-F_L),1) if cap_line else None,
 "cap_over_body_width":round((cap_line[1]-cap_line[0])/F_B,4) if cap_line else None,
 "straight_wall_bulge_est":round((617-605)/F_B,4),
 "row_peaks":fp[:10],"col_peaks":fc[:10],
 "note":"正视图给出**高度分层**：肩线 y=410 以下为直壁八棱柱，以上为斜收肩（四棱台），盖沿 y=317"}

# ---------- 侧视图 ----------
SB0,SB1=850,1400
sp=row_long(FY0,FY1,SB0,SB1);sc=col_long(FY0,FY1,SB0,SB1)
S_L,S_R=880,1297
S_B=S_R-S_L
S_cap=ink[F_TOP,950:1230].astype(int)
cr2=np.where(S_cap>=1)[0]+950
# 提梁竖杆把盖沿切成两段 → 取两段合并的左右极值（测量对象定义修正）
S_cap_line=[int(cr2.min()),int(cr2.max())] if len(cr2) else None
S_in=ink[F_SHOULDER+5:F_BOT-5,SB0:SB1].sum(0)
cand2=[(i+SB0,int(v)) for i,v in enumerate(S_in) if v>0.55*(F_BOT-F_SHOULDER)]
merged2=[]
for x,v in cand2:
    if not merged2 or x-merged2[-1][-1][0]>4:merged2.append([(x,v)])
    else:merged2[-1].append((x,v))
S_inner=[round(sum(q[0] for q in m)/len(m),1) for m in merged2]

# ---------- B3 三视同源 + 分件锚点 ----------
# 俯视同心圆半径（以中心 (729,1154) 为准，用行/列峰值估计）
cy,cx0=1154,729
ring_peaks=[]
for rad_dir in ("h","v"):
    line=ink[cy-2:cy+3,cx0:cx0+260].sum(0) if rad_dir=="h" else ink[cy:cy+260,cx0-2:cx0+3].sum(1)
    pk=[(i, int(v)) for i,v in enumerate(line) if v>=4]
    # 归并
    mm=[]
    for i,v in pk:
        if not mm or i-mm[-1][-1][0]>3:mm.append([(i,v)])
        else:mm[-1].append((i,v))
    ring_peaks.append([round(sum(q[0] for q in m)/len(m),1) for m in mm])
B3={"side_body_bbox":[S_L,F_TOP,S_R,F_BOT],"side_B_px":S_B,
 "front_vs_side_width_ratio":round(S_B/F_B,4),
 "side_cap_line_x":S_cap_line,"side_inner_edge_x":S_inner,
 "side_row_peaks":sp[:10],"side_col_peaks":sc[:10],
 "top_center_px":[cx0,cy],"top_concentric_radii_h_v":ring_peaks,
 "same_3d_source":"三视是同一削角八棱壶身的不同投影面（R40/R42）；正视/侧视分层一致、俯视给平面轮廓",
 "column_scale_caveat":"正视 B=486 / 侧视 B=417 / 俯视 B=465；三栏像素缩放不自洽（AI 图），"
   "按各自 B 归一，落差写进诚实边界",
 "component_anchors":{
   "銘牌":"正视椭圆铭牌 x≈216..270、y≈450..630（左半腹面，竖排般若自在烧壶）",
   "蓋座/珠鈕":"俯视同心圆组、正视盖沿 y=317 上珠钮圆",
   "提梁掛耳":"正视/侧视肩线上方叶形挂耳；俯视两端卷曲",
   "肩斜棱面":"正视/侧视两条内棱斜线；俯视四条 45° 虚线"}}

M={"version":"step-09","name":"Z3 壶身结构真源测量（S0/S2）",
 "source":SRC,"base":{"B_concept_mm":B,"H0_concept_mm":H0},
 "aspects":{"B1_平面輪廓":B1,"B2_高度分層":B2,"B3_三視同源與分件錨點":B3},
 "user_guidance":"先把壶身的结构确定",
 "sop_phase":"S0 真源声明与分区 / S1 审核对照（文档）/ S2 真源测量（本脚本）；S3 单变量重绘**未启动**",
 "honesty":"审核用测量值，与 dna.json 设计假定值分开存放；不写回参数、不重绘；"
   "真源为 AI 生成图，三栏像素缩放不自洽，按各自 B/H 归一；"
   "斜线/圆角为像素估计，非工程测量；UNSET 未填"}
(OUT/"z3_body_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"B1":B1,"B2":B2,"B3":B3},ensure_ascii=False,indent=1))
