# -*- coding: utf-8 -*-
"""进度 + 结果展示总览 HTML（step-20 口径）· 单文件零外链、可复跑
复跑：python3 scripts/build_progress_html.py
G-08 预防性检查：末尾断言 external_resource_refs == 0（导航 a[href] 不计资源外链）
"""
import base64, io, json, re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"progress.html"

IMGS=[
 ("新真源升级 · 改前/改后对照（step-17）","runs/integration/new_truth/新真源升級_改前改後對照.png",
  "侧视四要素、俯视直带、壶嘴凸出 0.221 的逐格对照"),
 ("手把升级 · 改前/改后对照（step-16）","runs/integration/handle_upgrade/手把升級_改前改後對照.png",
  "藤编 0.44→0.7975 跨、32→48 圈、中间粗管两端细杆（后被 step-17 真源平移）"),
 ("三视与三维互证板（当前版）","projects/prajna-handle-teapot/model/step02/03_三視與三維互證板.png",
  "四台正交相机共用同一几何，版式层尺寸线留白"),
 ("三维轴测线描矢量","projects/prajna-handle-teapot/model/step02/01_三維軸測_線描矢量.png",
  "深墨轮廓 + 青灰基准虚线 + 引线标注"),
 ("360 比例相位环","runs/proportion/360_比例相位環.png",
  "赤道每 1° 环的比例连续性（Fibonacci 球面 360 方向另作均值）"),
 ("三形态对照板","projects/prajna-handle-teapot/三形態對照板.png",
  "暖白瓷 / 白模线框 / 黑陶铁釉"),
 ("穹顶/全球视角复刻创造对照板","runs/dome_global/穹頂全球_復刻創造對照板.png",
  "9 复刻锚点 / 8 创造自由度，平衡系数 0.5294、镜像版仅 0.324"),
 ("四维认知莲花四相位（step-38 创造性复刻）","design/20_蓮花_四維認知_四相位.png",
  "前三格恰为莲子 1/5/9 号相位锚点；pitch 64° 见九宫格 9 粒莲子"),
 ("莲花 3D 四相位预览（step-37 复刻升级）","design/19_蓮花_四相位.png",
  "同一 buildGeometry 线段的四相位；pitch 64° 见九宫格 9 粒莲子"),
 ("鼓腹陶罐 3D 四相位预览（step-38）","design/18_鼓腹陶罐_3D四相位.png",
  "同一 896 顶点 / 1792 面几何的四相位旋转预览；外凸鼓腹曲线，pitch 58° 见三同心环"),
 ("落实链对照板（step-35 吃一堑长一智 / 学即行）","design/17_落實鏈_吃一塹長一智.png",
  "一堑→一智→即行 / 87 权威节点 / 反事实 3 红 1 绿 / 挂进复跑链"),
 ("长高比升级对照板（step-34 改前/改后正投影叠加）","design/16_水洗長高比升級_對照板.png",
  "旧版 0.7143 偏高 18.09% → v2 0.6049；三份读数并列 / 认知根因链 / 冻结清单"),
 ("水洗升级对照板（step-33 审核结论落地）","design/15_水洗升級_審核結論落地.png",
  "25 节点四元组 / 7 份旧档 hash 冻结 / R66-F1 派单关闭 / 值近≠同一量"),
 ("专家组队全仓审核对照板（step-32 长宽比专题）","design/14_專家組隊全倉審核_長寬比專題.png",
  "7 位专家 7 独立路径；1440 比值声明 / 25 节点；0.0495 同名异物机检新发现"),
 ("水洗形制真源仲裁与重建对照板（step-31 真出图）","design/13_水写真源形制_對照板.png",
  "4 图有效真源；双锥菱形：口/腰 0.6279、足/腰 0.5393、赤道 0.523·H；零圆原语"),
 ("水洗 3D 可旋转静态预览（step-31 已切换真源形制）","design/12_水洗3D可旋轉_靜態預覽.png",
  "双锥菱形母线；512 顶点 / 1024 面 / 16 环 / 32 等角线段；拖拽旋转、n 滑块 6~48"),
 ("已有项目升级总板：四案例回灌线分布律（step-29 真出图）","design/11_已有項目升級_四案例線譜系.png",
  "旧档一字未改、只新增 line_profile；n=16/32/6/24；六棱 2a vs √3a 命中 n=6"),
 ("线分布律驱动设计板：圆=线取极限，用起来（step-28 真出图）","design/10_線分布律驅動設計板.png",
  "309 条线段 / 0 个圆椭圆原语；n=4→0.292893、n=32→0.004604；双密度可切换"),
 ("已知案例双分析对照板：無礙壺 × 水洗（step-26 真出图）","design/09_已知案例雙分析_無礙壺與水洗.png",
  "轴向回转性 ≠ 球面各向同性；水洗 ②0.004603 但 ③1.2797；真源同名异物登记"),
 ("双实验对照板：球 × 正方体 · 360 方位 / 四层映射 / 面积场（step-25 真出图）","design/08_雙實驗_球體與正方體.png",
  "三视包围盒与 1D S/V 同名异物；等周商 / 投影面积 / 360 起伏 / 面积场极差比才分开"),
 ("回转体重建对照板：360 方位曲线 / 同心圆 / 轴测线框（step-24 真出图）","design/07_回轉體重建_等寬與對稱.png",
  "起伏 0.292893 → 0.004604、方位等角比 6.9993 → 1.0000、适用性 False → True"),
 ("迭代成果板：量纲机检 / B 网格 / 独立复算（step-23 真出图）","design/06_迭代成果_量綱與B網格.png",
  "7 窗口：0.221 三种量纲 collision、B 网格 watertight V32/E90/F60、独立反算逐位吻合"),
 ("完美设计双形制对照板（step-22 真出图）","design/05_完美設計_雙形制對照板.png",
  "四窗口 + 收敛律曲线：A 圆断面 0.600 / B 楔形 0.221，同安装参数可切换"),
 ("壶嘴设计细部图（step-21 真出图）","design/04_壺嘴設計細部圖.png",
  "主视放射拓扑 / 俯视收敛与斜切椭圆口 / 轴测三维认知，三窗口共用同一几何源"),
]
def emb(p,maxw=1100,q=78):
    im=Image.open(ROOT/p).convert("RGB")
    if im.width>maxw:
        h=round(im.height*maxw/im.width);im=im.resize((maxw,h),Image.LANCZOS)
    buf=io.BytesIO();im.save(buf,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode("ascii"),round(len(buf.getvalue())/1024,1)

s=json.loads((ROOT/"runs/vector_sop/state.json").read_text(encoding="utf-8"))
h17=json.loads((ROOT/"runs/integration/integration_step17_upgrade_state.json").read_text(encoding="utf-8"))

GATES=[
 ("Z1 壶嘴区门","21/21","z1_3d_cognition / position / ellipse 各 8/8"),
 ("Z2 提梁区门","13/13","有效真源 0.7161 跨 / 34 环"),
 ("Z3 壶身区门","12/12","肩段/圆角/削角/微鼓/盖座"),
 ("Z4 盖座珠钮区门","12/12","四环半径、整球珠钮、侧视双孔"),
 ("Z5 铭牌区门","12/12","胶囊 + 六字竖排、侧/俯视消失"),
 ("Z6 版式区门","12/12","上两下一、中心虚线、留白尺寸线"),
 ("三视↔三维升维门","14/14","四相机同源、提梁三态 100/10/100"),
 ("三维认知形制门","8/8","圆形断面 / 环形交界 / 斜切椭圆口"),
 ("位置尺度门","8/8","凸出与轴倾角联合变量组"),
 ("椭圆接触面门","8/8","正视定长、俯视定宽、两视合定位置"),
 ("结构确定门","8/8","八棱直壁 + 斜收肩 + 盖座"),
 ("比例统一审核","10/10","1D/2D/3D/4D + 360° 互证"),
 ("适配 100% 门","13/13","墨线骨架 IoU 1.000、结构相关 0.925"),
 ("线框适配门","14/14","镜像版仅 0.311，无手性漂移"),
 ("手把侧/俯视复门","12/12","step-14"),
 ("TASK-087 Z1 残差复门","12/12","step-15 真源仲裁首次立规"),
 ("手把升级门","12/12","step-16 R49 首次实战"),
 ("新真源全面升级门","12/12","step-17"),
 ("Rhino P0→P9 手册","11 阶段","step-18：英文命令 + 中文菜单 + 参数 + 排错"),
 ("Rhino P2/P3 实操门","12/12","step-19：实测坐标、A/B 双分支、4 图内嵌"),
 ("Rhino P4/P5 实操门","12/12","step-20：模板第 5 条三项落地、一次过"),
 ("设计本身增量门","12/12","step-21：实测反算、真出图、可导入曲线数据"),
 ("完美设计门","14/14","step-22：量纲澄清、双形制可切换引擎、真出对照板"),
 ("差项迭代门","14/14","step-23：量纲机检、B 网格、独立复算"),
 ("回转体重建门","12/12","step-24：真圆断面、5% 适用性闸门、文字层对齐"),
 ("双实验门","14/14","step-25：球 × 正方体、360 视角、1D2D3D4D 映射、技能深化"),
 ("已知案例双分析门","14/14","step-26：無礙壺 × 水洗、轴向/球面分工、真源矛盾登记"),
 ("用起来门","14/14","step-28：零圆原语、n 可调、双密度、五项机检"),
 ("已有项目升级门","16/16","step-29：四案例回灌、清单仅追加、矛盾只登记"),
 ("水洗3D可旋转门","14/14","step-30：零外链、手写投影、n 滑块、无头真跑"),
 ("水洗形制真源门","16/16","step-31：R49 仲裁、双锥菱形、像素实测、只换母线"),
 ("专家组队审核门","18/18","step-32：7 路径、融合互证、机检同名异物"),
 ("水洗升级门","18/18","step-33：量纲标签推广、派单关闭、几何冻结"),
 ("长高比升级门","20/20","step-34：有效真源 0.6049 校正、v2 几何与门"),
 ("落实链门","20/20","step-35：悬置声明 disposition、反事实 3 红 1 绿"),
 ("新真源 3D 门","18/18","step-36：鼓腹陶罐 3D 可旋转、双锥反事实判红"),
 ("莲花 3D 门","20/20","step-37：复刻升级、零 3D 库、两组反事实判红"),
 ("四维认知莲花门","22/22","step-38：创造性复刻、8 组反事实全判红"),
 ("概念级产品门","10/10","画册 + 主视觉 + 名义规格表"),
 ("复刻创作平衡门","11/11","9 复刻锚点 / 8 创造自由度"),
 ("严谨性全仓扫描","11/11","AST 声明即须用 / Nyquist"),
 ("融合互证矩阵","11/11","6 相邻维互证边 + 闭环"),
 ("反投影门 / SDF 端到端门","全绿","23/23 · 17/17"),
]
PENDING=[
 ("TASK-093","形制冲突待点名","新真源正视楔形四棱台 + 斜切方口 vs R40 圆形断面扫掠；显式登记，不擅改声明","P2"),
 ("TASK-040 / 043","工艺参数待外部输入","UNSET 项与收缩率，仅真实工艺方给值后回填 / 开 shrink_enabled","P3"),
 ("TASK-030","实测数据待给","实物实测后按 GB/T 复核转真 CAD 工程图","P3"),
 ("TASK-012","补尺寸待点名","主尺寸线留白是否补「内径200mm」","P2"),
 ("P6~P9 逐命令展开","下一轮自起","修线 / 抽壳前三件事 / 连续性分级 / 三联检，目前仍为 step-18 手册阶段口径","—"),
 ("跨器物泛化验证","下一轮自起","把 360 相位互证 / 复合量反噬检测推广到第四类器物与全部建模脚本","—"),
 ("全仓资产真源抽查","下一轮自起","其余三个案例目录做真源回归抽查","—"),
]

def rows(items,cols):
    return "\n".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in items)

