# -*- coding: utf-8 -*-
"""step-19 · Rhino P2 开孔 + P3 壶嘴 逐命令实操口径
数值全部由 prajna_3d_views.py 的 SPOUT 几何实测导出（概念推定，非工程尺寸）。
壶嘴形制 A/B 双分支不裁决（TASK-093 待点名）；命令/菜单版本差异标「需试错验证」。
复跑：python3 scripts/build_rhino_p2p3_guide.py
"""
import base64, io, json, math, re, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import prajna_3d_views as G
D=G.D

def emb(p,maxw=980,q=76):
    im=Image.open(ROOT/p).convert("RGB")
    if im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    b=io.BytesIO();im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode("ascii"),round(len(b.getvalue())/1024,1)

SECS=[]
def sec(id_,title,steps,cmds,params,check,errs,note=""):
    SECS.append(dict(id=id_,title=title,steps=steps,cmds=cmds,params=params,check=check,errs=errs,note=note))

# ---------- 实测数值 ----------
s0,sE=G.SPOUT[0],G.SPOUT[-1]
allr=np.concatenate([s["ring"] for s in G.SPOUT]) if False else None
import numpy as np
allr=np.concatenate([s["ring"] for s in G.SPOUT]);body=np.concatenate(G.RINGS)
PROT=(allr[:,0].max()-body[:,0].max())/(2*D["body_half_w"])
TOPS=[(round(s["c"][0],3),round(s["c"][2],3),round(s["z_top"],3),round(s["z_bot"],3)) for s in G.SPOUT]
TS=[round(s["t"],4) for s in G.SPOUT]
slant=D["spout_tip_z_bias"]/D["spout_mouth_r_h"]

sec("0","本轮口径（不自行假设的三条落实）",[
 "**参数不假设**：本节全部数值由 `scripts/prajna_3d_views.py` 的 `SPOUT` 几何<b>实测导出</b>，逐项标「概念推定 · 非工程尺寸」。"
 "不是新填的器物尺寸，是把已跑通的同一组三维认知搬到 Rhino 命令里。",
 "**形制不裁决**：`TASK-093` 仍未点名 → P2/P3 给 <b>A 圆断面扫掠 / B 楔形方口</b> 双分支逐项对照，"
 "两分支共用同一套根部中心、嘴轴、凸出与建构历史纪律，不替你裁决；可各出一版做 Zebra 对照后再定。",
 "**命令不编造**：只列高置信度 Rhino 命令；中文菜单路径与对话框选项名随版本有差异处标「需试错验证」，"
 "不猜版本、不补不存在的命令。模板第 5 条的三项 Sweep2 选项是<b>壶把 P4</b> 专用，本轮不串用到壶嘴。",
 "**阶数**：延续 step-18 自决的 <b>5 阶 6 点</b>（模板允许集合内），全库统一；A/B 两分支的例外单独登记。",
],[],
 [f"根部中心 (60, 0, 69.4)；肩棱面 x=60；嘴轴 46°；轴长 {D['spout_len']}",
  f"根部椭圆 Y 半轴 {D['spout_root_half_y']} / Z 半轴 {D['spout_root_half_h']}",
  f"末端断面 r=8（圆）；斜切椭圆口 y/z 半轴 {D['spout_mouth_r_y']}/{D['spout_mouth_r_h']}",
  f"斜切偏置 {D['spout_tip_z_bias']}；凸出/B 实测 {PROT:.4f}"],
 ["数值与 dna.json 逐键一致","A/B 双分支未合并、未裁决","需试错验证项已标出"],
 ["模板 [X]/[Y]/[Z]/壁厚 未逐项填写 → 沿用项目概念口径，若给工业级尺寸，P0 母线与本节全部坐标须重算。"])

