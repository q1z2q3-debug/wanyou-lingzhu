# -*- coding: utf-8 -*-
"""整合审核第二轮 · TASK-087 Z1 凸出残差复门 S2 测量（step-15）
用户：「自在烧壶继续推进升级」→ 承接上一轮预告，优先闭环唯一 P1 挂起项 TASK-087。
三审核面：J1 双真源口径仲裁（哪份是当前有效真源）、J2 统一概念口径重算残差、
J3 单变量灵敏度（只动 spout_len 的影响面）。
审核用测量值，不写回参数、不重绘。
复跑：python3 scripts/z1_residual_measure.py
"""
import json, sys, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/integration";OUT.mkdir(parents=True,exist_ok=True)
D=G.D;B=2*D["body_half_w"];H0=D["body_height"]

# ---------- J1 双真源口径仲裁 ----------
A="/data/inputs/CMP_20261213133223279_a85dc0f4.png"     # step-07 用户点名「偏下偏小」的新三视图
R="projects/prajna-handle-teapot/refs/01-wire.png"      # 第一步的最早线框真源
def wire_stats(p,body_l,body_r,spout_tip,label):
    a=np.asarray(Image.open(p).convert("RGB"),int).astype(np.int16)
    g=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2];ink=g<165
    bw=body_r-body_l;pr=spout_tip-body_r
    return {"label":label,"path":p,"body_w_px":bw,"protrude_px":pr,
      "protrude_over_body":round(pr/bw,4),"concept_protrude_mm":round(pr/bw*B,3),
      "ink_pixels":int(ink.sum())}
J1={"truths":[wire_stats(A,133,620,700,"step-07 新三視圖（用戶最近點名）"),
              wire_stats(R,153,618,709,"refs/01-wire（最早線框真源）")],
 "authoritative":"step-07 新三視圖（用戶最近點名『偏下偏小』那張）",
 "arbitration_rule":"多份真源衝突時，以**用戶最近一次點名**的圖為當前有效真源；"
   "其餘降為歷史真源、僅作口徑旁證；不取平均、不靜默混用、不改文字遷就",
 "gap_between_truths":None}
t0,t1=J1["truths"]
J1["gap_between_truths"]=round(abs(t0["protrude_over_body"]-t1["protrude_over_body"]),4)
J1["note"]=f"兩份 AI 真源自身差 {J1['gap_between_truths']}（0.1643 vs 0.1957），"
"證實『三欄縮放不自洽』不只是欄間、也跨圖；這正是 R48 參考面完整性的延伸"

# ---------- J2 统一概念口径重算当前残差 ----------
rings=np.concatenate([s["ring"] for s in G.SPOUT]);body=np.concatenate(G.RINGS)
mx=rings[:,0].max();bx=body[:,0].max();pr=mx-bx
e=math.radians(D["spout_elev_deg"])
J2={"base":{"B_concept_mm":B,"H0_concept_mm":H0,"rule":"所有量归一到 (B,H0)，与 R42/step-10 口径统一一致"},
 "ring_max_x_mm":round(float(mx),4),"body_max_x_mm":round(float(bx),4),
 "protrude_mm":round(float(pr),4),"protrude_over_B":round(float(pr/B),4),
 "authoritative_truth":t0["protrude_over_body"],
 "residual":round(float(pr/B-t0["protrude_over_body"]),4),
 "threshold":0.02,"exceeds":abs(pr/B-t0["protrude_over_body"])>0.02,
 "analytic_1d":round((D["spout_len"]*math.cos(e)+D["spout_tip_z_bias"])/B,4),
 "note":"0.1983 与 step-10 派单值逐位吻合；analytic_1d 只算棱面→口部、"
   "不含口环在 x 向的 rn·sin(e) 读数，故低于 2D 凸出（量纲不同，R42 已记）"}

# ---------- J3 单变量灵敏度：spout_len 求解与影响面 ----------
def protrude_for(L):
    x0,z0,bias=D["spout_root_x"],D["spout_root_z"],D["spout_tip_z_bias"]
    ry0,rn0=D["spout_root_half_y"],D["spout_root_half_h"]
    ry1,rn1=D["spout_tip_half_y"],D["spout_tip_half_h"]
    Y=np.array([0.,1.,0.]);Z=np.array([0.,0.,1.]);Nv=np.array([-math.sin(e),0.,math.cos(e)])
    N=D["radial_sections"];M=D["radial_fan_count"];top=-1e9;zmax=-1e9
    for k in range(N+1):
        t=(k/N)**(1+D["radial_source_radius_ratio"])
        c=np.array([x0+L*t*math.cos(e),0.,z0+L*t*math.sin(e)+bias*t*t])
        ry=ry0+(ry1-ry0)*t;rn=rn0+(rn1-rn0)*t
        bn=Z*(1-t)+Nv*t;bn/=np.linalg.norm(bn)
        for u in np.linspace(0,2*math.pi,M,endpoint=False):
            p=c+ry*(Y*math.cos(u))+rn*(bn*math.sin(u))
            top=max(top,p[0]);zmax=max(zmax,p[2])
    return top-float(bx),zmax
target=t0["protrude_over_body"]*B
lo,hi=10.,40.
for _ in range(60):
    mid=(lo+hi)/2
    if protrude_for(mid)[0]<target:lo=mid
    else:hi=mid
Ls=(lo+hi)/2
J3={"solved_spout_len":round(Ls,4),"current_spout_len":D["spout_len"],
 "delta_mm":round(Ls-D["spout_len"],4),
 "target_protrude_mm":round(target,4),
 "solved_protrude_over_B":round(protrude_for(Ls)[0]/B,4),
 "tip_z_before":round(protrude_for(D["spout_len"])[1],3),
 "tip_z_after":round(protrude_for(Ls)[1],3),
 "single_variable":"只改 spout_len；e、bias、两半轴、根部位置、ring 数、handedness 全不动",
 "impact_scope":["三张 SVG+PNG 的嘴投影","proportion 1D 签名","step02 反投影包围盒"],
 "frozen_history":"step-07 位置门 P4 读历史快照 z1_position_measurement.json（R44 不重测），"
   "代表当时状态仍正确；本轮新门用统一口径独立验证（R45 交接链）"}

M={"version":"step-15","name":"TASK-087 Z1 凸出残差复门 · 双真源口径仲裁测量（S2）",
 "sources":{"authoritative":A,"historical":R,"geometry":"projects/prajna-handle-teapot/model/dna.json"},
 "aspects":{"J1_雙真源口徑仲裁":J1,"J2_統一概念口徑殘差":J2,"J3_單變量靈敏度":J3},
 "user_guidance":"自在烧壶继续推进升级（承接上一轮预告：TASK-087 复门 / 全仓真源抽查 / 泛化验证）",
 "honesty":"审核用测量值，不写回参数、不重绘；两份真源均为 AI 生成图、比例不自洽，"
   "仲裁规则是复刻纪律而非对图像的真实性判断；求解值为概念口径设计假定，非工程尺寸；UNSET 未填"}
def conv(o):
    if isinstance(o,(np.bool_,)):return bool(o)
    if isinstance(o,(np.integer,)):return int(o)
    if isinstance(o,(np.floating,)):return float(o)
    raise TypeError(str(type(o)))
(OUT/"z1_residual_measurement.json").write_text(json.dumps(M,ensure_ascii=False,indent=2,default=conv),encoding="utf-8")
print(json.dumps({"J1":J1,"J2":J2,"J3":J3},ensure_ascii=False,indent=1,default=conv))