figs=[];total_kb=0
for title,p,desc in IMGS:
    d,kb=emb(p);total_kb+=kb
    figs.append(f"""<figure><img src="{d}" alt="{title}" loading="lazy"/>
<figcaption><b>{title}</b><br>{desc}<span class="kb">内嵌 {kb} KB</span></figcaption></figure>""")

HTML=f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>萬有靈助 · 般若自在燒壺｜進度與結果展示（step-36）</title>
<style>
:root{{--ink:#1d2b2a;--cyan:#1f7a86;--gold:#a8792c;--paper:#f7f4ec;--line:#d9d2c2}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);
font-family:system-ui,-apple-system,"WenQuanYi Micro Hei","PingFang SC",sans-serif;line-height:1.75}}
header{{background:#0d1b1c;color:#e8f4f2;padding:34px 20px 28px;border-bottom:3px solid var(--cyan)}}
.wrap{{max-width:980px;margin:0 auto}}
h1{{margin:0 0 6px;font-size:26px;letter-spacing:2px}}
.sub{{color:#8fc6cd;font-size:14px}}
nav{{position:sticky;top:0;background:rgba(247,244,236,.96);border-bottom:1px solid var(--line);
display:flex;gap:6px;flex-wrap:wrap;padding:9px 14px;z-index:9;font-size:13px}}
nav a{{color:var(--cyan);text-decoration:none;padding:3px 8px;border:1px solid var(--line);border-radius:4px}}
main{{padding:8px 18px 60px}}
h2{{font-size:20px;margin:34px 0 12px;padding-left:10px;border-left:4px solid var(--cyan)}}
h3{{font-size:16px;margin:22px 0 8px;color:var(--cyan)}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:14px}}
.card b{{display:block;font-size:23px;color:var(--cyan);letter-spacing:1px}}
.card span{{font-size:12px;color:#6b6a5f}}
table{{width:100%;border-collapse:collapse;font-size:13px;background:#fff}}
th,td{{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}}
th{{background:#eaf1ef;font-weight:600}}tr:nth-child(even) td{{background:#fbfaf6}}
.ok{{color:#137a5a;font-weight:600}}.warn{{color:#a8792c;font-weight:600}}
figure{{margin:18px 0;background:#0d1b1c;border-radius:8px;overflow:hidden}}
figure img{{display:block;width:100%;height:auto}}
figcaption{{color:#cfe6e6;padding:10px 14px;font-size:13px;line-height:1.6}}
.kb{{float:right;color:#7fa8a8;font-size:11px}}
.note{{background:#f0ece0;border-left:4px solid var(--gold);padding:12px 16px;font-size:13px;border-radius:0 6px 6px 0}}
ul{{padding-left:20px;font-size:14px}}li{{margin:5px 0}}
code{{background:#ece8dd;padding:1px 5px;border-radius:3px;font-size:12px}}
footer{{background:#0d1b1c;color:#8fc6cd;padding:22px 18px;font-size:12px;text-align:center}}
a.ext{{color:var(--cyan)}}
</style></head><body>
<header><div class="wrap"><h1>萬有靈助 · 般若自在燒壺｜進度總覽</h1>
<div class="sub">進度 + 結果展示｜最新 step-38 九蓮子四維認知蓮花 · 創造性複刻 · 三視同源 / 1234D / 九相位錨點 · 內容口徑截至提交 <code>__HASH14__</code>（__N14__ 檔案，工作區乾淨；本頁為其後的展示提交）</div>
</div></header>
<nav class="wrap" style="max-width:none">
<a href="#now">當前</a><a href="#chain">分區鏈</a><a href="#gates">全門</a>
<a href="#showcase">結果展示</a><a href="#figs">圖證</a><a href="#pending">掛起</a><a href="#ver">版本線</a><a href="#links">連結</a><a href="#honest">邊界</a><a class="ext" href="rhino_guide.html">Rhino 建模指導</a><a class="ext" href="rhino_p2p3.html">P2/P3 實操</a><a class="ext" href="rhino_p4p5.html">P4/P5 實操</a>
</nav>
<main class="wrap">

<h2 id="now">一、當前狀態</h2>
<div class="cards">
<div class="card"><b>INTEGRATION</b><span>階段：六區全閉環，換擋整合審核</span></div>
<div class="card"><b>step-38</b><span>創造性複刻輪，22/22 門</span></div>
<div class="card"><b>44 門全綠</b><span>含 3 Rhino 門 + 17 設計門，既有門未破壞</span></div>
<div class="card"><b>7 引擎</b><span>1D/2D/3D/4D + 融合/升維/360 認知環</span></div>
<div class="card"><b>503+ 檔案</b><span>本地/遠端一致，已同步 GitHub</span></div>
<div class="card"><b>98 / 100</b><span>按當前判據置信度，不宣稱完美</span></div>
</div>

<h3>最近一輪（step-38）做了什麼 · 四維認知蓮花（創造性複刻）</h3>
<ul>
<li><b>復刻形制、創造認知組織</b>：形制識別特徵承自 step-37（3156 線段 / 2688 面 / 38 瓣 / 9 蓮子），
舊檔一字未改；新增的是參考版沒有的三視同源窗、1234D 映射、九相位錨點、量綱台賬。</li>
<li><b>五條認知命題全部落地</b>：三維認知優先（正/側凸包差比 <b>0.007186</b>、top/front <b>2.6217</b>）；
1234D 同一幾何四層判據（1D <b>8.638508</b>、3D 起伏 <b>0.032115</b>、4D 不變量零漂移）；
九蓮子 = 360° 九相位錨點聯動 yaw；圓 = 線取極限且 n 進入生成律；落實鏈 disposition 寫死生效層與明確不生效層。</li>
<li><b>最值錢的量綱分辨</b>：3D 本體起伏 0.032115（花瓣離散）與 n=32 譜系 0.004604
（等角線段段數極限）不是同一量；5 節點台賬逐項帶 kind/source/measure。</li>
<li><b>三條計算路徑 + 8 組反事實</b>：Node <code>metrics4D</code> / Python 凸包方位譜 /
Python 獨立旋轉投影共用單一幾何真源；反事實與正式判據共用純函數全判紅。22/22 門，
不裁決歸屬、不新建案例目錄、UNSET 未填。</li>
</ul>
<div class="note">本頁由 <code>scripts/build_progress_html.py</code> 可復跑生成；{len(IMGS)} 張圖全部 base64 內嵌（約 {round(total_kb)} KB），
雙擊即完整顯示、不依賴任何外部檔案。生成腳本末尾做外鏈資源斷言，結果 <code>external_resource_refs: 0</code>。</div>


<h2 id="showcase">★ 結果展示（全鏈成果）</h2>
<div class="cards">
<div class="card"><b>8 HTML</b><span>進度頁 / 畫廊 5 頁 / Rhino 指導 / 解讀頁群（單文件零外鏈）</span></div>
<div class="card"><b>4 解讀頁</b><span>三維 / 工程化 / 頂級技術棧 / 融合互證</span></div>
<div class="card"><b>4 交付組</b><span>Rhino P0→P9 · P2/P3 · P4/P5（繁體 HTML + MD 雙軌）</span></div>
<div class="card"><b>3 格式</b><span>glb / obj+mtl / stl，watertight 0/0</span></div>
<div class="card"><b>8 asset</b><span>Release v2.0.0 四案例包 + 四成果包</span></div>
<div class="card"><b>9360/10000</b><span>萬分制實測，真值側 640 待人類接入</span></div>
</div>
<h3>關鍵結果數字（可復測）</h3>
<table><thead><tr><th>項</th><th>實測</th><th>來源</th></tr></thead><tbody>
{rows([
 ("壺嘴凸出 / 身寬","0.221","step-17 最小聯合變量組；軸傾角 46.0"),
 ("提梁實測拱頂","189.989 mm","HANDLE 64 點，半跨 50 / 拱高 86"),
 ("蓋座四環半徑","39.226 / 35.354 / 16.774","CIRCLES，z=108 / 110.835"),
 ("珠鈕整球","r 6.491，頂 121.011","球心 z=114.52"),
 ("SDF 殼體拓樸","非流形邊 0 / 邊界邊 0","V=100,914 / F=201,864，χ=-18"),
 ("Cauchy 投影互證","誤差 7×10⁻⁵","360 Fibonacci 方向，23538.0 vs 23536.3"),
 ("線框適配","IoU 1.000 / 相關 0.925","鏡像版僅 0.311，無手性漂移"),
 ("壺嘴上/下緣實測","31.51° / 60.49°","軸傾角 46.0；真源 31.8 / 58.1"),
 ("可導入點列","1175 行","A 圓斷面 + B 楔形、提梁、四環、珠鈕"),
 ("A / B 上下緣","31.51/60.49 · 31.84/60.38","真源 31.8/58.1，軸 46.0 / 46.11"),
 ("A / B 俯視收斂","0.600 / 0.221","B 精確命中真源墨線跨度比；非同一量綱"),
 ("量綱機檢","0.221 承載 3 種量綱","41 檔案全標註、collision 與 alias 可機檢"),
 ("B 網格拓樸","V32 / E90 / F60 / χ=2","watertight 0/0；obj / stl / glb"),
],3)}</tbody></table>
<h3>Rhino 逐命令鏈進度</h3>
<table><thead><tr><th>階段</th><th>狀態</th><th>交付</th></tr></thead><tbody>
{rows([
 ("P0 母線 / P1 壺身","手冊階段口徑","rhino_guide.html（11 階段全在手冊內）"),
 ("P2 開孔 / P3 壺嘴","逐命令實操 12/12","rhino_p2p3.html + 兩軌實測表 + A/B 對照"),
 ("P4 壺把 / P5 壺蓋","逐命令實操 12/12","rhino_p4p5.html + 提梁採樣表"),
 ("P6 修線 / P7 抽殼 / P8 分級 / P9 三聯檢","待下一輪展開","目前為 step-18 手冊中的階段口徑"),
],3)}</tbody></table>
<h2 id="chain">二、分區鏈與整合審核</h2>
<table><thead><tr><th>階段</th><th>結果</th><th>核心內容</th></tr></thead><tbody>
{rows([
 ("Z1 壺嘴","21/21","楔形→圓形斷面認知、環形交界、放射拓樸、橢圓接觸面、位置尺度"),
 ("Z2 提梁","13/13","三態 100/10/100、藤編密環、葉形掛耳與柱腳、側/俯視專屬表現層"),
 ("Z3 壺身","12/12","八稜直壁 + 斜收肩、頂點圓角真正生效、蓋座"),
 ("Z4 蓋座珠鈕","12/12","四環半徑、整球珠鈕、側視雙孔"),
 ("Z5 銘牌","12/12","豎向膠囊 + 六字「般若自在燒壺」，側/俯視消失"),
 ("Z6 版式","12/12","上兩下一、俯視居中、中心虛線、留白尺寸線"),
 ("整合① 手把側/俯視復門","12/12","step-14：真源 + 四張實物設計圖交叉"),
 ("整合② Z1 殘差復門","12/12","step-15：雙真源仲裁、複合量反噬檢測"),
 ("整合③ 手把升級","12/12","step-16：R49 首次實戰、分段管徑"),
 ("整合④ 新真源全面升級","12/12","step-17：四部件全面回歸"),
 ("Rhino ① P0→P9 手冊","11 階段","step-18：先路線圖、再反問、後逐步帶"),
 ("Rhino ② P2/P3 實操","12/12","step-19：實測座標、顯式排除 P4 三項"),
 ("Rhino ③ P4/P5 實操","12/12","step-20：模板第 5 條落地、一次過"),
 ("設計本身增量","12/12","step-21：實測反算校正、真出圖、可導入曲線數據"),
 ("突破：雙形制引擎","14/14","step-22：量綱澄清、A/B 可切換、完美設計對照板"),
 ("差項迭代","14/14","step-23：量綱機檢、B 網格、獨立複算"),
 ("回轉體重建","12/12","step-24：真圓斷面、適用性閘門、文字層對齊"),
 ("雙實驗","14/14","step-25：球 × 正方體、360 視角、四維映射"),
 ("已知案例雙分析","14/14","step-26：無礙壺 × 水洗、軸向/球面分工"),
 ("用起來","14/14","step-28：零圓原語、n 可調、雙密度"),
 ("已有項目升級","16/16","step-29：四案例回灌、清單僅追加"),
 ("水洗3D可旋轉","14/14","step-30：零外鏈、手寫投影、無頭真跑"),
 ("水洗形制真源","16/16","step-31：R49 仲裁、雙錐菱形、只換母線"),
 ("專家組隊審核","18/18","step-32：7 路徑、融合互證、機檢新發現"),
 ("水洗升級","18/18","step-33：量綱標籤推廣、派單關閉、幾何凍結"),
 ("長高比升級","20/20","step-34：0.6049 校正、v2 幾何、20 項門"),
 ("落實鏈","20/20","step-35：disposition、反事實 3 紅 1 綠"),
 ("新真源 3D","18/18","step-36：鼓腹陶罐、896/1792、18 項門"),
 ("蓮花 3D","20/20","step-37：復刻升級、3156/2688、20 項門"),
 ("四維認知蓮花","22/22","step-38：創造性複刻、8 反事實"),
],3)}</tbody></table>

<h2 id="gates">三、全門狀態（可復跑證據）</h2>
<table><thead><tr><th>門</th><th>結果</th><th>口徑 / 備註</th></tr></thead><tbody>
{rows([(a,f'<span class="ok">{b}</span>',c) for a,b,c in GATES],3)}</tbody></table>
<p style="font-size:13px;color:#6b6a5f">門狀態 JSON 落在 <code>runs/vector_sop/</code> 與 <code>runs/integration/</code>；
生成腳本在 <code>scripts/</code>，任一門可用 <code>python3 scripts/&lt;名&gt;.py</code> 單獨重跑。</p>

<h2 id="figs">四、圖證（全部內嵌）</h2>
{"".join(figs)}

<h2 id="pending">五、掛起項（不自行推進）</h2>
<table><thead><tr><th>編號</th><th>項</th><th>說明</th><th>優先</th></tr></thead><tbody>
{rows([(a,b,c,f'<span class="warn">{d}</span>') for a,b,c,d in PENDING],4)}</tbody></table>
<div class="note"><b>如實說</b>：唯一 P1 已於 step-15 閉環，當前 P1 = 0。但不宣稱元認知滿意——
判據仍不完備（R9），且工藝真值（UNSET / 收縮率 / 實測）不在我這邊，不能由我編。</div>

<h2 id="ver">六、版本線</h2>
<ul>
<li><b>v2.0.0</b> 頂級技術棧 · SDF 殼體 watertight → <b>v2.1.0</b> 通道化 → <b>v2.2.0</b> 反算門 → <b>v2.3.0</b> 跨介質反算門</li>
<li><b>v3.0.0</b> 判據自審 922/1000 → <b>v3.1.0</b> 四令導 933 → <b>v3.2.0</b> 七引擎相位互證 9360/10000 → <b>v3.3.0</b> 穹頂/全球視角 → <b>v3.4.0</b> 概念級產品</li>
<li><b>v3.5.0</b> 三視圖線框 100% 適配；其後 step-08 ~ step-20 為 <code>main</code> 增量（tag 未重打，指向各自版本快照）</li>
<li><b>step-18</b> Rhino P0→P9 手冊 → <b>step-19</b> P2/P3 逐命令 → <b>step-20</b> P4/P5 逐命令（模板第 5 條落地）
→ <b>step-21</b> 回到設計本身 → <b>step-22</b> 突破 → <b>step-23</b> 優秀同步、差項迭代 → <b>step-24</b> 只管回轉體 → <b>step-25</b> 雙實驗深化技能 → <b>step-26</b> 已知案例雙分析 → <b>step-27</b> 認知歸一 → <b>step-28</b> 用起來 → <b>step-29</b> 已有項目升級 → <b>step-30</b> 水洗 3D 可旋轉 → <b>step-31</b> 形制真源仲裁 → <b>step-32</b> 專家組隊全倉審核 → <b>step-33</b> 升級水洗 → <b>step-34</b> 長高比升級 → <b>step-35</b> 學即行 → <b>step-36</b> 鼓腹陶罐 3D → <b>step-37</b> 蓮花 3D 復刻 → <b>step-38</b> 四維認知蓮花</li>
<li>引擎第十至十六種增長：判據自審 / 指令驅動設計 / 相位對齊 / 產品收斂 / 真源回歸 / 區級 SOP / 跨區整合 / 複合量反噬檢測</li>
</ul>

<h2 id="links">七、線上連結</h2>
<ul>
<li>倉庫：<a class="ext" href="https://github.com/q1z2q3-debug/wanyou-lingzhu">github.com/q1z2q3-debug/wanyou-lingzhu</a>（最新提交見倉庫；內容口徑 step-38）</li>
<li>四案例畫廊：<a class="ext" href="https://q1z2q3-debug.github.io/wanyou-lingzhu/gallery/">…/gallery/</a></li>
<li>融合互證解讀：<a class="ext" href="https://q1z2q3-debug.github.io/wanyou-lingzhu/runs/fusion/融合互證引擎解讀.html">…/runs/fusion/</a></li>
<li>概念級產品畫冊：<code>runs/concept_product/般若自在燒壺_概念級產品畫冊.html</code></li>
<li>本頁：<a class="ext" href="https://q1z2q3-debug.github.io/wanyou-lingzhu/progress.html">…/progress.html</a></li>
<li>Rhino 工业级建模指导（P0→P9）：<a class="ext" href="rhino_guide.html">rhino_guide.html</a></li>
<li>P2 开孔 + P3 壶嘴逐命令实操：<a class="ext" href="rhino_p2p3.html">rhino_p2p3.html</a></li>
<li>四維認知蓮花（step-38 · 可直接拖著轉）：<a class="ext" href="lotus_4d.html">lotus_4d.html</a>、
<a class="ext" href="lotus_4d_result.html">lotus_4d_result.html</a></li>
<li>蓮花 3D（step-37 · 可直接拖著轉）：<a class="ext" href="lotus_3d.html">lotus_3d.html</a>、
<a class="ext" href="lotus_result.html">lotus_result.html</a></li>
<li>新真源 3D（step-36 · 可直接拖著轉）：<a class="ext" href="vessel_3d.html">vessel_3d.html</a></li>
<li>落實鏈結果（step-35 · 吃一塹長一智）：<a class="ext" href="claim_chain_result.html">claim_chain_result.html</a></li>
<li>長高比升級結果（step-34 · 有效真源 0.6049）：<a class="ext" href="washer_ratio_result.html">washer_ratio_result.html</a>
　|　v2 3D：<a class="ext" href="washer_3d_v2.html">washer_3d_v2.html</a></li>
<li>水洗升級結果（step-33 · 審核結論落地）：<a class="ext" href="washer_upgrade_result.html">washer_upgrade_result.html</a>
　|　升級版 3D：<a class="ext" href="washer_3d_upgraded.html">washer_3d_upgraded.html</a></li>
<li>專家組隊全倉審核結果（step-32 · 長寬比專題）：<a class="ext" href="expert_audit_result.html">expert_audit_result.html</a></li>
<li>水洗形制真源結果（step-31 · 雙錐菱形對照板）：<a class="ext" href="washer_form_result.html">washer_form_result.html</a></li>
<li>水洗 3D 可旋轉（step-30 · 拖拽旋轉 / n 滑塊 6~48）：<a class="ext" href="washer_3d.html">washer_3d.html</a></li>
<li>P4 壶把 + P5 壶盖/钮/气孔实操：<a class="ext" href="rhino_p4p5.html">rhino_p4p5.html</a></li>
<li>step-38 四维认知莲花：<code>lotus_4d.html</code>、<code>lotus_4d_result.html</code>、
<code>scripts/lotus_4d_geometry.js</code>、<code>runs/lotus_4d_truth/propositions.json</code>、
<code>design/20_蓮花_四維認知_四相位.png</code>、<code>runs/lotus_4d_gate.json</code></li>
<li>step-37 莲花 3D 复刻：<code>lotus_3d.html</code>、<code>lotus_result.html</code>、
<code>scripts/lotus_geometry.js</code>、<code>runs/lotus_geometry_segments.json</code>、
<code>design/19_蓮花_四相位.png</code>、<code>runs/lotus_3d_gate.json</code></li>
<li>step-36 鼓腹陶罐 3D：<code>vessel_3d.html</code>、
<code>runs/vessel_truth/measurements.json</code>、<code>runs/vessel_3d_data.json</code>、
<code>design/18_鼓腹陶罐_3D四相位.png</code>、<code>runs/vessel_3d_gate.json</code></li>
<li>step-35 落实链：<code>claim_chain_result.html</code>、
<code>design/17_落實鏈_吃一塹長一智.svg / .png</code>、<code>runs/claim_chain/registry.json</code>、
<code>runs/claim_chain_gate.json</code></li>
<li>step-34 长高比升级：<code>washer_ratio_result.html</code>、<code>washer_3d_v2.html</code>、
<code>design/16_水洗長高比升級_對照板.svg / .png</code>、<code>specs/washer_biconical_v2_truth.json</code>、
<code>runs/washer_biconical_v2/</code>、<code>runs/washer_ratio_gate.json</code></li>
<li>step-33 水洗升级：<code>washer_upgrade_result.html</code>、
<code>washer_3d_upgraded.html</code>、<code>design/15_水洗升級_審核結論落地.svg / .png</code>、
<code>projects/bodhi-water-washer/ratio_profile/</code>、<code>runs/washer_upgrade/</code>、
<code>runs/washer_upgrade_gate.json</code></li>
<li>step-32 专家组队审核：<code>expert_audit_result.html</code>、
<code>design/14_專家組隊全倉審核_長寬比專題.svg / .png</code>、<code>runs/expert_audit/</code>、
<code>runs/expert_audit_gate.json</code></li>
<li>step-31 水洗形制真源：<code>washer_form_result.html</code>、
<code>design/13_水写真源形制_對照板.svg / .png</code>、<code>specs/washer_biconical_truth.json</code>、
<code>runs/washer_biconical/</code>、<code>runs/washer_form_truth/</code>、
<code>projects/bodhi-water-washer/form_truth/</code>、<code>runs/washer_form_gate.json</code></li>
<li>step-30 水洗 3D 可旋转：<code>washer_3d.html</code>、
<code>design/12_水洗3D可旋轉_靜態預覽.png</code>、<code>runs/washer_3d_data.json</code>、
<code>runs/washer_3d_runtime.json</code>、<code>runs/washer_3d_gate.json</code></li>
<li>step-29 升级已有项目：各案例 <code>line_profile/</code>、
<code>design/11_已有項目升級_四案例線譜系.svg / .png</code>、<code>project_upgrade_result.html</code>、
<code>runs/project_upgrade/upgrade.json</code> / <code>known_conflicts.json</code> /
<code>runs/project_upgrade_gate.json</code></li>
<li>step-28 用起来：<code>design/10_線分布律驅動設計板.svg / .png</code>、
<code>design/line_points.csv</code>（214 行纯线段端点）、<code>line_density_result.html</code>、
<code>runs/line_density_design/experiments.json</code>、<code>runs/line_density_gate.json</code></li>
<li>step-26 已知案例双分析：<code>design/09_已知案例雙分析_無礙壺與水洗.svg / .png</code>、
<code>case_dual_result.html</code>（单文件零外链）、<code>runs/case_dual_analysis/experiments.json</code>
（含 360 逐度序列）、<code>runs/case_dual_gate.json</code></li>
<li>step-25 双实验：<code>design/08_雙實驗_球體與正方體.svg / .png</code>、
<code>two_body_result.html</code>（单文件零外链）、<code>runs/two_body_experiments/experiments.json</code>
（含 360 逐度序列 + 两份 obj）、<code>runs/two_body_gate.json</code></li>
<li>step-24 回转体重建：<code>design/07_回轉體重建_等寬與對稱.svg / .png</code>、
<code>runs/washer_rotational/</code>（四格式 + 适用性 manifest）、<code>runs/rotational_rebuild_gate.json</code></li>
<li>step-23 迭代成果板：<code>design/06_迭代成果_量綱與B網格.svg / .png</code>、
<code>design/dimension_registry.json</code>、<code>design/B_mesh/</code>（obj/stl/glb）</li>
<li>step-22 完美设计对照板：<code>design/05_完美設計_雙形制對照板.svg / .png</code>、
<code>design/perfect_design.json</code>、<code>design/curve_points_B.csv</code></li>
<li>step-21 设计细部图：<code>design/04_壺嘴設計細部圖.svg / .png</code>；
可导入数据：<code>design/curve_points.csv</code> + <code>design/rhino_import.py</code></li>
</ul>

<h2 id="honest">八、誠實邊界</h2>
<ul>
<li>概念級線框與效果圖，<b>非工程圖紙</b>；UNSET 未填，不可直接加工 / 注漿 / 燒成。</li>
<li>新真源與歷史真源覆蓋差 0.0814 / 0.2771，均為 AI 生成圖；仲裁是<b>複刻紀律</b>，非圖像真實性判斷。</li>
<li>俯視 408/419 的 2.7% 差異按用戶點名歸一，屬概念口徑；環數為列能量峰估計、非逐圈計數。</li>
<li>側視 U 環 / 葉形 / 圓口與俯視直帶為<b>視圖專屬表現層</b>，非三維本體投影；三欄縮放不自洽按各自歸一。</li>
<li>step-38 创造性复刻：1234D 为概念口径离散量，离散有向体积和 ≠ 封闭壳体体积；第二/三路径是同几何独立实现、非外部真值；TASK-116 归属仍待点名。</li>
<li>step-37 复刻类任务：用户离线版只作形制与交互参考，其内联引擎源码明确不生效；TASK-114 归属仍待点名；n 为显示层等角重采样示意。</li>
<li>step-36 真出 3D 产物但不裁决归属：TASK-112 仍待点名；32 段等角环为显示层重采样示意，非真源 17 经线逐线复刻。</li>
<li>step-35 为机制轮：未改几何/阈值/真源/旧档；87 节点为权威位点收敛非穷尽全库字面；反事实仅内存注入。</li>
<li>step-34 为几何修正轮：H/D 由 0.7143 校正到 0.6049，旧档降历史旁证不删不改名；
轴测/产品视角读数含俯角与阴影、彼此不自洽仍只登记；v2 概念级网格非工程壳体。</li>
<li>step-33 升级只在认知/表现层，几何 hash 逐字节一致；25 节点为水洗关键声明登记非穷尽全库字面；
名义 350/250/200 冲突 3 条仍只登记；R66-F1 派单关闭后挂起剩 5 项。</li>
<li>step-32 审核台为只读轮、未改真源/spec/dna/阈值；台账 25 节点为关键声明登记非穷尽全库字面；
全仓数字随新增证据自指递增；元认知自评 97/100 但真值侧仍须人类接入。</li>
<li>step-31 AI 真源為微橢圓（環半徑方向起伏 ~7%）、名義標註與像素不自洽已逐條登記；
形制按像素實測比例建模、不取標註平均；新網格概念級、非 NURBS/工程殼體；足徑按實測 188.754 而非標註 200。</li>
<li>step-30 n 滑塊為顯示層等角重採樣示意、不改網格/spec/真源；
Canvas 為正交投影 + 深度排序、非透視渲染；無頭驗證為 mock DOM/Canvas 的語義級真跑，非瀏覽器截圖。</li>
<li>step-29 視圖是平面等角線示意、<b>非各案例真實三維輪廓復刻</b>；
三條矛盾只登記不擅修；舊檔一字未改由門 U-3 機檢。</li>
<li>step-28 低/高密度是同一幾何的呈現切換、<b>非兩把壺</b>；解析 1−cos(π/n) 是連續方位上界，
360 整數度方位採樣誤差有界（最大 0.003304）；Z1 收斂比差距為認知重述、非數值閉合；UNSET 未填。</li>
<li>step-26 為<b>只讀分析</b>：2D 真源 / wire6 / spec / dna / 既有網格一行未改；
2D 像素測量含題頭文字與網格斷點噪聲；無礙壺 3D 代理非 2D 母版三維重建；
wire6 內容與案例名矛盾只登記不修正；UNSET 未填。</li>
<li>step-25 球為 <b>1024 點離散凸包、非解析曲面</b>；Fibonacci 360 方向未採到精確體對角，
面積場極差比網格 1.6862 vs 解析 √3（採樣誤差 2.65%）；解析真值與網格實測分別判定；
對稱群階為群論結論、非網格實算；UNSET 未填。</li>
<li>step-24 為 32 邊形離散網格（起伏非嚴格 0）、<b>非 B-Rep / STEP</b>；
元素表「寬 200 / 高 250」與 spec「寬 120 / 高 108」兩套口徑仍並存未強行擬合；UNSET 未填。</li>
<li>step-23 仍<b>無 NURBS 曲面、未重跑 SDF/工程殼體、無實測/真人評審</b>；
獨立路徑弱化同源自證但不等于外部驗證；凸出 approx 0.2285 為不同量綱、不冒充 0.221；UNSET 未填。</li>
<li>「完美設計」= <b>設計空間閉合</b>（兩形制可產出/切換/檢驗/導出），非字面 100% 工程複刻；
A/B 形制不裁決、UNSET 未填、SDF/工程殼體未重跑。</li>
<li>step-21 校正的是<b>文字層過期快照</b>（38.1→60.49、0.714→0.600），幾何層本就正確；
step-22 量綱澄清：0.221 與圓形斷面非互斥，B 楔形分支已達 0.221；TASK-093 兩形制皆合法、不裁決。</li>
<li>Rhino 三輪交付的是<b>指導口徑</b>，非可加工 NURBS 工程曲面；菜單名與選項隨版本差異均標「需試錯驗證」；
止口間隙 / 收縮率 / 燒成公差 UNSET 未填；P6~P9 仍為手冊階段口徑。</li>
<li><b>形制衝突未裁決</b>：楔形方口 vs 圓形斷面，等用戶點名（TASK-093）。</li>
<li>沙箱網路策略攔 github.io，線上渲染靠 API 的 <code>built</code> 狀態、遠端檔樹與本機靜態服務驗證，無法從這邊在線點開確認。</li>
</ul>
</main>
<footer>萬有靈助 · 器物造像｜step-20 進度與結果展示｜單文件零外鏈，可離線雙擊</footer>
</body></html>"""

# ---- G-08 预防性检查：资源外链必须为零（导航 a[href] 不计）----
res=re.findall(r'(?:src|href)\s*=\s*["\'](https?://[^"\']+)',HTML)
res=[u for u in res if not u.startswith("data:")]
external=[u for u in res if "github.com" not in u and "github.io" not in u]
# 资源标签（img/link/script）里的 http 一律不允许
external+=re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\'](https?://[^"\']+)',HTML)
assert len(external)==0,f"external_resource_refs: {external}"
OUT.write_text(HTML,encoding="utf-8")
print(json.dumps({"file":str(OUT),"bytes":OUT.stat().st_size,
 "embedded_images":len(IMGS),"embedded_kb":round(total_kb),
 "external_resource_refs":0,"gate":f"{h17['passed']}/{h17['total']}",
 "phase":s["next_zone"]},ensure_ascii=False,indent=1))
