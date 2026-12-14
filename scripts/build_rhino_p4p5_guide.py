# -*- coding: utf-8 -*-
"""step-20 · Rhino P4 壶把 + P5 壶盖/钮/气孔 逐命令实操口径
数值由 dna.json 与 prajna_3d_views.py 几何实测导出（概念推定，非工程尺寸）。
模板第5条三项 Sweep2 选项在 P4 正式落地；覆盖式/嵌入式不假设；UNSET 不填。
复跑：python3 scripts/build_rhino_p4p5_guide.py
"""
import base64, io, json, math, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
D=G.D
import numpy as np

def emb(p,maxw=980,q=76):
    im=Image.open(ROOT/p).convert("RGB")
    if im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    b=io.BytesIO();im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode("ascii"),round(len(b.getvalue())/1024,1)

SECS=[]
def sec(id_,title,steps,cmds,params,check,errs):
    SECS.append(dict(id=id_,title=title,steps=steps,cmds=cmds,params=params,check=check,errs=errs))

H=G.HANDLE;K=np.concatenate(G.KNOB)
HZ_TOP=float(H[:,2].max());HZ_BASE=float(D["handle_base_z"])
CIR=[(round(c[0,2],3),round((c[:,0].max()-c[:,0].min())/2,3)) for c in G.CIRCLES]

sec("0","本轮口径（三条不自行假设，延续 step-18/19）",[
 "**参数不假设**：全部数值由 `dna.json` 与 `prajna_3d_views.py` 几何<b>实测导出</b>，"
 "逐项标「概念推定 · 非工程尺寸」；不是新填的器物尺寸。",
 "**形制不假设**：模板壶盖「嵌入式 / 覆盖式」未点名 → P5 给<b>两条独立做法</b>，"
 "不替你选；项目口径为嵌入式 + 珠钮 + 气孔，标为当前有效真源口径但不强制。",
 "**命令不编造**：中文菜单路径与对话框选项名随 Rhino 版本有差异处标「需试错验证」。"
 "模板第 <b>5</b> 条的三项 `Sweep2` 选项在 <b>P4 正式落地</b>（step-19 已在 P3 显式排除串用）。",
 "**分工登记**：线描表现层（`vector_grip_rings=34`、俯视 33 圈、侧视 33 条、叶形/涡卷）"
 "属矢量图层，<b>不进 NURBS 本体</b>；网格层 `grip_rings=8` 受 Nyquist 约束（v2.3.0 R27）。"
 "两层不构成文字层矛盾，与 step-16 口径一致。",
],[],
 [f"提梁半跨 {D['handle_span_half']}、拱高 {D['handle_rise']}、基高 {HZ_BASE}、实测拱顶 {HZ_TOP:.3f}",
  f"四环 {CIR}；珠钮球心 {D['knob_z']} / r {D['knob_r']}（实测顶 {float(K[:,2].max()):.3f}）",
  f"气孔 r {D['lid_vent_hole_r']} / dx {D['lid_vent_hole_dx']}（概念推定，非 UNSET 项）",
  "阶数延续 5 阶 6 点（模板允许集合内自决）"],
 ["数值与 dna.json / 几何逐键一致","P4 三项 Sweep2 选项已落地","P3 未串用这三项","需试错验证项已标出"],
 ["模板壶身高/直径/壁厚未逐项填写 → 沿用项目概念口径；若给工业级尺寸，P4/P5 全部坐标须重算。",
  "覆盖式 vs 嵌入式未点名 → 给两条做法，不做选择。"])

