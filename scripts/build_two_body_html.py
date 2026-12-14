# -*- coding: utf-8 -*-
"""step-25 · 双实验结果展示（单文件零外链，内嵌对照板）"""
import base64, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
D=json.loads((ROOT/"runs/two_body_experiments/experiments.json").read_text(encoding="utf-8"))
G=json.loads((ROOT/"runs/two_body_gate.json").read_text(encoding="utf-8"))
PNG=ROOT/"design/08_雙實驗_球體與正方體.png"
img="data:image/png;base64,"+base64.b64encode(PNG.read_bytes()).decode()
B=D["bodies"];S,C=B["sphere"],B["cube"]
H=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>球体 × 正方体 · 双实验结果展示｜step-25</title>
<style>body{{margin:0;background:#f6f1e7;color:#2a2622;font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;line-height:1.75}}
.wrap{{max-width:960px;margin:0 auto;padding:24px 16px 60px}}h1{{font-size:22px;letter-spacing:1px;margin:0 0 6px}}
h2{{font-size:17px;margin:28px 0 10px;border-left:4px solid #a8802f;padding-left:10px}}
.sub{{color:#7a6f5c;font-size:13px;margin-bottom:16px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.card{{flex:1;min-width:160px;background:#fffdf8;border-left:3px solid #4b7c88;padding:10px 12px;font-size:13px}}
.card b{{display:block;font-size:17px;color:#a8802f}}
img{{width:100%;border:1px solid #ded3bf;display:block;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:13px;background:#fffdf8}}
td,th{{border-bottom:1px solid #ded3bf;padding:7px 9px;text-align:left}}th{{color:#a8802f}}
.note{{background:#fffdf8;border-left:4px solid #a8802f;padding:10px 14px;font-size:13px;margin:14px 0}}
.warn{{border-left-color:#b03a2e;color:#7a352c}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:12px}}
a{{color:#8a6a24}}footer{{margin-top:30px;color:#7a6f5c;font-size:12px}}</style></head><body><div class="wrap">
<h1>球体 × 正方体 · 双实验结果展示</h1>
<div class="sub">STEP 25　|　完整 360 视角 + 1D/2D/3D/4D 映射关系　|　7 引擎相位对齐 · 6 条相邻维边 + 1 闭环　|　单文件零外链</div>
<div class="note"><b>一句话结论</b>：不是维度不够，是<b>同一层里选错了判据</b>。球与正方体三视包围盒同为 120×120×120、1D 的 S/V 同为 0.05；换等周商、投影面积、360 方位起伏、面积场极差比，立刻分开。由此反哺出「投影不变量三元组」，深化 <code>projection-visibility</code> 技能。</div>
<div class="cards">
<div class="card"><b>14/14</b>双实验门全过</div>
<div class="card"><b>7/7</b>相邻维互证边 + 闭环</div>
<div class="card"><b>360+360</b>球面方向 / 赤道方位</div>
<div class="card"><b>7</b>引擎数未增</div></div>
<h2>一 · 对照板（四窗口：360 曲线 / 三视包围盒 / 四层映射 / 面积场）</h2>
<img src="{img}" alt="双实验对照板">
<h2>二 · 1D / 2D / 3D / 4D 分层映射</h2>
<table><tr><th>维</th><th>分不开（同名异物）</th><th>分得开（正确判据）</th></tr>
<tr><td>1D</td><td>S/V 皆 0.05</td><td>等周商 1.0 vs π/6≈0.5236</td></tr>
<tr><td>2D</td><td>三视包围盒皆 120×120×120</td><td>投影面积 πR²=11309.73 vs a²=14400</td></tr>
<tr><td>3D</td><td>Cauchy 恒等式各自成立</td><td>面积场极差比 1 vs √3；O(3) vs 24 阶</td></tr>
<tr><td>4D</td><td>尺度扰动形制向量均零漂移</td><td>S/V 正比於 1/λ；群阶不随尺度变</td></tr></table>
<h2>三 · 投影不变量三元组（本轮反哺的新机检项）</h2>
<table><tr><th>判据</th><th>球</th><th>正方体</th></tr>
<tr><td>① Cauchy：平均投影面积 = 表面积/4</td><td>11309.73（误差 8e−06）</td><td>21600（误差 7.4e−05）</td></tr>
<tr><td>② 360° 方位宽度起伏</td><td>0.001624（解析 0）</td><td>0.292893 = 1−1/√2</td></tr>
<tr><td>③ 投影面积场极差比</td><td>1.0005（解析 1）</td><td>1.6862（解析 √3）</td></tr></table>
<div class="note"><b>禁令</b>：严禁以三视包围盒 / 正视侧视等宽 / 1D 的 S/V 判定形制或回转性；
严禁把解析真值与离散网格实测混作同一测量对象。判据不过时先查测量对象定义与量纲，不改几何、不放宽阈值。
正方体 0.292893 与 step-24 削角方柱同属「离散对称家族」，不是回转体的近似值。</div>
<h2>四 · 诚实边界</h2>
<div class="note warn">球为 <b>1024 点 Fibonacci 凸包</b>、非解析曲面（bbox 119.881、IQ 0.997838、表面积离散误差 0.30%）；
正方体 8 顶点精确，但 Fibonacci 360 方向未采到精确体对角，面积场极差比网格 1.6862 vs 解析 √3（采样误差 2.65%）。
解析真值与网格实测分别判定；对称群阶为经典群论结论、非网格实算；UNSET 未填；
只升级既有技能，<b>引擎仍 7、技能不增、增长形态仍 15</b>。</div>
<h2>五 · 证据与复跑</h2>
<div class="note"><code>scripts/two_body_experiments.py</code> → <code>runs/two_body_experiments/experiments.json</code>（含 360 逐度序列）<br>
<code>scripts/build_two_body_board.py</code> → <code>design/08_雙實驗_球體與正方體.svg / .png</code><br>
<code>scripts/two_body_gate.py</code> → <code>runs/two_body_gate.json</code>（14/14）<br>
技能增量：<code>skills/projection-visibility/SKILL.md</code> §投影不变量三元组</div>
<footer>萬有靈助 · 器物造像　|　STEP 25　|　双实验：连续回转 vs 离散对称　|　本页 1 张内嵌图，0 个外部资源</footer>
</div></body></html>'''
p=ROOT/"two_body_result.html";p.write_text(H,encoding="utf-8")
ext=re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+',H)
print(json.dumps({"file":str(p),"bytes":p.stat().st_size,
 "embedded_images":H.count('data:image/png;base64,'),"external_resource_refs":len(ext)},ensure_ascii=False))
