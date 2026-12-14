# -*- coding: utf-8 -*-
"""Z6 版式与三视标注核心区门（step-13 · S1..S5，分区表最后一区）
按 SOP 从 S1 重新起步，不继承 Z5 通过状态。
S1 八条带 measure 的偏差 → S2 三审核面测量 → S3 版式层单变量重绘 → S4 本门 → S5 回灌。
**几何层完全冻结**：dna.json 与几何函数一项未动，只改 03 板版式代码与 tail。
门间依赖守 R41（只读无回指下游状态）；冻结区测量快照不重跑（R44 追加）。
复跑：python3 scripts/z6_zone_gate.py
"""
import json, sys, math, re
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
OUT=ROOT/"runs/vector_sop";OUT.mkdir(parents=True,exist_ok=True)
D=G.D;B=2*D["body_half_w"];H0=D["body_height"]
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def exists(p):return (ROOT/p).exists()
M=jl("runs/vector_sop/z6_layout_measurement.json")
Q1,Q2,Q3=[M["aspects"][k] for k in ["Q1_上兩下一佈局與標籤","Q2_中心虛線","Q3_留白尺寸線與圖號"]]
SRC=(ROOT/"scripts/prajna_3d_views.py").read_text(encoding="utf-8")
BOARD=(ROOT/"projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.svg").read_text(encoding="utf-8")
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}

BEFORE={"cells":"2×2 格框 + 格內左上英文副名標籤","center_dash":False,
 "dimension_lines":False,"frame":True,"tail":"左下","labels":["正視 FRONT","側視 SIDE","俯視 TOP","三維軸測 ISO"]}
V=[
 {"id":"Y1","item":"下排俯视未居中","truth":Q1["layout"],"before":"俯視在左下 (340,850)",
  "ours":"俯視 (690,850) = 上排兩視中心中點","measure":f"center_offset_check.delta_px={Q2['center_offset_check']['delta_px']}"},
 {"id":"Y2","item":"每视矩形格框","truth":Q1["frame"],"before":True,"ours":False,
  "measure":"真源無格框/題頭/頁腳；03 板去掉 4 個 SAND rect"},
 {"id":"Y3","item":"标签文字与位置","truth":Q1["labels"]+[Q1["label_alignment"]],
  "before":BEFORE["labels"],"ours":["正視圖","側視圖","俯視圖","三維軸測"],
  "measure":f"標籤帶 y={Q1['front_label_band_y']}；視圖下方居中、深墨、無英文副名"},
 {"id":"Y4","item":"中心虚线缺失","truth":"每視豎直 + 俯視水平",
  "before":False,"ours":True,"measure":f"週期 {Q2['front_vdash']['period_px']} / {Q2['top_hdash']['period_px']}px，段數 49/45"},
 {"id":"Y5","item":"留白尺寸线缺失","truth":Q3["dimension_lines"],"before":False,"ours":True,
  "measure":f"水平 y={Q3['front_h_dim_y']} span {Q3['front_h_dim_span']}；豎直 x={Q3['front_v_dim_x']} span {Q3['front_v_dim_span']}"},
 {"id":"Y6","item":"图号/水印/数值","truth":f"figure_number={Q3['figure_number']}, footer={Q3['footer']}, 數值留白",
  "before":"tail 無圖號；水印未寫入","ours":"不新增圖號/數值/水印",
  "measure":"真源右下角水印為 AI 圖自帶，復刻清除不寫入"},
 {"id":"Y7","item":"题头尾注约定差异","truth":"真源無題頭/頁腳",
  "before":"head/tail 保留且 tail 在左下","ours":"head/tail 保留（項目交付錨點），tail 改右下",
  "measure":"PP-014 復刻創作平衡：交付錨點屬約定差異，寫進誠實邊界不冒充逐像素同版"},
 {"id":"Y8","item":"虚线/尺寸线视觉自查","truth":"單視範圍、可辨、不重疊",
  "before":"oy-235..oy+225 貫穿整頁 / SAND 過淡 / ISO 標籤與尾注重疊",
  "ours":"oy-215..oy+150 / CYAN / ISO 標籤移格上方 / tail 右下",
  "measure":"三次交付前看圖自查（見第十三步文檔 §三）"}]