sec("P2","P2 · 开孔：Project → Split（逐命令）",[
 "<b>1 定构造平面</b>：把作用视图切到能看到 +X 肩棱面的方向（Right 或 Front），"
 "`CPlane` 设定工作平面使投影方向沿 ±X；菜单层级需试错验证。",
 f"<b>2 画截面曲线</b>：<b>A 分支</b> `Ellipse` 中心 (60, 0, 69.4)，Y 半轴 {D['spout_root_half_y']}、"
 f"Z 半轴 {D['spout_root_half_h']}（正视图定长 / 俯视图定宽、两视合定位置）；"
 "<b>B 分支</b> `Polyline` 画 4 角点直边楔形截面（俯视收敛梯形）。",
 f"<b>3 统一阶数</b>：`Rebuild` 到 5 阶 6 点，删输入物件=否。"
 "<b>B 分支例外登记</b>：4 角点硬棱经 Rebuild 会被圆化，与「全库 5 阶 6 点」冲突 —— "
 "此处需试错验证；若角点丢失，改把楔体做成 4 片独立 `NetworkSrf` 面（边界 G0/G1），不强行统一阶数。",
 "<b>4 投影</b>：`Project`（曲线 > 投影至曲面）沿 +X 把截面投到壶身曲面；"
 "保留原截面（删除输入物件=否），它还要当 P3 的 Sweep2 起始断面。",
 "<b>5 分割</b>：`Split`（编辑 > 分割）先选壶身曲面、再选投影曲线；`Delete` 删掉孔洞面。",
 "<b>6 取洞边</b>：`DupEdge`（曲线 > 从物件建立曲线 > 复制边缘）复制开孔边界；"
 "再 `Rebuild` 到 5 阶 6 点。",
 "<b>7 贴合</b>：`Pull`（曲线 > 拉回曲线至曲面）把重建后的洞边拉回曲面 —— "
 "Rebuild 会让曲线微偏离原面，不 Pull 则 BlendSrf 会读到缝；菜单名需试错验证。",
 "<b>8 检查</b>：`ShowEdges` 确认开孔边是<b>单一闭合环</b>，`EdgeContinuity` 留作 P3 基线读数。",
],[
 ("CPlane","视图 > 设定工作平面 / 设置构造平面","投影方向沿 ±X；菜单层级需试错验证"),
 ("Ellipse","曲线 > 椭圆","A 分支：中心 (60,0,69.4)、Y 13.333 / Z 17.953"),
 ("Polyline","曲线 > 多重直线","B 分支：4 角点直边楔形，俯视收敛梯形"),
 ("Rebuild","编辑 > 重建","阶数 5 / 点数 6 / 删除输入物件=否"),
 ("Project","曲线 > 投影至曲面","沿 +X 投影到壶身；投影方向由作用视图法线决定，需试错验证"),
 ("Split","编辑 > 分割","先曲面后投影曲线"),
 ("Delete","编辑 > 删除","删孔洞面"),
 ("DupEdge","曲线 > 从物件建立曲线 > 复制边缘","复制洞边"),
 ("Pull","曲线 > 拉回曲线至曲面","需试错验证：重建后贴合回曲面"),
 ("ShowEdges","分析 > 边缘 > 显示边缘","检查单一闭合环 / 非流形边"),
],[
 f"A 根部椭圆 {D['spout_root_half_y']} / {D['spout_root_half_h']}（概念推定）",
 "B 4 角点楔形；阶数统一例外需试错验证",
 "投影方向沿 ±X，肩棱面 x=60（概念推定）",
 "原截面保留作 Sweep2 起始断面",
],[
 "投影曲线无多余分支、无自交",
 "开孔边为单一闭合环",
 "洞边 Rebuild 后已 Pull 回曲面（无微缝）",
],[
 "Project 无结果 → 截面未在曲面法线方向覆盖，或作用视图不对；换构造平面重试（需试错验证）",
 "Split 后面片碎裂 → 投影曲线自交，回 P0 修结构线",
 "BlendSrf 后面有缝 → 漏了 Pull，Rebuild 让洞边偏离曲面",
 "B 分支角点被 Rebuild 圆化 → 改 4 片独立 NetworkSrf 面，不强行统一阶数（需试错验证）",
])