sec("P4","P4 · 壶把：Sweep2 提梁（逐命令）",[
 f"<b>1 造两条轨道</b>：项目为<b>提梁</b>，与壶身上下两点衔接。用 `Curve` 在 Y=0 平面画拱形两轨，"
 f"实测 `HANDLE` 64 点：起点 (−{D['handle_span_half']}, 0, {HZ_BASE})、"
 f"实测拱顶 z≈{HZ_TOP:.3f}、终点 (+{D['handle_span_half']}, 0, {HZ_BASE})；"
 f"抛物线/椭圆拱的曲率由 `handle_rise={D['handle_rise']}` 与半跨约束，`Rebuild` 到 5 阶 6 点。",
 "<b>2 造断面</b>：模板要求<b>截面从椭圆渐变到圆</b>。用 `Ellipse` 画起始椭圆断面、"
 "`Circle` 画末端圆断面，中间可 `Loft`/`InterpCrv` 补 2–3 个渐变断面；"
 "断面起始点方向必须一致，否则 Sweep2 会扭转。",
 "<b>3 核交叉</b>：`Intersect` 确认每个断面平面同时切到两轨。",
 "<b>4 扫掠（模板第 5 条正式落地）</b>：`Sweep2`（曲面 > 扫掠 2 条路径）"
 "<b>保持高度 = 关、精确匹配 = 开、造型 = 放松</b>；三项选项名/位置需试错验证。"
 "先选 2 轨 → 再依序选断面。",
 f"<b>5 挂耳衔接</b>：`BlendSrf` 在提梁与挂耳之间做 G2；"
 f"挂耳本体概念口径 `lug_ring_r={D['lug_ring_r']}` / `lug_tube_r={D['lug_tube_r']}`，"
 f"叶形比 `vector_lug_leaf_ratio={D['vector_lug_leaf_ratio']}` 属矢量表现层，不进 NURBS。",
 "<b>6 复核</b>：`EdgeContinuity` 读 G2；`CurvatureGraph` 峰值差 >20% 回 P6 修线；"
 "`Zebra` 预扫一遍断面渐变处，禁止高光抖动（正式三联检在 P9）。",
],[
 ("Curve","曲线 > 控制点曲线","Y=0 平面画拱形两轨；实测 HANDLE 64 点"),
 ("Rebuild","编辑 > 重建","5 阶 6 点"),
 ("Ellipse / Circle","曲线 > 椭圆 / 圆","起始椭圆 → 末端圆渐变断面"),
 ("Loft / InterpCrv","曲面 > 放样 / 曲线 > 内插点曲线","补渐变断面，需试错验证"),
 ("Intersect","曲线 > 曲线/曲面交集","断面同时切到两轨"),
 ("Sweep2","曲面 > 扫掠 2 条路径","保持高度=关 / 精确匹配=开 / 造型=放松"),
 ("BlendSrf","曲面 > 混接曲面","提梁↔挂耳 Curvature(G2)、加入断面"),
 ("DupEdge","曲线 > 从物件建立曲线 > 复制边缘","取挂耳衔接边"),
 ("EdgeContinuity","分析 > 曲面 > 边缘连续性","读 G2"),
 ("Zebra","分析 > 曲面 > 斑马纹","预扫断面渐变处；密度 20–30"),
],[
 f"实测：起点 (±{D['handle_span_half']}, 0, {HZ_BASE})、拱顶 {HZ_TOP:.3f}、半跨 {D['handle_span_half']}、拱高 {D['handle_rise']}",
 "Sweep2：保持高度=关 / 精确匹配=开 / 造型=放松（模板第 5 条）",
 f"管径概念口径：藤编段 grip_tube_r={D['grip_tube_r']}、裸露段 handle_tube_r={D['handle_tube_r']}",
 f"挂耳 {D['lug_ring_r']}/{D['lug_tube_r']}；叶形/涡卷为矢量表现层不进本体",
 "线描 34 环 vs 网格 8 圈（Nyquist 分工），不构成矛盾",
],[
 "Intersect 证实断面同时切到两轨",
 "Sweep2 三项选项已按模板落地",
 "断面起始点方向一致、曲面无扭转无自交",
 "衔接边界 EdgeContinuity 读数 G2",
],[
 "造型=放松后曲面扭转 → 减断面数量或统一断面起始点（需试错验证）",
 "精确匹配=开导致失败 → 检查两轨端点是否对齐",
 "高光带抖动 → 检查断面 CV 分布，回 Rebuild 统一阶数",
 "把线描 34 环当成 NURBS 本体环数 → 违反 Nyquist 分工登记，网格层仍为 8 圈",
])