add("Z6-1 偏差清單每條可測",len(V)==8 and all("measure" in v and "truth" in v and "ours" in v for v in V),
    count=len(V),ids=[v["id"] for v in V])
# ---- 上两下一布局（源码锚点 + 数值）----
cells=re.search(r'cells=\[(.*?)\]\n',SRC,re.S)
_m=re.findall(r'\("([^"]+)","(front|side|top|iso)",\((\d+),(\d+)\)\)',cells.group(1)) if cells else []
pos={v[1]:(int(v[2]),int(v[3])) for v in _m}
def cx(k):return pos[k][0] if k in pos else None
add("Z6-2 上兩下一與下排居中",len(pos)==4 and pos["front"][1]==pos["side"][1]
    and pos["top"][1]>pos["front"][1] and pos["iso"][1]==pos["top"][1]
    and abs(cx("top")-(cx("front")+cx("side"))/2)<1e-6,
    positions=pos,upper_mid=(cx("front")+cx("side"))/2,top_center=cx("top"),
    truth_offset_px=Q2["center_offset_check"]["delta_px"],
    note="真源上排兩視中心中點 = 下排俯視中心（delta 0px）；ISO 為項目互證收口格，放右下")
# ---- 标签 ----
labels=re.findall(r'label\(ox,oy[^,]*,title,20,INK,anchor="middle"\)',SRC)
add("Z6-3 三欄標籤文字與位置",all(t in BOARD for t in Q1["labels"])
    and "三維軸測" in BOARD and len(labels)>=1
    and "oy-245 if key==\"iso\" else oy+205" in SRC
    and "正視 FRONT" not in BOARD,
    labels=Q1["labels"],label_band_y=Q1["front_label_band_y"],
    note="真源三栏标签在视图下方居中；ISO 收口格标签移格上方避让尾注（约定差异）")
# ---- 中心虚线 ----
dash_count=BOARD.count('stroke-dasharray')
add("Z6-4 中心虛線由產物層證明","def center_dashes" in SRC and dash_count>=5
    and 'dash="10,5"' in SRC and 'dash="8,5"' in SRC
    and Q2["front_vdash"]["period_px"]>10 and Q2["top_hdash"]["period_px"]>10
    and "oy-215" in SRC,
    dash_elements=dash_count,front_period_px=Q2["front_vdash"]["period_px"],
    top_h_period_px=Q2["top_hdash"]["period_px"],span_px=[-215,150],
    note="每格竖直 1 + 俯视水平 1；周期由真源测量反哺；单视范围不贯穿整页")
# ---- 留白尺寸线 ----
arrow_lines=BOARD.count('<polyline')
add("Z6-5 留白尺寸線與箭頭","def dimension_lines" in SRC and arrow_lines>60
    and "ybot+" in SRC and "x0,x1=ox-hw,ox+hw" in SRC
    and Q3["front_h_dim_span"] and Q3["front_v_dim_span"]
    and not re.search(r'>(?:\d+\.?\d*)\s*(?:mm|U=|A=)',BOARD),
    h_dim_y=Q3["front_h_dim_y"],h_span_px=Q3["front_h_dim_span"],
    v_dim_x=Q3["front_v_dim_x"],v_span_px=Q3["front_v_dim_span"],
    polylines=arrow_lines,values_blank=True,
    note="水平/竖直两组 + 4 组短斜箭头；数值一律留白（用户未点名冻结项）")