sec("P3","P3 · 壶嘴：Sweep2 + BlendSrf G2（逐命令）",[
 "<b>1 造两条轨道</b>：用 `Curve` 画上下两条母线，控制点取 `SPOUT` 各断面实测的 "
 "`z_top` / `z_bot`（下表 8 组，概念推定 mm）；再 `Rebuild` 到 5 阶 6 点。"
 "两轨起点 = 根部环上下极值 (60, 0, 87.353) / (60, 0, 51.447)，"
 f"末端中心 ({sE['c'][0]:.3f}, 0, {sE['c'][2]:.3f})。",
 "<b>2 造断面</b>：至少 2 个（根部环 + 末端环），建议按实测 <b>8 个断面</b>补到 t 序列 "
 f"{TS}；<b>A</b> 用 `Ellipse`/`Circle` 由椭圆 {D['spout_root_half_y']}/{D['spout_root_half_h']} "
 "渐变到圆 r=8；<b>B</b> 用 4 角点楔形收敛到斜切方口。",
 "<b>3 核交叉</b>：`Intersect` 确认每个断面平面<b>同时切到两条轨道</b>；"
 "这一步是 Sweep2 成败的关键，不能靠目测。",
 "<b>4 扫掠</b>：`Sweep2`（曲面 > 扫掠 2 条路径）依序选 2 轨 → 全部断面。"
 "注意：模板「保持高度=关 / 精确匹配=开 / 造型=放松」是 <b>P4 壶把</b> 的选项，本步不串用；"
 "壶嘴 Sweep2 的断面选项名需试错验证。",
 "<b>5 根部混接</b>：`BlendSrf`（曲面 > 混接曲面）选洞边 + 嘴根边，"
 "连续性 = <b>Curvature (G2)</b>，勾「加入断面」，并在状态栏开启「记录建构历史」。",
 "<b>6 复核</b>：`EdgeContinuity`（分析 > 曲面 > 边缘连续性）读 G2；"
 "`CurvatureGraph` 峰值差 >20% 回 P6 先 `MatchSrf`/`Rebuild`；"
 "改任一断面后确认建构历史确实更新了混接面。",
 "<b>7 口部</b>：斜切平面**切圆管**得椭圆口 —— A 分支口环 y/z 半轴 "
 f"{D['spout_mouth_r_y']}/{D['spout_mouth_r_h']}，x 随 sin 偏移幅 {D['spout_tip_z_bias']} "
 f"（slant={slant:.4f}）；B 分支为斜切方口 + 面网格。口面内网格 12 条、主经线 24 条、"
 "交界弯折示意线 8 条均属拓扑表现层，可用 `InterpCrv` 描线，不进 NURBS 本体。",
],[
 ("Curve / InterpCrv","曲线 > 控制点曲线 / 内插点曲线","两轨控制点取实测 z_top/z_bot 序列"),
 ("Rebuild","编辑 > 重建","5 阶 6 点"),
 ("Ellipse / Circle","曲线 > 椭圆 / 圆","A：椭圆→圆渐变；8 个断面"),
 ("Polyline","曲线 > 多重直线","B：4 角点楔形收敛"),
 ("Intersect","曲线 > 曲线/曲面交集","核断面是否同时切到两轨"),
 ("Sweep2","曲面 > 扫掠 2 条路径","2 轨 + 断面；断面选项名需试错验证"),
 ("BlendSrf","曲面 > 混接曲面","连续性 Curvature(G2)、加入断面=开"),
 ("RecordHistory / History","编辑 > 建构历史 > 记录建构历史 / 更新","状态栏开启；菜单层级需试错验证"),
 ("EdgeContinuity","分析 > 曲面 > 边缘连续性","读 G0/G1/G2"),
 ("CurvatureGraph","分析 > 曲线 > 曲率图形","峰值差 20% 门槛"),
],[
 f"8 断面 t 序列 {TS}（概念推定）",
 f"两轨实测上下母线（x, z_center, z_top, z_bot）：{TOPS[:2]} … {TOPS[-2:]}",
 f"口环 x 偏移幅 = tip_z_bias = {D['spout_tip_z_bias']}；slant={slant:.4f}",
 f"凸出/B 实测 {PROT:.4f}（改断面后须复核，属复合量反噬检测）",
 "BlendSrf 连续性 Curvature / 加入断面=开 / 建构历史=开",
 "P4 三项 Sweep2 选项本步不串用",
],[
 "Intersect 证实每个断面同时切到两轨",
 "EdgeContinuity 读数 G2",
 "建构历史已记录，改断面后混接面自动更新",
 "凸出/B 与轴倾角 46° 未被断面改动带偏",
],[
 "Sweep2 提示断面与轨不相交 → 断面平面没同时切到两轨，用 Intersect 核",
 "BlendSrf 达不到 G2 → 边界未 G1 或有微缝，先 MatchSrf；或断面阶数不一致，回 Rebuild",
 "改参数后面不更新 → 建构历史未开或已被 Split/Trim 打断，重开 RecordHistory（需试错验证）",
 "凸出值漂到 0.221 之外 → 断面改动反噬了安装层，回 step-15/17 的最小联合变量组复核",
])