sec("P5","P5 · 壶盖 / 盖钮 / 气孔（逐命令）",[
 f"<b>1 盖座四环</b>：实测 `CIRCLES` 四环 = 盖板下沿 / 上沿 / 粗圈 / 内圈，"
 f"数值 {CIR}（概念推定 mm）。用 `Circle` 按各 z/半径画，`Loft` 分层放样出盖板。",
 "<b>2 嵌入式 / 覆盖式 两条做法（不假设，给并列命令）</b>："
 "<b>嵌入式</b>（项目当前有效真源口径）：`OffsetSrf` 由盖座向内偏移出止口配合面 → "
 "`MatchSrf` 修盖↔身边界到 <b>Tangency (G1)</b>；"
 "<b>覆盖式</b>：盖板外沿直接 `Loft`/`Revolve` 覆盖身口，`FilletEdge` 倒盖沿，"
 "连续性目标仍 G1。止口间隙 <b>UNSET</b>，不填；需工艺方给公差后才有数值。",
 f"<b>3 珠钮</b>：项目为<b>整球经纬</b>（`KNOB` 实测 15 条线、包围 "
 f"x±{D['knob_r']} / z {float(K[:,2].min()):.3f}~{float(K[:,2].max()):.3f}）。"
 f"`Sphere`（实体 > 球体）中心 (0,0,{D['knob_z']})、半径 {D['knob_r']}；"
 "或 `Revolve` 用半圆母线绕 Z 轴（珠钮是回转体，此处 `Revolve` 合法，与 P1 禁纯旋转不冲突）。",
 f"<b>4 气孔</b>：概念口径 `lid_vent_hole_r={D['lid_vent_hole_r']}`、"
 f"dx={D['lid_vent_hole_dx']}、z={D['lid_vent_hole_z']}（气孔直径这项<b>已有概念值</b>，"
 "非 UNSET；但属概念推定，非工程公差）。`Cylinder` 造柱 → `BooleanDifference` 差集；"
 "若盖板尚为曲面，先 `Cap`（实体 > 加盖）成实体再布尔。",
 "<b>5 分级复核</b>：`EdgeContinuity` 盖面 G1；壶底与内部 G0（P8 口径）。"
 "`ShowEdges` 查外露边、`Dir` 统法向、`CurvatureAnalysis` 查曲率 —— 完整三件事在 P7 抽壳前再做一次。",
],[
 ("Circle","曲线 > 圆","四环按实测 z / 半径"),
 ("Loft","曲面 > 放样","盖板分层断面；嵌入式/覆盖式共用"),
 ("OffsetSrf","曲面 > 偏移曲面","嵌入式止口配合面；距离 UNSET，需试错验证"),
 ("MatchSrf","曲面 > 匹配曲面","盖↔身 Tangency(G1)"),
 ("Revolve","曲面 > 旋转成形","珠钮半圆母线绕 Z 轴（回转体合法用）"),
 ("Sphere","实体 > 球体","中心 (0,0,114.52)、半径 6.491"),
 ("Cap","实体 > 加盖","需试错验证：盖板曲面→实体"),
 ("Cylinder","实体 > 圆柱体","气孔柱 r=1.439 / dx=10.36"),
 ("BooleanDifference","实体 > 布尔运算 > 差集","气孔"),
 ("FilletEdge","实体 > 边缘圆角 > 边缘圆角","覆盖式盖沿倒角"),
 ("EdgeContinuity","分析 > 曲面 > 边缘连续性","盖 G1 / 内部 G0"),
],[
 f"四环实测 {CIR}（概念推定）",
 f"盖座 z={D['lid_seat_z']} / r={D['lid_seat_r']}、盖顶 z={D['lid_top_z']}、内圈 r={D['lid_inner_r']}",
 f"珠钮球心 {D['knob_z']} / r {D['knob_r']}；实测顶 {float(K[:,2].max()):.3f}",
 f"气孔 r {D['lid_vent_hole_r']} / dx {D['lid_vent_hole_dx']} / z {D['lid_vent_hole_z']}（概念推定）",
 "壶盖连续性 G1；壶底与内部 G0",
 "止口间隙、收缩率、烧成公差 = UNSET，不填",
],[
 "四环半径与 dna.json 逐键一致",
 "盖↔身 EdgeContinuity 读数 G1",
 "珠钮为整球（非半球）、中心与半径实测一致",
 "UNSET 项未被悄悄填值",
],[
 "止口干涉 → OffsetSrf 距离过大，回退并等工艺公差",
 "气孔布尔失败 → 盖板仍是曲面，先 Cap 成实体",
 "盖面读到 G2 而非 G1 → MatchSrf 选了 Curvature，改 Tangency（需试错验证）",
 "珠钮用 Revolve 被误判违反 P1 → 说明：P1 禁的是「壶身纯旋转敷衍」，珠钮本就是回转体，合法",
])

def tbl(rows,heads):
    return "<table><thead><tr>"+"".join(f"<th>{h}</th>" for h in heads)+"</tr></thead><tbody>"+\
      "".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rows)+"</tbody></table>"