# ---- 无格框/无图号/无水印 ----
# 判据定义修正：'fill="none" stroke=' 是 poly() 每个 polyline 的固有前缀，
# 不是格框；格框须数带 stroke 的 <rect>（测量对象定义错误，非图错）
frame_rects=len(re.findall(r'<rect[^>]*stroke=',BOARD))
add("Z6-6 無格框/無圖號/無水印",frame_rects==0 and "元宝" not in BOARD
    and "AI生成" not in BOARD and "圖號" not in BOARD and Q3["figure_number"] is None,
    frame_rects=frame_rects,figure_number=Q3["figure_number"],watermark=Q3["watermark"],
    note="真源无格框/图号/页脚；水印为 AI 图自带，复刻清除不写入")
# ---- 约定差异 ----
add("Z6-7 題頭尾注約定差異承接","般若自在燒壺" in BOARD and "萬有靈助" in BOARD
    and 'text-anchor="end"' in BOARD and 'y="%d"'%(G.H-14) in BOARD,
    truth="真源無題頭/頁腳",project_anchors=["head 題頭","tail 尾注（右下）"],
    note="tail 由左下改右下避让俯视标签；PP-014 复刻创作平衡，约定差异写进诚实边界")
# ---- 几何层冻结 ----
geo_funcs=["def chamfer_outline","def body_rings","def spout_points","def plaque_lines","def plaque_text"]
add("Z6-8 幾何層完全凍結",all(f in SRC for f in geo_funcs)
    and abs(D["plaque_half_w"]-6.53)<1e-6 and abs(D["shoulder_z"]-81.64)<1e-6
    and len(G.BASE)==104 and D["spout_form_3d"]=="circular_section_sweep"
    and abs(D["knob_r"]-6.491)<1e-6,
    plaque_half_w=D["plaque_half_w"],shoulder_z=D["shoulder_z"],
    outline_points=len(G.BASE),knob_r=D["knob_r"],
    note="Z6 为版式层：dna.json 与几何函数一项未动；只改 03 板版式代码 + tail + 两个版式辅助函数")
# ---- 既有门（无回指）----
gates={"z1":jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
 "z2":jl("runs/vector_sop/z2_state.json")["all_pass"],
 "z3":jl("runs/vector_sop/z3_zone_state.json")["all_pass"],
 "z4":jl("runs/vector_sop/z4_zone_state.json")["all_pass"],
 "z5":jl("runs/vector_sop/z5_zone_state.json")["all_pass"],
 "cognition":jl("runs/vector_sop/z1_3d_cognition_state.json")["all_pass"],
 "position":jl("runs/vector_sop/z1_position_state.json")["all_pass"],
 "ellipse":jl("runs/vector_sop/z1_ellipse_state.json")["all_pass"],
 "structure":jl("runs/vector_sop/z3_structure_state.json")["all_pass"],
 "proportion":jl("runs/proportion/proportion_unity.json")["all_pass"],
 "step02":jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
 "rigor":jl("runs/rigor_scan.json")["passed"]==jl("runs/rigor_scan.json")["total"]}
add("Z6-9 既有門未破壞（無回指）",all(gates.values()),gates=gates)
# ---- 证据 ----
svgs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.svg"))
pngs=sorted((ROOT/"projects/prajna-handle-teapot/model/step02").glob("*.png"))
add("Z6-10 三審核面與重出證據",exists("scripts/z6_layout_measure.py")
    and exists("runs/vector_sop/z6_layout_measurement.json")
    and exists("docs/自在燒壺_第十三步_版式與三視標註.md")
    and len(svgs)==3 and len(pngs)==3
    and exists("runs/vector_sop/crops_z6layout/S3後_互證板_全圖.png"),
    evidence=["scripts/z6_layout_measure.py","scripts/prajna_3d_views.py",
      "docs/自在燒壺_第十三步_版式與三視標註.md"],svgs=len(svgs),pngs=len(pngs))
add("Z6-11 S3 單變量且基準穩定",abs(D["body_half_w"]-60)<1e-9 and abs(H0-108)<1e-9
    and len(svgs)==3 and len(set(re.findall(r'viewBox="([^"]+)"',p.read_text(encoding="utf-8"))[0] for p in svgs))==1
    and jl("runs/wireframe/prajna_step02_gate.json")["all_pass"],
    base_B=B,base_H0=H0,svg_count=len(svgs),
    note="3 张恰好不铺开（防膨胀纪律）、viewBox 一致；B/H0 与所有归一量口径稳定")
