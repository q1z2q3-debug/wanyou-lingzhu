# -*- coding: utf-8 -*-
"""进度总览 HTML（step-17 交付）· 单文件零外链、可复跑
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
 ("新真源全面升级门","12/12","step-17 本轮"),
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
<title>萬有靈助 · 般若自在燒壺 進度總覽（step-17）</title>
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
<div class="sub">step-17 新有效真源全面升級 · 整合審核第四輪 · 資料截至 main <code>bb6aa41</code>（488 檔案，工作區乾淨）</div>
</div></header>
<nav class="wrap" style="max-width:none">
<a href="#now">當前</a><a href="#chain">分區鏈</a><a href="#gates">全門</a>
<a href="#figs">圖證</a><a href="#pending">掛起</a><a href="#ver">版本線</a><a href="#links">連結</a><a href="#honest">邊界</a><a class="ext" href="rhino_guide.html">Rhino 建模指導</a><a class="ext" href="rhino_p2p3.html">P2/P3 實操</a><a class="ext" href="rhino_p4p5.html">P4/P5 實操</a>
</nav>
<main class="wrap">

<h2 id="now">一、當前狀態</h2>
<div class="cards">
<div class="card"><b>INTEGRATION</b><span>階段：六區全閉環，換擋整合審核</span></div>
<div class="card"><b>step-17</b><span>最新一輪，12/12 門、6/6 步</span></div>
<div class="card"><b>24 門全綠</b><span>本輪升級門 12/12，既有門未破壞</span></div>
<div class="card"><b>7 引擎</b><span>1D/2D/3D/4D + 融合/升維/360 認知環</span></div>
<div class="card"><b>488 檔案</b><span>本地/遠端一致，已同步 GitHub</span></div>
<div class="card"><b>98 / 100</b><span>按當前判據置信度，不宣稱完美</span></div>
</div>

<h3>本輪（step-17）做了什麼</h3>
<ul>
<li><b>有效真源更換</b>：兩張『拱門方形鑄鐵壺 三視圖』按 R49 成為當前有效真源，此前各版降歷史旁證。</li>
<li><b>長寬以俯視圖為準</b>：俯視八稜直邊 408×419px → <code>body_half_d=61.6176</code>；<code>body_half_w=60</code> 與 12 項高度鍵全凍結（「高沒問題」）。</li>
<li><b>手把 + 壺耳</b>：正視 0.7161 跨 / 34 環；俯視直帶 33 圈；側視粗藤管 + U 形環 + 葉形耳 + 圓口（4 → 33 條）。</li>
<li><b>壺嘴升級</b>：按新真源凸出 0.221 解最小聯合變量組 <code>L=30.9272 / bias=3.3178</code>，軸傾角仍 46.0。</li>
<li><b>複合量反噬修復</b>：平面尺度改後銘牌貼面脫開 1.1676mm → 按 half_d 派生修幾何層，未改閾值。</li>
<li><b>形制衝突顯式登記</b>：新真源楔形方口 vs R40 圓形斷面，不改聲明、派單 TASK-093 待點名。</li>
<li><b>歷史門遷移</b>：13 項斷言按 R45 階段快照 + R49 交接鏈平移，判據數與閾值一項未放寬。</li>
</ul>
<div class="note">本頁由 <code>scripts/build_progress_html.py</code> 可復跑生成；{len(IMGS)} 張圖全部 base64 內嵌（約 {round(total_kb)} KB），
雙擊即完整顯示、不依賴任何外部檔案。生成腳本末尾做外鏈資源斷言，結果 <code>external_resource_refs: 0</code>。</div>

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
 ("整合④ 新真源全面升級","12/12","step-17：本輪，四部件全面回歸"),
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
<li><b>v3.5.0</b> 三視圖線框 100% 適配；其後 step-08 ~ step-17 為 <code>main</code> 增量（tag 未重打，指向各自版本快照）</li>
<li>引擎第十至十六種增長：判據自審 / 指令驅動設計 / 相位對齊 / 產品收斂 / 真源回歸 / 區級 SOP / 跨區整合 / 複合量反噬檢測</li>
</ul>

<h2 id="links">七、線上連結</h2>
<ul>
<li>倉庫：<a class="ext" href="https://github.com/q1z2q3-debug/wanyou-lingzhu">github.com/q1z2q3-debug/wanyou-lingzhu</a>（main = <code>bb6aa41</code>）</li>
<li>四案例畫廊：<a class="ext" href="https://q1z2q3-debug.github.io/wanyou-lingzhu/gallery/">…/gallery/</a></li>
<li>融合互證解讀：<a class="ext" href="https://q1z2q3-debug.github.io/wanyou-lingzhu/runs/fusion/融合互證引擎解讀.html">…/runs/fusion/</a></li>
<li>概念級產品畫冊：<code>runs/concept_product/般若自在燒壺_概念級產品畫冊.html</code></li>
<li>本頁：<a class="ext" href="https://q1z2q3-debug.github.io/wanyou-lingzhu/progress.html">…/progress.html</a></li>
<li>Rhino 工业级建模指导（P0→P9）：<a class="ext" href="rhino_guide.html">rhino_guide.html</a></li>
<li>P2 开孔 + P3 壶嘴逐命令实操：<a class="ext" href="rhino_p2p3.html">rhino_p2p3.html</a></li>
<li>P4 壶把 + P5 壶盖/钮/气孔实操：<a class="ext" href="rhino_p4p5.html">rhino_p4p5.html</a></li>
</ul>

<h2 id="honest">八、誠實邊界</h2>
<ul>
<li>概念級線框與效果圖，<b>非工程圖紙</b>；UNSET 未填，不可直接加工 / 注漿 / 燒成。</li>
<li>新真源與歷史真源覆蓋差 0.0814 / 0.2771，均為 AI 生成圖；仲裁是<b>複刻紀律</b>，非圖像真實性判斷。</li>
<li>俯視 408/419 的 2.7% 差異按用戶點名歸一，屬概念口徑；環數為列能量峰估計、非逐圈計數。</li>
<li>側視 U 環 / 葉形 / 圓口與俯視直帶為<b>視圖專屬表現層</b>，非三維本體投影；三欄縮放不自洽按各自歸一。</li>
<li><b>形制衝突未裁決</b>：楔形方口 vs 圓形斷面，等用戶點名（TASK-093）。</li>
<li>沙箱網路策略攔 github.io，線上渲染靠 API 的 <code>built</code> 狀態、遠端檔樹與本機靜態服務驗證，無法從這邊在線點開確認。</li>
</ul>
</main>
<footer>萬有靈助 · 器物造像｜step-17 進度總覽｜單文件零外鏈，可離線雙擊</footer>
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