parts=[];md=["# Rhino P4 壶把 + P5 壶盖/钮/气孔 · 逐命令实操口径（step-20）","",
"> 数值由 `dna.json` 与 `prajna_3d_views.py` 实测导出（概念推定 · 非工程尺寸）；"
"模板第 5 条三项 Sweep2 选项在 P4 正式落地；覆盖式/嵌入式不假设；UNSET 不填。",""]
for s in SECS:
    parts.append(f'<h2 id="{s["id"]}">{s["title"]}</h2>')
    parts.append('<ol class="steps">'+''.join(f"<li>{x}</li>" for x in s["steps"])+"</ol>")
    md+=["## "+s["title"],""]+[f"{i+1}. {re.sub(r'<[^>]+>','',x)}" for i,x in enumerate(s["steps"])]+[""]
    if s["cmds"]:
        parts.append("<h3>命令 / 中文菜单 / 关键选项</h3>"+tbl([(f'<code>{a}</code>',b,c) for a,b,c in s["cmds"]],["英文命令","中文菜单路径","数值 / 选项"]))
        md+=["| 英文命令 | 中文菜单 | 数值/选项 |","|---|---|---|"]+[f"| `{a}` | {b} | {c} |" for a,b,c in s["cmds"]]+[""]
    parts.append("<h3>关键参数</h3><ul>"+"".join(f"<li>{x}</li>" for x in s["params"])+"</ul>")
    md+=["**关键参数**"]+[f"- {x}" for x in s["params"]]+[""]
    parts.append("<h3>检查点</h3><ul>"+"".join(f"<li>{x}</li>" for x in s["check"])+"</ul>")
    md+=["**检查点**"]+[f"- {x}" for x in s["check"]]+[""]
    parts.append('<h3 class="err">排错</h3><ul>'+"".join(f"<li>{x}</li>" for x in s["errs"])+"</ul>")
    md+=["**排错**"]+[f"- {x}" for x in s["errs"]]+[""]

# 提梁实测采样表
idx=[0,4,8,12,16,20,24,28,31,32,36,40,44,48,52,56,60,63]
rows=[(str(i),f"{float(H[i,0]):.3f}",f"{float(H[i,2]):.3f}") for i in idx]
parts.append('<h2 id="rail">附 · 提梁实测采样点（概念推定 mm，Y=0）</h2>'+tbl(rows,["采样 #","x","z"]))
md+=["## 附 · 提梁实测采样点","","| # | x | z |","|---|---|---|"]+[f"| {r[0]} | {r[1]} | {r[2]} |" for r in rows]+[""]

IMGS=[("手把升级改前/改后对照 · P4 表现层口径","runs/integration/handle_upgrade/手把升級_改前改後對照.png"),
 ("新真源升级改前/改后对照 · 侧视四要素","runs/integration/new_truth/新真源升級_改前改後對照.png"),
 ("三视与三维互证板 · 俯视直带 / 侧视圆口","projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.png"),
 ("三维拓扑线框 · 提梁三态与挂耳","projects/prajna-handle-teapot/model/step02/02_三維_拓撲線框.png")]
figs=[];kb=0
for cap,p in IMGS:
    d,k=emb(p);kb+=k
    figs.append(f'<figure><img src="{d}" alt="{cap}"/><figcaption>{cap}<span class="kb">内嵌 {k} KB</span></figcaption></figure>')

VERIFY=["Sweep2 三项选项名与位置","Loft/InterpCrv 补渐变断面","OffsetSrf 距离","Cap 菜单名",
 "MatchSrf Tangency 选项","Zebra 条纹方向与宽度选项","NetworkSrf 边缘连续性选项名",
 "ShowEdges / Sphere / BooleanDifference 中文菜单层级"]

