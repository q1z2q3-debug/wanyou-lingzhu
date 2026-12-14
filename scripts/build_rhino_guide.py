# -*- coding: utf-8 -*-
"""step-18 · Rhino 工业级茶壶建模指导手册（P0→P9）
口径：参数取项目 dna.json 已有概念值并标「概念推定」；壶嘴形制双分支不裁决；
      命令/菜单版本差异标「需试错验证」。G-08：末尾断言 external_resource_refs == 0。
复跑：python3 scripts/build_rhino_guide.py
"""
import base64, io, json, re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
D=json.loads((ROOT/"projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
OUT_MD=ROOT/"docs"/"Rhino_工業級茶壺建模指導.md"
OUT_HTML=ROOT/"rhino_guide.html"

def emb(p,maxw=980,q=76):
    im=Image.open(ROOT/p).convert("RGB")
    if im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    b=io.BytesIO();im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode("ascii")

F1=emb("projects/prajna-handle-teapot/model/step02/01_三維軸測_線描矢量.png")
F2=emb("projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.png")

# ---------- 内容源（单一真源，md 与 html 共用） ----------
S=[]
def sec(t,body,cmds=None,params=None,check=None,errs=None):
    S.append(dict(t=t,body=body,cmds=cmds or [],params=params or [],check=check or [],errs=errs or []))

sec("0 · 口径声明（不自行假设的三种处置）","""
- **参数不假设**：全部取自项目 `projects/prajna-handle-teapot/model/dna.json`，逐项标「概念推定 · 非工程尺寸」。
  壶身高 <b>108</b>、平面 <b>120 × 123.2352</b>（`body_half_w=60` / `body_half_d=61.6176`，长宽以俯视图为准）、
  削角 <b>19.87</b>、顶点圆角 <b>12.0</b>、肩段起点 <b>81.64</b>、肩收比 <b>0.4825</b>。
  嘴轴 <b>46°</b>、轴长 <b>30.9272</b>、根部中心 <b>(60, 0, 69.4)</b>、
  根部椭圆半轴 <b>Y 13.333 / Z 17.953</b>、口部 <b>8/8</b>、斜切偏置 <b>3.3178</b>。
  盖座 <b>z=108 / r=39.226</b>、盖顶 <b>110.835</b>、珠钮 <b>6.491</b>；
  提梁半跨 <b>50</b>、拱高 <b>86</b>、基高 <b>104</b>。概念壁厚 <b>4.0 / 3.2 / 5.0</b>。
- **形制不裁决**：`TASK-093` 未点名——新有效真源正视呈「楔形四棱台 + 斜切方口 + 面网格」，
  R40 确立「圆形断面扫掠 + 斜切椭圆口」。P2/P3 给 <b>A 圆断面 / B 楔形方口</b> 双分支命令对照，
  不替你裁决；两条分支可各出一版做 Zebra 对照后再定。
- **命令不编造**：只列高置信度 Rhino 命令；中文菜单路径、对话框选项名随 Rhino 版本有差异处，
  一律标 <b>「需试错验证」</b>，不猜版本、不补不存在的命令。
- 曲线阶数：模板允许「3 阶 4 点 / 5 阶 6 点」，本手册取 <b>5 阶 6 点</b>（G2 以上更稳）作默认，
  用 `Rebuild` 可一行切到 3 阶 4 点；属允许集合内自决，已明示。
""",errs=["模板占位符 [X]/[Y]/[Z]/壁厚 未逐项填写 → 本轮用项目口径顶上并标概念推定，若你有工业级尺寸，替换后 P0 母线须重画。"])

sec("P0 · 母线与结构线规划（不动面）","""
先定坐标系、四视对齐、纵横线交叉点；<b>不急着建面</b>。
参考图用 `PictureFrame` 贴在 Top/Front/Right 三个构造平面，或 `BackgroundBitmap` 作背景缩放对齐。
用 `Curve` 画控制点母线（肩段、腹段、底段各自独立），`InterpCrv` 只用于描摹参考图上的已有墨线；
画完统一 `Rebuild` 到 <b>5 阶 6 点</b>，并用 `CurvatureGraph` 开曲率梳检查单段曲线的曲率峰。
纵横线必须<b>实际相交</b>（可用 `Intersect` 核交点），不能只在视觉上接近。
""",cmds=[
 ("PictureFrame","视图 > 图片框","放置三视参考图，锁图层"),
 ("BackgroundBitmap","视图 > 背景图","需试错验证：Rhino 8 中文菜单名可能为「背景位图」"),
 ("Curve / InterpCrv","曲线 > 控制点曲线 / 内插点曲线","母线与结构线"),
 ("Rebuild","编辑 > 重建","阶数 5、点数 6；勾选「删除输入物件」需按历史策略决定"),
 ("ChangeDegree","编辑 > 改变阶数","需试错验证：与 Rebuild 二选一，不混用"),
 ("CurvatureGraph","分析 > 曲线 > 曲率图形","开曲率梳，密度与缩放按视图调"),
 ("Intersect","曲线 > 曲线交集","核纵横线真实交点"),
 ("BlendCrv","曲线 > 混接曲线","肩段↔腹段衔接，连续性 Curvature(G2)"),
],params=["阶数 5 / 点数 6（全库统一）","壶身高 108、平面 120 × 123.2352（概念推定）",
 "肩段起点 z=81.64、削角 19.87、顶点圆角 12.0（概念推定）"],
check=["所有曲线 Rebuild 后阶数一致","纵向/横向结构线交点由 Intersect 证实存在","曲率梳无孤立尖峰"],
errs=["曲率梳出现尖峰 → 多半是 InterpCrv 内插过密，改 Curve 控制点曲线后 Rebuild",
 "纵横线看着相交但 NetworkSrf 报错 → 用 Intersect 核，容差内对齐后再建面"])

sec("P1 · 壶身（NetworkSrf，不用 Revolve 敷衍）","""
用 <b>纵横线交叉</b> 的 `NetworkSrf` 拉主体；边缘连续性选项按需选 Position/Tangency/Curvature
（需试错验证：对话框选项名随版本）。八棱削角 + 斜收肩不是回转体，正是 NetworkSrf 的适用场景。
`MatchSrf` 把相邻面的边界修到 G2，再用 `Dir` 统一法向。
""",cmds=[
 ("NetworkSrf","曲面 > 曲线网络","纵横两组曲线全选；边缘连续性按边界类型分级"),
 ("MatchSrf","曲面 > 匹配曲面","连续性 = Curvature；勾选「平均曲面」按需"),
 ("Dir","分析 > 方向","统一外法向；箭头朝外"),
 ("Revolve","曲面 > 旋转成形","仅用于对照说明，不用于本题主体"),
],params=["NetworkSrf 边缘连续性：主视面 G2 目标 / 内部 G0 目标",
 "肩收比 0.4825（概念推定，来自 dna 的 shoulder_taper_ratio）"],
check=["NetworkSrf 返回单一有效曲面（非多重面片拼凑）","Dir 箭头全部朝外","ShowEdges 无意外外露边（P7 再全量查）"],
errs=["「无法建立曲面 / 曲线未形成有效网格」→ 纵横曲线须真实相交且各方向连续，回 P0 用 Intersect 核",
 "MatchSrf 后边界仍不 G2 → 边界本身未 G1 或有微缝，先 Rebuild 边界曲线再 Match"])

sec("P2 · 开孔（Project → Split）","""
把壶嘴<b>末端截面</b>投影到壶身，分割开孔，再取洞边备用。
这里正是双分支分叉点：<b>A 圆断面</b>用椭圆/圆截面；<b>B 楔形方口</b>用四角点直边截面。
""",cmds=[
 ("Project","曲线 > 投影至曲面","沿 +X 方向投影；投影方向按当前作用视图法线，需试错验证方向设置"),
 ("Split","编辑 > 分割","用投影曲线分割壶身曲面"),
 ("DupEdge","曲线 > 从物件建立曲线 > 复制边缘","复制洞边，作为 Sweep2 / BlendSrf 的边界"),
 ("Rebuild","编辑 > 重建","洞边统一到 5 阶 6 点"),
 ("Pull","曲线 > 拉回曲线至曲面","需试错验证：用于把洞边贴合回曲面"),
],params=["A 分支：根部椭圆 Y 半轴 13.333 / Z 半轴 17.953（概念推定，正视图定长、俯视图定宽）",
 "B 分支：4 角点直边楔形截面，俯视收敛梯形",
 "根部中心 (60, 0, 69.4)，嘴轴 46°（概念推定）"],
check=["开孔边为单一闭合环","洞边 Rebuild 后阶数与全库一致","投影曲线未产生多余分支"],
errs=["Project 无结果 → 截面未在曲面法线方向覆盖，或作用视图不对；换构造平面重试（需试错验证）",
 "Split 后面片碎裂 → 投影曲线自交，回 P0 修结构线"])

sec("P3 · 壶嘴（Sweep2 + BlendSrf G2）","""
两条轨道 + 断面用 `Sweep2`；根部用 `BlendSrf` 做 <b>G2</b> 混接，勾「加入断面」，
并在状态栏开启「记录建构历史」，以便改参数后自动更新。
""",cmds=[
 ("Sweep2","曲面 > 扫掠 2 条路径","两条轨道 + 至少 2 个断面；断面平面须同时切到两轨"),
 ("BlendSrf","曲面 > 混接曲面","连续性 = Curvature(G2)；勾选「加入断面」"),
 ("RecordHistory / History","编辑 > 建构历史 > 记录建构历史 / 更新","状态栏「记录建构历史」开启；需试错验证菜单层级"),
 ("Intersect","曲线 > 曲线/曲面交集","核断面是否同时切到两轨"),
 ("EdgeContinuity","分析 > 曲面 > 边缘连续性","核 G2（G0/G1/G2 读数）"),
],params=["嘴轴 46°、轴长 30.9272、斜切偏置 3.3178、口部半轴 8/8（概念推定）",
 "A 分支：根部椭圆沿轴渐变到圆断面（R40）；B 分支：4 角点楔形收敛到斜切方口",
 "BlendSrf 连续性 Curvature；「加入断面」= 开"],
check=["BlendSrf 返回单一曲面且 EdgeContinuity 读数为 G2","建构历史已记录，改断面后自动更新","主视面连续性达 G2"],
errs=["Sweep2 提示断面与轨不相交 → 断面平面必须同时切到两条轨道，用 Intersect 核",
 "BlendSrf 达不到 G2 → 边界未 G1 或有微缝，先 MatchSrf；或断面阶数不一致，回 Rebuild",
 "改参数后面不更新 → 建构历史未开或已被 Split/Trim 打断，重开 RecordHistory（需试错验证）"])

sec("P4 · 壶把（Sweep2 提梁）","""
项目口径为<b>提梁</b>（`handle_span_half=50`、`handle_rise=86`、`handle_base_z=104`），
上下两点与壶身衔接。断面由椭圆渐变到圆。
""",cmds=[
 ("Sweep2","曲面 > 扫掠 2 条路径","保持高度 = 关、精确匹配 = 开、造型 = 放松（选项名需试错验证）"),
 ("BlendSrf","曲面 > 混接曲面","提梁与挂耳衔接处 G2"),
 ("DupEdge","曲线 > 从物件建立曲线 > 复制边缘","取挂耳衔接边"),
],params=["保持高度=关 / 精确匹配=开 / 造型=放松",
 "断面：椭圆 → 圆渐变；半跨 50、拱高 86（概念推定）",
 "线描表现层 34 环 / 侧视 33 条属矢量图层，不进 NURBS 本体（分工登记）"],
check=["Sweep2 曲面无自交","断面渐变连续、无扭转","衔接边界 G2"],
errs=["造型=放松后曲面扭转 → 减断面数量或统一断面起始点（需试错验证）",
 "精确匹配=开导致失败 → 检查两轨端点是否对齐"])

sec("P5 · 壶盖 / 盖钮 / 气孔","""
项目口径为<b>嵌入式盖 + 珠钮 + 气孔</b>；盖座 `z=108`、`r=39.226`、盖顶 `110.835`、珠钮 `6.491`。
覆盖式是另一条做法，需试错验证后再切。连续性目标 <b>G1</b>。
""",cmds=[
 ("Revolve","曲面 > 旋转成形","珠钮为回转体，此处适用"),
 ("Loft","曲面 > 放样","盖板分层断面"),
 ("OffsetSrf","曲面 > 偏移曲面","止口配合间隙；距离按壁厚派生"),
 ("BooleanDifference","实体 > 布尔运算 > 差集","气孔（需实体化后）"),
 ("MatchSrf","曲面 > 匹配曲面","盖↔身连续性 = Tangency(G1)"),
 ("FilletEdge","实体 > 边缘圆角 > 边缘圆角","盖沿倒角"),
],params=["盖座 z=108 / r=39.226、盖顶 110.835、珠钮 r=6.491（概念推定）",
 "壶盖连续性 G1；气孔直径、止口间隙 = UNSET，待工艺方给值，不填"],
check=["EdgeContinuity 读数 G1","止口无干涉（间隙 UNSET，需试错验证）"],
errs=["止口干涉 → OffsetSrf 距离过大，回退并等工艺公差",
 "气孔布尔失败 → 先 Cap 成实体再 BooleanDifference"])

sec("P6 · 混接前修线（曲率梳门槛）","""
所有待混接边界先开曲率梳；<b>峰值差 > 20%</b> 先 `MatchSrf` 或 `Rebuild` 修线，再进 P3。
""",cmds=[
 ("CurvatureGraph","分析 > 曲线 > 曲率图形","峰值差按同一缩放口径比较"),
 ("MatchSrf","曲面 > 匹配曲面","连续性 Curvature"),
 ("Rebuild","编辑 > 重建","5 阶 6 点"),
 ("EdgeContinuity","分析 > 曲面 > 边缘连续性","复核 G2"),
],params=["峰值差阈值 20%","阶数统一 5 / 点数 6"],
check=["所有待混接边界峰值差 ≤ 20%","修线后 EdgeContinuity 仍可读"],
errs=["峰值差受显示缩放影响 → 固定曲率梳缩放后再比较（需试错验证）"])

sec("P7 · 抽壳前三件事","""
严格按序：`ShowEdges` 查外露边 → `Dir` 统法向 → `CurvatureAnalysis` 查曲率。
<b>最小曲率半径 < 壁厚/3</b> 的区域先 `FilletEdge` 倒 <b>R2</b>，再 `Shell`。
""",cmds=[
 ("ShowEdges","分析 > 边缘 > 显示边缘","检查「外露边 / 非流形边」；需试错验证中文菜单层级"),
 ("Dir","分析 > 方向","统一法向"),
 ("CurvatureAnalysis","分析 > 曲面 > 曲率分析","切最小/最大半径或 Gaussian 模式读最小曲率半径"),
 ("FilletEdge","实体 > 边缘圆角 > 边缘圆角","半径 R2"),
 ("Shell","实体 > 薄壳","厚度按口径；需试错验证中文命令名「薄壳」"),
 ("Join","编辑 > 组合","抽壳前先把外表面组合成单一壳体"),
],params=["陶瓷分支壁厚 2.5（模板选项）；项目概念壁厚 4.0/3.2/5.0（概念推定）",
 "不锈钢 1.8 / 玻璃 1.2 为模板材质切换值，切换后 P7 门槛 = 壁厚/3 需重算",
 "R2 圆角；门槛：最小曲率半径 < 壁厚/3"],
check=["ShowEdges 无外露边","Dir 法向一致","最小曲率半径 ≥ 壁厚/3 或已倒 R2"],
errs=["Shell 失败 → 曲率半径过小或法向不一致，回 FilletEdge / Dir",
 "抽壳后自交 → 壁厚大于局部曲率半径，减薄或加大圆角",
 "ShowEdges 显示非流形边 → 回 Join 检查重复面"])

sec("P8 · 连续性分级落地","""
按模板给定分级逐面复核，不整体拉到 G2（内部 G0 足够）。
""",cmds=[
 ("EdgeContinuity","分析 > 曲面 > 边缘连续性","逐边界读 G0/G1/G2"),
 ("MatchSrf","曲面 > 匹配曲面","按目标等级选 Position / Tangency / Curvature"),
],params=["壶嘴主视面 G2","壶盖 G1","壶底与内部 G0"],
check=["三条边界读数与分级一致"],
errs=["G2 边界读数回落到 G1 → MatchSrf 时勾选了平均曲面导致退化（需试错验证）"])

sec("P9 · 三联检与动态高光","""
`Zebra` + `CurvatureAnalysis` + Gaussian 曲率三联；密度 <b>20–30</b>，
错位 <b>> 1/4 条纹宽度</b> 判不合格；动态旋转观察高光带，禁抖动/错位。
""",cmds=[
 ("Zebra","分析 > 曲面 > 斑马纹","密度 20–30；条纹方向与宽度选项需试错验证"),
 ("CurvatureAnalysis","分析 > 曲面 > 曲率分析","Mean / Min / Max / Gaussian 模式"),
 ("Emap","分析 > 曲面 > 环境贴图","动态旋转看高光带；需试错验证中文菜单名"),
 ("DraftAngleAnalysis","分析 > 曲面 > 拔模角度分析","需试错验证：仅当考虑脱模时启用"),
],params=["斑马纹密度 20–30","错位阈值 1/4 条纹宽度","Gaussian 曲率：符号一致性检查"],
check=["斑马纹无 >1/4 条纹宽度错位","高斯曲率无符号突变","动态旋转高光带无抖动"],
errs=["斑马纹断裂但 EdgeContinuity 显示 G2 → 多为显示网格过疏，调渲染网格密度（需试错验证）",
 "高光带抖动 → 检查 NetworkSrf 面片内部 CV 分布，回 Rebuild"])

# ---------- 渲染 ----------
def esc(x):return str(x).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def tbl(rows,heads):
    return "<table><thead><tr>"+"".join(f"<th>{h}</th>" for h in heads)+"</tr></thead><tbody>"+\
      "".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rows)+"</tbody></table>"

parts=[];md=["# Rhino 工业级茶壶建模指导（P0 → P9）","",
"> 口径：参数取项目 `dna.json`（概念推定 · 非工程尺寸）；壶嘴形制双分支不裁决；"
"命令/菜单版本差异标「需试错验证」，不编造命令。",""]
for s in S:
    parts.append(f'<h2 id="{s["t"][:2].strip().replace(" ","")}">{esc(s["t"])}</h2>')
    parts.append(f'<div class="body">{s["body"]}</div>')
    md+= [f'## {s["t"]}','',re.sub(r"<[^>]+>","",s["body"]).strip(),""]
    if s["cmds"]:
        parts.append("<h3>命令 / 中文菜单 / 关键选项</h3>"+tbl(
            [(f'<code>{esc(a)}</code>',esc(b),esc(c)) for a,b,c in s["cmds"]],
            ["英文命令","中文菜单路径","数值 / 选项"]))
        md+=["| 英文命令 | 中文菜单 | 数值/选项 |","|---|---|---|"]+[f"| `{a}` | {b} | {c} |" for a,b,c in s["cmds"]]+[""]
    if s["params"]:
        parts.append("<h3>关键参数</h3><ul>"+"".join(f"<li>{esc(x)}</li>" for x in s["params"])+"</ul>")
        md+=["**关键参数**："]+[f"- {x}" for x in s["params"]]+[""]
    if s["check"]:
        parts.append("<h3>检查点</h3><ul>"+"".join(f"<li>{esc(x)}</li>" for x in s["check"])+"</ul>")
        md+=["**检查点**："]+[f"- {x}" for x in s["check"]]+[""]
    if s["errs"]:
        parts.append('<h3 class="err">排错</h3><ul>'+"".join(f"<li>{esc(x)}</li>" for x in s["errs"])+"</ul>")
        md+=["**排错**："]+[f"- {x}" for x in s["errs"]]+[""]

HTML=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Rhino 工業級茶壺建模指導 · P0→P9</title><style>
:root{{--ink:#1d2b2a;--cyan:#1f7a86;--gold:#a8792c;--paper:#f7f4ec;--line:#d9d2c2}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:system-ui,-apple-system,"WenQuanYi Micro Hei","PingFang SC",sans-serif;line-height:1.8}}
header{{background:#0d1b1c;color:#e8f4f2;padding:30px 18px;border-bottom:3px solid var(--cyan)}}
h1{{margin:0;font-size:23px;letter-spacing:1px}}.sub{{color:#8fc6cd;font-size:13px;margin-top:6px}}
nav{{position:sticky;top:0;background:rgba(247,244,236,.97);border-bottom:1px solid var(--line);padding:8px;display:flex;gap:5px;flex-wrap:wrap;font-size:12px;z-index:9}}
nav a{{color:var(--cyan);text-decoration:none;border:1px solid var(--line);border-radius:4px;padding:3px 7px}}
main{{max-width:980px;margin:0 auto;padding:6px 16px 60px}}
h2{{font-size:19px;margin:32px 0 10px;padding-left:10px;border-left:4px solid var(--cyan)}}
h3{{font-size:15px;color:var(--cyan);margin:16px 0 6px}}h3.err{{color:var(--gold)}}
.body{{font-size:14px}}code{{background:#ece8dd;padding:1px 5px;border-radius:3px;font-size:12px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:#fff}}
th,td{{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}}
th{{background:#eaf1ef}}tr:nth-child(even) td{{background:#fbfaf6}}
ul{{padding-left:20px;font-size:13.5px}}li{{margin:4px 0}}
figure{{margin:18px 0;background:#0d1b1c;border-radius:8px;overflow:hidden}}
figure img{{display:block;width:100%;height:auto}}figcaption{{color:#cfe6e6;padding:9px 13px;font-size:12px}}
.note{{background:#f0ece0;border-left:4px solid var(--gold);padding:12px 15px;font-size:13px;border-radius:0 6px 6px 0}}
footer{{background:#0d1b1c;color:#8fc6cd;padding:20px;font-size:12px;text-align:center}}</style></head><body>
<header><h1>Rhino 工業級茶壺建模指導 · P0 → P9</h1>
<div class="sub">資深 Rhino 工業設計師視角｜G2 連續以上｜可倒角・可抽殼・可對接後續結構｜step-18</div></header>
<nav><a href="#0">口徑</a><a href="#P0">P0</a><a href="#P1">P1</a><a href="#P2">P2</a><a href="#P3">P3</a><a href="#P4">P4</a><a href="#P5">P5</a><a href="#P6">P6</a><a href="#P7">P7</a><a href="#P8">P8</a><a href="#P9">P9</a><a href="#fig">圖證</a></nav>
<main>
<div class="note"><b>本輪「推進」的處置</b>：不再反問；但「不要自行假設」用三條落實——
參數取 <code>dna.json</code> 並標概念推定、壺嘴形制給 A/B 雙分支不裁決（TASK-093 待點名）、
命令與中文菜單版本差異一律標「需試錯驗證」。曲線階數在模板允許集合內取 5 階 6 點並明示可切換。</div>
{"".join(parts)}
<h2 id="fig">附 · 結構圖證（內嵌）</h2>
<figure><img src="{F1}" alt="三维轴测线描矢量"/><figcaption>三维轴测线描矢量 · 结构线规划参考（P0）</figcaption></figure>
<figure><img src="{F2}" alt="三视与三维互证板"/><figcaption>三视与三维互证板 · 四视对齐参考（P0/P9）</figcaption></figure>
<div class="note"><b>需試錯驗證彙總</b>：BackgroundBitmap / ChangeDegree / Pull / RecordHistory 菜單層級、
NetworkSrf 邊緣連續性選項名、Sweep2 三項選項名、Project 投影方向、Emap / Shell / ShowEdges /
CurvatureAnalysis 模式與 Zebra 條紋選項名、峰值差顯示縮放、MatchSrf 平均曲面退化。
以上均不編造，按你本機 Rhino 版本核對後再固化。</div>
</main><footer>萬有靈助 · 器物造像｜step-18｜單文件零外鏈，可離線雙擊</footer></body></html>"""

# ---- G-08 预防性检查 ----
external=re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\'](https?://[^"\']+)',HTML)
assert not external,f"external_resource_refs: {external}"
OUT_HTML.write_text(HTML,encoding="utf-8")
OUT_MD.write_text("\n".join(md),encoding="utf-8")
print(json.dumps({"html":str(OUT_HTML),"bytes":OUT_HTML.stat().st_size,
 "md":str(OUT_MD),"sections":len(S),"embedded_images":2,
 "external_resource_refs":0},ensure_ascii=False,indent=1))