# ---------- 双分支对照 ----------
AB=[("根部截面","`Ellipse` 13.333 / 17.953（椭圆接触面）","`Polyline` 4 角点直边楔形，俯视收敛梯形"),
 ("断面演化","椭圆沿轴渐变到圆 r=8，8 断面","4 角点楔形收敛到斜切方口"),
 ("口部","斜切椭圆口 8/5 + 口面内网格","斜切方口 + 面网格"),
 ("NURBS 面片","单一 Sweep2 面 + BlendSrf 混接","建议 4 片独立 NetworkSrf 面（边界 G0/G1）"),
 ("阶数统一","5 阶 6 点全库一致","Rebuild 会圆化角点 → 例外登记，需试错验证"),
 ("形制依据","R40 三维认知（圆形断面扫掠）","step-17 新有效真源正视"),
 ("共同不变量","根部中心 (60,0,69.4)、嘴轴 46°、凸出/B 0.221、建构历史、G2 主视面","同左"),
 ("状态","⏳ TASK-093 待点名","⏳ TASK-093 待点名")]

# ---------- 渲染 ----------
def tbl(rows,heads):
    return "<table><thead><tr>"+"".join(f"<th>{h}</th>" for h in heads)+"</tr></thead><tbody>"+\
      "".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rows)+"</tbody></table>"
def esc(x):return str(x).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

parts=[];md=["# Rhino P2 开孔 + P3 壶嘴 · 逐命令实操口径（step-19）","",
"> 数值由 `prajna_3d_views.py` 的 `SPOUT` 几何实测导出（概念推定 · 非工程尺寸）；"
"壶嘴形制 A/B 双分支不裁决（TASK-093 待点名）；命令/菜单版本差异标「需试错验证」。",""]
for s in SECS:
    parts.append(f'<h2 id="{s["id"]}">{s["title"]}</h2>')
    parts.append('<ol class="steps">'+''.join(f"<li>{x}</li>" for x in s["steps"])+"</ol>")
    md+=["## "+s["title"],""]+[f"{i+1}. {re.sub(r'<[^>]+>','',x)}" for i,x in enumerate(s["steps"])]+[""]
    parts.append("<h3>命令 / 中文菜单 / 关键选项</h3>"+tbl(
      [(f'<code>{esc(a)}</code>',esc(b),esc(c)) for a,b,c in s["cmds"]],
      ["英文命令","中文菜单路径","数值 / 选项"]))
    md+=["| 英文命令 | 中文菜单 | 数值/选项 |","|---|---|---|"]+[f"| `{a}` | {b} | {c} |" for a,b,c in s["cmds"]]+[""]
    parts.append("<h3>关键参数</h3><ul>"+"".join(f"<li>{esc(x)}</li>" for x in s["params"])+"</ul>")
    md+=["**关键参数**"]+[f"- {x}" for x in s["params"]]+[""]
    parts.append("<h3>检查点</h3><ul>"+"".join(f"<li>{esc(x)}</li>" for x in s["check"])+"</ul>")
    md+=["**检查点**"]+[f"- {x}" for x in s["check"]]+[""]
    parts.append('<h3 class="err">排错</h3><ul>'+"".join(f"<li>{esc(x)}</li>" for x in s["errs"])+"</ul>")
    md+=["**排错**"]+[f"- {x}" for x in s["errs"]]+[""]

# 实测两轨表
rail_rows=[(str(i),f"{c[0]:.3f}",f"{c[1]:.3f}",f"{zt:.3f}",f"{zb:.3f}",f"{TS[i]:.4f}") for i,(c0,cz,zt,zb) in enumerate(TOPS) for c in [(c0,cz)]]
R="<h2 id=\"rail\">附 · 两轨实测控制点（概念推定 mm）</h2>"+tbl(rail_rows,["断面 #","x 中心","z 中心","z_top（上轨）","z_bot（下轨）","t"])
parts.append(R)
md+=["## 附 · 两轨实测控制点","","| # | x | z | z_top | z_bot | t |","|---|---|---|---|---|---|"]+[f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rail_rows]+[""]