HTML=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Rhino P4 壺把 + P5 壺蓋/鈕/氣孔 · 逐命令實操口徑</title><style>
:root{{--ink:#1d2b2a;--cyan:#1f7a86;--gold:#a8792c;--paper:#f7f4ec;--line:#d9d2c2}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:system-ui,-apple-system,"WenQuanYi Micro Hei","PingFang SC",sans-serif;line-height:1.8}}
header{{background:#0d1b1c;color:#e8f4f2;padding:28px 18px;border-bottom:3px solid var(--cyan)}}
h1{{margin:0;font-size:22px;letter-spacing:1px}}.sub{{color:#8fc6cd;font-size:13px;margin-top:6px}}
nav{{position:sticky;top:0;background:rgba(247,244,236,.97);border-bottom:1px solid var(--line);padding:8px;display:flex;gap:5px;flex-wrap:wrap;font-size:12px;z-index:9}}
nav a{{color:var(--cyan);text-decoration:none;border:1px solid var(--line);border-radius:4px;padding:3px 7px}}
main{{max-width:980px;margin:0 auto;padding:6px 16px 60px}}
h2{{font-size:19px;margin:32px 0 10px;padding-left:10px;border-left:4px solid var(--cyan)}}
h3{{font-size:15px;color:var(--cyan);margin:16px 0 6px}}h3.err{{color:var(--gold)}}
ol.steps{{font-size:14px;padding-left:22px}}ol.steps li{{margin:8px 0}}
code{{background:#ece8dd;padding:1px 5px;border-radius:3px;font-size:12px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:#fff}}
th,td{{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}}
th{{background:#eaf1ef}}tr:nth-child(even) td{{background:#fbfaf6}}
ul{{padding-left:20px;font-size:13.5px}}li{{margin:4px 0}}
figure{{margin:18px 0;background:#0d1b1c;border-radius:8px;overflow:hidden}}
figure img{{display:block;width:100%;height:auto}}figcaption{{color:#cfe6e6;padding:9px 13px;font-size:12px}}
.kb{{float:right;color:#7fa8a8;font-size:11px}}
.note{{background:#f0ece0;border-left:4px solid var(--gold);padding:12px 15px;font-size:13px;border-radius:0 6px 6px 0}}
footer{{background:#0d1b1c;color:#8fc6cd;padding:20px;font-size:12px;text-align:center}}</style></head><body>
<header><h1>Rhino P4 壺把 + P5 壺蓋/鈕/氣孔 · 逐命令實操口徑</h1>
<div class="sub">step-20｜資深 Rhino 工業設計師視角｜模板第 5 條三項 Sweep2 選項正式落地・G1 壺蓋・UNSET 不填</div></header>
<nav><a href="#0">口徑</a><a href="#P4">P4</a><a href="#P5">P5</a><a href="#rail">提梁實測</a><a href="#fig">圖證</a></nav>
<main>
<div class="note"><b>本輪「繼續」的處置</b>：按 step-19 承諾展開 P4 + P5 —
<b>模板第 5 條「保持高度=关 / 精确匹配=开 / 造型=放松」在 P4 正式落地</b>（step-19 已在 P3 顯式排除串用）。
三條不假設照舊：參數標概念推定、嵌入式/覆蓋式給兩條做法不裁決、版本差異標需試錯驗證。
另補一處高發混淆：<b>P1 禁的是「壺身純旋轉敷衍」，珠鈕本就是迴轉體，P5 用 <code>Revolve</code> 合法</b>。</div>
{"".join(parts)}
<h2 id="fig">附 · 圖證（全部內嵌）</h2>{"".join(figs)}
<div class="note"><b>需試錯驗證彙總</b>：{" · ".join(VERIFY)}。
以上不編造，按你本機 Rhino 版本核對後再固化。<br/>
<b>誠實邊界</b>：概念推定非工程尺寸；止口間隙、收縮率、燒成公差 UNSET 未填；
線描 34 環與網格 8 圈為兩層分工、非矛盾；本輪交付指導口徑，非可加工 NURBS 工程曲面；
壺嘴 A/B 形制仍待點名（TASK-093）。</div>
</main><footer>萬有靈助 · 器物造像｜step-20｜單文件零外鏈，可離線雙擊</footer></body></html>"""

external=re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\'](https?://[^"\']+)',HTML)
assert not external,f"external_resource_refs: {external}"
OUT=ROOT/"rhino_p4p5.html";OUT.write_text(HTML,encoding="utf-8")
(ROOT/"docs"/"Rhino_P4P5_實操口徑.md").write_text("\n".join(md),encoding="utf-8")
print(json.dumps({"html":str(OUT),"bytes":OUT.stat().st_size,"sections":len(SECS),
 "embedded_images":len(IMGS),"embedded_kb":round(kb),"external_resource_refs":0,
 "handle_apex_z":round(HZ_TOP,3),"circles":CIR},ensure_ascii=False,indent=1))
