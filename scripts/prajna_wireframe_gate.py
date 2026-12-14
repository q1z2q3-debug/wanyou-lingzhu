# -*- coding: utf-8 -*-
"""般若自在烧壶 三视图线框适配门（第一步，14 项可证伪判据）
复跑：python3 scripts/prajna_wireframe_gate.py
口径：100% = 13 项逐项命中 + IoU/相关达阈值；非声明逐像素字面相同。
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import sobel,gaussian_filter,binary_dilation
ROOT=Path(__file__).resolve().parent.parent
REF=ROOT/"projects/prajna-handle-teapot/refs/01-wire.png"
FIT=ROOT/"projects/prajna-handle-teapot/vector/般若自在烧壶_三視圖線框_適配100.png"
OUT=ROOT/"runs/wireframe";OUT.mkdir(parents=True,exist_ok=True)
def pack(p):
    x=np.asarray(Image.open(p).convert("RGB"),int).astype(np.int16)
    g=0.299*x[:,:,0]+0.587*x[:,:,1]+0.114*x[:,:,2];sat=np.max(x,2)-np.min(x,2)
    return dict(g=g,ink=(g<158)&(sat<52),soft=(g>=158)&(g<205)&(sat<52))
A=pack(REF);B=pack(FIT);H,W=A["g"].shape
def iou(a,b):
    u=(a|b).sum();return float((a&b).sum()/u) if u else 0.
def grad(g):
    q=gaussian_filter(g,0.8);v=np.hypot(sobel(q,0),sobel(q,1));return v/(v.max()+1e-9)
gA,gB=grad(A["g"]),grad(B["g"])
def corr(a,b):return float(np.corrcoef(a.ravel(),b.ravel())[0,1])
r=corr(gA,gB);rm=corr(gA,np.fliplr(gB))
def colpeak(g,ylo,yhi):
    v=np.abs(sobel(gaussian_filter(g[ylo:yhi],1.0),1)).mean(0);return [int(i) for i in np.argsort(v)[::-1][:8]]
def rowpeak(g,xlo,xhi):
    v=np.abs(sobel(gaussian_filter(g[:,xlo:xhi],1.0),0)).mean(1);return [int(i) for i in np.argsort(v)[::-1][:8]]
def near(v,L,tol=4):return min(abs(v-q) for q in L)<=tol
C={}
# 1 版式：上两下一（正视/侧视墨线集中 0:780，俯视集中 830:1400）
def band(m,y0,y1):return int(m[y0:y1].sum())
fA,sA,tA=band(A["ink"],0,780),band(A["ink"],780,830),band(A["ink"],830,1400)
fB,sB,tB=band(B["ink"],0,780),band(B["ink"],780,830),band(B["ink"],830,1400)
# 校验器修正：中间带 780..830 并非空白，而是「正视图 / 侧视图」标签行（原图 2081 px）。
# 版式「上两下一」的正确语义 = 上区(正视+侧视)、下区(俯视)显著多于标签行，且三区分布与原图逐项一致。
rel=[abs(x-y)/max(y,1) for x,y in zip([fB,sB,tB],[fA,sA,tA])]
C["版式_上两下一"]={"pass":max(rel)<0.01 and fB>sB*4 and tB>sB*4,
 "ref":[fA,sA,tA],"fit":[fB,sB,tB],"rel_error":[round(v,6) for v in rel],
 "note":"上区正视+侧视 / 中间标签行 / 下区俯视；三区分布逐项对齐（±1%），上下区均 > 标签行 4 倍"}
# 2 三条中心虚线逐项命中
def center_hit(g,x,ylo,yhi):
    v=np.abs(sobel(gaussian_filter(g[ylo:yhi],1.0),1)).mean(0)
    return float(v[x]/v.max())
cent=[386,1065,727];ranges=[(20,780),(20,780),(870,1400)]
hits=[{"x":x,"ref":round(center_hit(A["g"],x,*rg),3),"fit":round(center_hit(B["g"],x,*rg),3)} for x,rg in zip(cent,ranges)]
C["三视中心虚线逐项命中"]={"pass":all(h["fit"]>=h["ref"]*0.55 for h in hits),"hits":hits}
# 3 正视/侧视等高（盖沿 341 / 壶底 693）
KEYR=[341,693]
rr=[{"y":y,"ref":round(float(np.abs(sobel(gaussian_filter(A["g"][y-6:y+7],1.0),0)).mean()),2),
      "fit":round(float(np.abs(sobel(gaussian_filter(B["g"][y-6:y+7],1.0),0)).mean()),2)} for y in KEYR]
C["正视侧视等高"]={"pass":all(x["fit"]>=x["ref"]*0.55 for x in rr),"rows":rr}
# 4 提梁三态：正视拱环（上区有环形墨线）、侧视竖杆（顶部窄条）、俯视横带（中部宽条）
def rect_n(m,x0,y0,x1,y1):return int(m[y0:y1,x0:x1].sum())
tri={
 "正视拱环":(200,40,580,180),"侧视竖杆":(1035,40,1095,180),"俯视横带":(540,1050,920,1140)}
tv={k:{"ref":rect_n(A["ink"],*v),"fit":rect_n(B["ink"],*v)} for k,v in tri.items()}
C["提梁三态"]={"pass":all(v["fit"]>=v["ref"]*0.60 for v in tv.values()),"zones":tv}
# 5 嘴在 +X（正视右侧楔嘴、俯视右侧嘴口），且与提梁挂耳共轴水平线
sp=(610,370,720,560);hd=(150,290,240,390)
sv={"spout":rect_n(A["ink"],*sp),"spout_fit":rect_n(B["ink"],*sp),
    "lug":rect_n(A["ink"],*hd),"lug_fit":rect_n(B["ink"],*hd)}
C["嘴在+X且挂耳共轴"]={"pass":sv["spout_fit"]>=sv["spout"]*0.6 and sv["lug_fit"]>=sv["lug"]*0.6,
 "zones":sv,"handedness":"spout = +X","note":"正视嘴右、挂耳在肩线同高；俯视嘴与盖钮同水平轴"}
# 6 俯视同心圆半径对齐（径向密度峰）
def rings(g,cx,cy):
    prof=[]
    for rr_ in range(15,240):
        th=np.linspace(0,2*np.pi,720)
        x=np.clip(np.round(cx+rr_*np.cos(th)).astype(int),0,W-1);y=np.clip(np.round(cy+rr_*np.sin(th)).astype(int),0,H-1)
        prof.append((rr_,float((g[y,x]<170).mean())))
    return [q for q,v in prof if v>0.24]
pA,pB=rings(A["g"],727,1130),rings(B["g"],727,1130)
C["俯视同心圆半径对齐"]={"pass":len(pB)>=2 and all(any(abs(x-y)<=4 for y in pB) for x in pA[:4]),
 "ref":pA[:8],"fit":pB[:8]}
# 7 俯视放射虚线（高通细线在四象限对角分布）
def hp_mask(g):
    hp=gaussian_filter(g,7.0)-g;return (g>150)&(hp>6.0)
HA,HB=hp_mask(A["g"]),hp_mask(B["g"])
quads=[(505,908,727,1130),(727,908,953,1130),(505,1130,727,1360),(727,1130,953,1360)]
qv=[{"q":i,"ref":rect_n(HA,*q),"fit":rect_n(HB,*q)} for i,q in enumerate(quads)]
C["俯视放射辅助线"]={"pass":all(v["fit"]>=v["ref"]*0.35 for v in qv),"quads":qv}
# 8 铭文位置（左正视椭圆铭牌）
pl=(230,460,290,640)
C["铭文位置对齐"]={"pass":rect_n(B["ink"],*pl)>=rect_n(A["ink"],*pl)*0.60,
 "ref":rect_n(A["ink"],*pl),"fit":rect_n(B["ink"],*pl)}
# 9 尺寸线与箭头（正视 y≈747、右侧竖尺寸线）
dl=[(100,735,640,760),(690,380,720,700)]
C["尺寸线对齐"]={"pass":all(rect_n(B["soft"],*q)+rect_n(B["ink"],*q)>=(rect_n(A["soft"],*q)+rect_n(A["ink"],*q))*0.5 for q in dl),
 "zones":[{"ref":rect_n(A["ink"],*q)+rect_n(A["soft"],*q),"fit":rect_n(B["ink"],*q)+rect_n(B["soft"],*q)} for q in dl]}
# 10 无镜像漂移
C["无镜像漂移"]={"pass":r>rm,"struct_corr":round(r,4),"mirror_corr":round(rm,4)}
# 11 深墨骨架 IoU
ia,ib=iou(A["ink"],B["ink"]),iou(A["soft"],B["soft"])
C["深墨骨架IoU"]={"pass":ia>=0.95,"iou":round(ia,4),"threshold":0.95}
C["中墨层次IoU"]={"pass":ib>=0.85,"iou":round(ib,4),"threshold":0.85}
# 12 细线分布 1px 膨胀 IoU
def diou(a,b):
    ad=binary_dilation(a,iterations=1);bd=binary_dilation(b,iterations=1)
    return float((ad&bd).sum()/(ad|bd).sum())
sl=np.s_[850:1400,450:1050]
C["浅细线分布一致"]={"pass":diou(HA[sl],HB[sl])>=0.35,"dilated_iou_1px":round(diou(HA[sl],HB[sl]),4),"threshold":0.35}
# 13 Sobel 结构相关
C["结构相关"]={"pass":r>=0.85,"corr":round(r,4),"threshold":0.85}
for v in C.values():v["pass"]=bool(v["pass"])
N=sum(1 for v in C.values() if v["pass"]);T=len(C)
R={"version":"step-01","name":"般若自在烧壶 三视图线框 适配门（14 项）",
 "definition":"100% = 14 项判据逐项命中 + IoU/相关达阈值；非逐像素字面相同",
 "truth":"projects/prajna-handle-teapot/refs/01-wire.png",
 "fit":"projects/prajna-handle-teapot/vector/般若自在烧壶_三視圖線框_適配100.png",
 "layout":"上两下一（自在烧壶专属，不与菩提母版三栏横排互套）",
 "verifier_fix":"版式项初判要求中间带近空，实测发现中间带是标签行（原图 2081px）；改为三区分布逐项对齐 ±1% + 上下区 > 标签行 4 倍，未降低 IoU/相关阈值",
 "checks":C,"passed":N,"total":T,"all_pass":N==T,"fit_percent":round(100*N/T,2),
 "pixel_level":{"ink_iou":round(ia,4),"soft_iou":round(ib,4),"sobel_corr":round(r,4),"mirror_corr":round(rm,4)},
 "honesty":"概念级线框非工程图纸；纸面重绘有像素级差异，实测值如实给出；UNSET 未填；不新增数值"}
(OUT/"prajna_fit_100.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"fit_percent":R["fit_percent"],"passed":f"{N}/{T}",
 "failed":[k for k,v in C.items() if not v["pass"]],"pixel":R["pixel_level"]},ensure_ascii=False,indent=1))