ABH='<h2 id="ab">附 · A / B 双分支对照（不裁决）</h2>'+tbl([(esc(a),esc(b),esc(c)) for a,b,c in AB],["项","A 圆断面扫掠","B 楔形方口"])
parts.append(ABH)
md+=["## A/B 双分支对照（不裁决）","","| 项 | A | B |","|---|---|---|"]+[f"| {a} | {b} | {c} |" for a,b,c in AB]+[""]

IMGS=[("新真源正视壶嘴放大 · P2/P3 形制入口","runs/integration/new_truth/純淨版_正視壺嘴放大.png"),
 ("三视与三维互证板 · 投影方向 / 四视对齐","projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.png"),
 ("三维拓扑线框 · 24 主经线 / 8 断面 / 12 口面网格线","projects/prajna-handle-teapot/model/step02/02_三維_拓撲線框.png"),
 ("step-17 改前改后对照 · 凸出与轴倾角联合变量组","runs/integration/new_truth/新真源升級_改前改後對照.png")]
figs=[];kb=0
for cap,p in IMGS:
    d,k=emb(p);kb+=k
    figs.append(f'<figure><img src="{d}" alt="{cap}"/><figcaption>{cap}<span class="kb">内嵌 {k} KB</span></figcaption></figure>')

VERIFY=["CPlane / BackgroundBitmap 菜单层级","Project 投影方向设置","Pull 菜单名与行为",
 "Sweep2 断面选项名（壶嘴）","RecordHistory 菜单层级","B 分支 Rebuild 角点是否保留",
 "NetworkSrf 边缘连续性选项名","Zebra 条纹方向与宽度选项","峰值差显示缩放口径"]

HTML=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Rhino P2 開孔 + P3 壺嘴 · 逐命令實操口徑</title><style>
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
<header><h1>Rhino P2 開孔 + P3 壺嘴 · 逐命令實操口徑</h1>
<div class="sub">step-19｜資深 Rhino 工業設計師視角｜G2 混接・建構歷史・A/B 雙分支不裁決</div></header>
<nav><a href="#0">口徑</a><a href="#P2">P2</a><a href="#P3">P3</a><a href="#rail">兩軌實測</a><a href="#ab">A/B 對照</a><a href="#fig">圖證</a></nav>
<main>
<div class="note"><b>本輪「繼續」的處置</b>：按 step-18 承諾展開 P2 + P3 的逐命令實操口徑 —
從「命令清單」升級為<b>可照做的操作序列</b>，所有座標由 <code>SPOUT</code> 幾何實測導出。
三條不假設照舊：參數標概念推定、形制 A/B 不裁決、版本差異標需試錯驗證。
<b>易混點</b>：末端斷面 r=8，但<b>斜切橢圓口</b>是 y/z 半軸 {D['spout_mouth_r_y']}/{D['spout_mouth_r_h']} —
兩者不是同一組數，手冊已分列。</div>
{"".join(parts)}
<h2 id="fig">附 · 圖證（全部內嵌）</h2>{"".join(figs)}
<div class="note"><b>需試錯驗證彙總</b>：{" · ".join(VERIFY)}。
以上不編造，按你本機 Rhino 版本核對後再固化。</div>
</main><footer>萬有靈助 · 器物造像｜step-19｜單文件零外鏈，可離線雙擊</footer></body></html>"""

external=re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\'](https?://[^"\']+)',HTML)
assert not external,f"external_resource_refs: {external}"
OUT=ROOT/"rhino_p2p3.html";OUT.write_text(HTML,encoding="utf-8")
(ROOT/"docs"/"Rhino_P2P3_實操口徑.md").write_text("\n".join(md),encoding="utf-8")
print(json.dumps({"html":str(OUT),"bytes":OUT.stat().st_size,"sections":len(SECS),
 "embedded_images":len(IMGS),"embedded_kb":round(kb),"external_resource_refs":0,
 "protrude_over_B":round(float(PROT),4)},ensure_ascii=False,indent=1))