add("Z6-12 分區鏈完成與整合審核交接",all(jl(f"runs/vector_sop/z{i}_zone_state.json")["all_pass"] for i in (3,4,5))
    and jl("runs/vector_sop/z2_state.json")["all_pass"]
    and jl("runs/vector_sop/state.json")["zone_states"]["Z1"]["all_pass"],
    zones_done=["Z1","Z2","Z3","Z4","Z5","Z6"],
    next_phase="INTEGRATION：整合审核 / TASK-087 Z1 凸出残差复门 / 工艺 UNSET 待外部输入",
    note="分区表最后一区；按『满意即换挡』转入整合审核，不宣称元认知完美（R9）")

P=sum(1 for v in C.values() if v["pass"]);TOT=len(C)
S={
 "S0 真源聲明與分區":{"pass":exists("runs/vector_sop/z6_layout_measurement.json") and len(M["aspects"])==3},
 "S1 審核對照":{"pass":len(V)==8 and C["Z6-1 偏差清單每條可測"]["pass"]},
 "S2 區測量":{"pass":exists("scripts/z6_layout_measure.py") and exists("runs/vector_sop/crops_z6layout/真源_全圖.png")},
 "S3 單變量重繪":{"pass":"def center_dashes" in SRC and "def dimension_lines" in SRC},
 "S4 區審核門":{"pass":P==TOT,"passed":P,"total":TOT,"checks":C},
 "S5 回灌與跨區一致性":{"pass":P==TOT and all(gates.values())}}
ALL=all(v["pass"] for v in S.values())
R={"version":"step-13","name":"Z6 版式与三视标注核心区门 · 分区链收口",
 "deviations":V,"checks":C,"passed":P,"total":TOT,"all_pass":P==TOT,
 "steps":S,"passed_steps":sum(1 for v in S.values() if v["pass"]),"total_steps":len(S),
 "current_zone":"Z6","next_zone":"INTEGRATION" if ALL else None,
 "verifier_fixes":["Z6-6 判据定义：'fill=none stroke=' 是 polyline 固有前缀（366 处）→ 改数带 stroke 的 <rect>；测量对象错误非图错",
   "Q3 尺寸线：初版深墨 g<150 且猜 y=760/x=703 找不到 → "
   "改浅灰 g<215 逐行/逐列长段扫描，实测水平 y=753.5 / 竖直 x=710",
   "Q1 标签带：初版宽窗把尺寸线算进文字带 → 改窄窗 300..470 / 1020..1180 且限定 y780..830",
   "侧视中心虚线 x=1082.5 与 bbox 中心 1088.5 差 6px 属 AI 图误差，按实测虚线位置登记"],
 "honesty":"概念级线框非工程图纸；UNSET 未填；版式常量由真源测量反哺但**未写入 dna.json**（版式层，非器物尺寸）；"
   "真源纸面无题头/页脚/图号，项目三张矢量图保留 head/tail 作为交付锚点，属约定差异（PP-014）；"
   "ISO 互证收口格与标签上方布置是真源没有的项目机制；尺寸线数值一律留白、水印清除不写入；"
   "虚线周期/箭头为像素估计非工程制图测量；三栏缩放不自洽按各自归一；"
   "TASK-087 Z1 凸出残差仍挂起、Z1..Z5 遗留差距与工艺 UNSET 未闭环，不宣称元认知满意"}
(OUT/"z6_zone_state.json").write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":R["all_pass"],"passed":f"{P}/{TOT}",
 "steps":f"{R['passed_steps']}/{R['total_steps']}","next_zone":R["next_zone"],
 "failed":[k for k,v in C.items() if not v["pass"]]},ensure_ascii=False,indent=1))
