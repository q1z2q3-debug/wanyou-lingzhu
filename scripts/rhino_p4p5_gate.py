# -*- coding: utf-8 -*-
"""step-20 · P4/P5 实操口径门 12 项（可复跑）"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
import numpy as np
D=G.D
H=(ROOT/"rhino_p4p5.html").read_text(encoding="utf-8")
M=(ROOT/"docs"/"Rhino_P4P5_實操口徑.md").read_text(encoding="utf-8")
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
ext=re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\'](https?://[^"\']+)',H)
add("S-1 單文件零外鏈",not ext and H.startswith("<!DOCTYPE html"),external_resource_refs=len(ext),bytes=len(H.encode()))
imgs=re.findall(r'<img src="data:image/jpeg;base64,([^"]+)"',H);ok=0
for b in imgs:
    try:Image.open(io.BytesIO(base64.b64decode(b))).verify();ok+=1
    except:pass
add("S-2 內嵌圖逐張解碼",len(imgs)==4 and ok==4,images=len(imgs),decoded=ok)
vals=["50.0","86.0","104.0","189.989","39.226","35.354","16.774","114.52","6.491","1.439","10.36"]
add("S-3 數值實測導出",all(v in H for v in vals)
    and abs(float(G.HANDLE[:,2].max())-189.989)<0.001
    and abs(D["knob_r"]-6.491)<1e-9,
    checked=vals,handle_apex=round(float(G.HANDLE[:,2].max()),3))
p4=re.search(r'id="P4".*?(?=id="P5")',H,re.S).group(0)
add("S-4 模板第5條三項落地",all(x in p4 for x in ["保持高度 = 关","精确匹配 = 开","造型 = 放松"])
    and "模板第 <b>5</b> 条" in H,options=["保持高度=关","精确匹配=开","造型=放松"])
p3=(ROOT/"rhino_p2p3.html").read_text(encoding="utf-8")
add("S-5 P3 未串用三項","本步不串用" in p3 and "P4 三项 Sweep2 选项本步不串用" in p3,
    note="step-19 显式排除与 step-20 正式落地不冲突")
need4=["Curve","Rebuild","Ellipse / Circle","Loft / InterpCrv","Intersect","Sweep2","BlendSrf","DupEdge","EdgeContinuity","Zebra"]
need5=["Circle","Loft","OffsetSrf","MatchSrf","Revolve","Sphere","Cap","Cylinder","BooleanDifference","FilletEdge","EdgeContinuity"]
add("S-6 P4 命令 10 條齊全",all(f"<code>{c}</code>" in p4 for c in need4),commands=need4)
p5=re.search(r'id="P5".*?(?=id="rail")',H,re.S).group(0)
add("S-7 P5 命令 11 條齊全",all(f"<code>{c}</code>" in p5 for c in need5),commands=need5)
add("S-8 嵌入/覆蓋不裁決","嵌入式" in H and "覆盖式" in H and "不假设" in H and "UNSET" in H,
    note="给两条并列做法，止口间隙 UNSET 不填")
add("S-9 珠鈕 Revolve 合法性說明","P1 禁的是" in H and "珠钮本就是回转体" in H,
    note="消除与 P1 禁纯旋转的表面冲突")
add("S-10 線描/網格分工登記","vector_grip_rings=34" in H and "grip_rings=8" in H and "Nyquist" in H,
    note="step-16 口径延续，两层不构成文字层矛盾")
v=re.findall(r"需试错验证",H)
add("S-11 版本差異標註完整",len(v)>=8,count=len(v),threshold=8)
add("S-12 每節排錯與既有門未動",H.count('class="err"')>=3 and "**排错**" in M
    and json.loads((ROOT/"runs/vector_sop/state.json").read_text(encoding="utf-8"))["all_pass"]
    and json.loads((ROOT/"runs/rhino_p2p3_gate.json").read_text(encoding="utf-8"))["all_pass"]
    and D["spout_form_3d"]=="circular_section_sweep",
    phase="INTEGRATION",engine_count=7)
P=sum(1 for x in C.values() if x["pass"])
R={"version":"step-20","name":"Rhino P4/P5 实操口径门","checks":C,"passed":P,"total":len(C),
 "all_pass":P==len(C),"engine_count":7,
 "honesty":"概念推定非工程尺寸；止口间隙/收缩率/烧成公差 UNSET 未填；"
   "嵌入式/覆盖式不裁决；TASK-093 A/B 形制仍待点名；"
   "菜单名与选项随 Rhino 版本差异均标需试错验证；"
   "本轮交付指导口径，非可加工 NURBS 工程曲面"}
(ROOT/"runs/rhino_p4p5_gate.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]]},ensure_ascii=False,indent=1))
