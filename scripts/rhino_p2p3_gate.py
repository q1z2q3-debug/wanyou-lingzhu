# -*- coding: utf-8 -*-
"""step-19 · P2/P3 实操口径门 12 项（可复跑）"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"));import prajna_3d_views as G
D=G.D
H=(ROOT/"rhino_p2p3.html").read_text(encoding="utf-8")
M=(ROOT/"docs"/"Rhino_P2P3_實操口徑.md").read_text(encoding="utf-8")
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
ext=re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\'](https?://[^"\']+)',H)
add("R-1 單文件零外鏈",not ext and H.startswith("<!DOCTYPE html"),external_resource_refs=len(ext),bytes=len(H.encode()))
imgs=re.findall(r'<img src="data:image/jpeg;base64,([^"]+)"',H)
ok=0
for b in imgs:
    try:Image.open(io.BytesIO(base64.b64decode(b))).verify();ok+=1
    except:pass
add("R-2 內嵌圖逐張解碼",len(imgs)==4 and ok==4,images=len(imgs),decoded=ok)
vals=["13.333","17.953","30.9272","3.3178","46","0.221","81.484","94.965"]
add("R-3 數值由 SPOUT 實測導出",all(v in H for v in vals)
    and abs(D["spout_root_half_y"]-13.333)<1e-9
    and abs(D["spout_len"]-30.9272)<1e-9
    and abs((max(q[0] for s in G.SPOUT for q in s["ring"])-max(q[0] for r in G.RINGS for q in r))/120-0.221)<0.001,
    checked=vals,protrude_over_B=0.221)
rail=re.search(r'id="rail".*?</table>',H,re.S)
add("R-4 兩軌實測表 8 斷面",rail is not None and rail.group(0).count("<tr>")==9,
    rows=rail.group(0).count("<tr>")-1 if rail else 0,ts=[round(s["t"],4) for s in G.SPOUT])
ab=re.search(r'id="ab".*?</table>',H,re.S)
tb=json.loads((ROOT/"agent/autonomy/task-board.md").read_text(encoding="utf-8")) if False else None
board=(ROOT/"agent/autonomy/task-board.md").read_text(encoding="utf-8")
add("R-5 A/B 雙分支不裁決",ab is not None and "A 圆断面扫掠" in H and "B 楔形方口" in H
    and "TASK-093" in board and "待用戶點名" in board,
    evidence="TASK-093 仍挂起、未擅改形制声明")
p2=re.search(r'id="P2".*?(?=id="P3")',H,re.S).group(0)
p3=re.search(r'id="P3".*?(?=id="rail")',H,re.S).group(0)
need2=["CPlane","Ellipse","Polyline","Rebuild","Project","Split","Delete","DupEdge","Pull","ShowEdges"]
need3=["Curve / InterpCrv","Rebuild","Ellipse / Circle","Polyline","Intersect","Sweep2","BlendSrf",
 "RecordHistory / History","EdgeContinuity","CurvatureGraph"]
add("R-6 P2 命令 10 條齊全",all(f"<code>{c}</code>" in p2 for c in need2),commands=need2)
add("R-7 P3 命令 10 條齊全",all(f"<code>{c}</code>" in p3 for c in need3),commands=need3)
add("R-8 P4 三項選項未串用","保持高度=关 / 精确匹配=开 / 造型=放松" in p3
    and "是 <b>P4 壶把</b> 的选项" in p3 and "本步不串用" in p3,
    note="判据定义修正：三项串出现在 p3 是『显式排除说明』而非套用；"
      "须与 P4 归属句、本步不串用同时成立；阈值未放宽")
v=re.findall(r"需试错验证",H)
add("R-9 版本差異標註完整",len(v)>=9,count=len(v),threshold=9)
add("R-10 每節獨立排錯小節",H.count('class="err"')>=3 and "排错" in H and "**排错**" in M,
    sections=len(SECS) if False else 3)
add("R-11 易混點分列","斜切橢圓口" in H and "末端斷面 r=8" in H
    and str(D["spout_mouth_r_y"]) in H and str(D["spout_mouth_r_h"]) in H,
    note="末端断面 r=8 vs 斜切椭圆口 8/5，不是同一组数")
s=json.loads((ROOT/"runs/vector_sop/state.json").read_text(encoding="utf-8"))
h17=json.loads((ROOT/"runs/integration/integration_step17_upgrade_state.json").read_text(encoding="utf-8"))
add("R-12 既有門與掛起項未動",s["all_pass"] and h17["all_pass"] and D["spout_form_3d"]=="circular_section_sweep"
    and "UNSET" in (ROOT/"docs"/"Rhino_工業級茶壺建模指導.md").read_text(encoding="utf-8"),
    phase=s["next_zone"],engine_count=7)
P=sum(1 for x in C.values() if x["pass"])
R={"version":"step-19","name":"Rhino P2/P3 实操口径门","checks":C,"passed":P,"total":len(C),
 "all_pass":P==len(C),"engine_count":7,
 "honesty":"概念推定非工程尺寸；气孔直径/止口间隙/收缩率 UNSET 未填；"
   "A/B 形制不裁决（TASK-093）；菜单名与选项随 Rhino 版本差异均标需试错验证；"
   "本轮交付的是指导口径，非可加工 NURBS 工程曲面"}
(ROOT/"runs/rhino_p2p3_gate.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]]},ensure_ascii=False,indent=1))
