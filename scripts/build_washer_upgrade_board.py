# -*- coding: utf-8 -*-
"""step-33 · 水洗升级对照板（纯线段，零圆/椭圆原语）"""
import json
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
UP = json.loads((ROOT / "runs/washer_upgrade/upgrade.json").read_text(encoding="utf-8"))
P = json.loads((ROOT / "projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json").read_text(encoding="utf-8"))
AUD = json.loads((ROOT / "runs/expert_audit/report.json").read_text(encoding="utf-8"))
INK, CYAN, SAND, RED, GOLD, PAPER, GREY = "#2a2622", "#4b7c88", "#ded3bf", "#b03a2e", "#a8802f", "#fffdf8", "#b9a98a"
W, H = 1400, 1120
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
     f'font-family="WenQuanYi Micro Hei, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
     f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
     f'<text x="50" y="64" font-size="23" fill="{INK}">舍利子空相水洗 · 升級：專家審核結論落地（長寬比量綱標籤推廣）</text>',
     f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 33 / 06　|　G-66 派單 R66-F1 關閉　|　'
     f'25 節點 × 四元組　|　幾何/網格/原頁逐位元組凍結　|　全圖零圓/橢圓原語</text>',
     f'<line x1="50" y1="108" x2="1350" y2="108" stroke="{SAND}"/>']

def esc(t): return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def txt(x, y, t, sz=12, c=INK, anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ''
    s.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}"{a}>{esc(t)}</text>')
def line(x1, y1, x2, y2, c=INK, ww=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{ww}"{d}/>')
PID = [0]
def panel(x, y, ww, hh, title):
    PID[0] += 1
    cid = f'up{PID[0]}'
    s.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{ww}" height="{hh}"/></clipPath></defs>')
    s.append(f'<g clip-path="url(#{cid})">')
    txt(x+14, y+26, title, 14, CYAN)
def end(): s.append('</g>')

# ---- 1 升级前后 ----
panel(40, 136, 660, 430, "一 · 升級前 → 升級後（8 項逐項可測）")
txt(58, 186, "審核面", 10, GOLD); txt(250, 186, "升級前（step-31）", 10, GOLD); txt(470, 186, "升級後（step-33）", 10, GOLD)
line(54, 194, 684, 194, SAND)
yy = 212
for b in UP["before_after"]:
    col = RED if b["kind"] == "frozen" else INK
    txt(58, yy, b["aspect"], 11, CYAN)
    txt(250, yy, str(b["before"])[:30], 9, GREY)
    txt(470, yy, str(b["after"])[:32], 9, col)
    line(54, yy+9, 684, yy+9, "#efe8d8", .7)
    yy += 42
txt(58, 540, "紅字 = 凍結項（未改）；黑字 = 新增認知/表現層", 10, RED)
end()

# ---- 2 量纲谱系（25 节点） ----
panel(720, 136, 640, 430, "二 · 水洗 25 節點量綱譜系（10 類定義 / 7 類命中）")
kinds = list(P["kinds"].keys())
colors = [INK, CYAN, RED, GOLD, GREY, "#8d8578", "#6a8f7a"]
import math
x0, aw = 780, 540
def lx(v):
    v = max(1e-3, min(1e3, abs(v)))
    return x0 + (math.log10(v) + 3) / 6 * aw
for dec in [-3,-2,-1,0,1,2,3]:
    xx = lx(10**dec); line(xx, 190, xx, 490, SAND, .6, "3 3")
    txt(xx, 508, f'10^{dec}', 9, GOLD, "middle")
used = []
for n in P["nodes"]:
    if n["kind"] not in used: used.append(n["kind"])
for i, k in enumerate(used):
    yy = 200 + i*30
    line(x0-34, yy, x0+aw+10, yy, "#efe8d8", .7)
    txt(742, yy+4, k[:20], 9, colors[i % len(colors)])
for n in P["nodes"]:
    ki = used.index(n["kind"]); xx, yy = lx(n["value"]), 200 + ki*30
    hi = n["id"] in ("W12","W13","W14","W15","W02","W20","W24","W25")
    line(xx, yy-6, xx, yy+6, RED if hi else colors[ki % len(colors)], 2.0)
for v in (11.04, 11.25, 0.004604, 0.004815):
    line(lx(v), 190, lx(v), 490, RED, .8, "5 4")
txt(760, 532, '紅虛線 = 兩組「值近 ≠ 同一量」：11.04/11.25°、0.004604/0.004815', 10, RED)
end()

# ---- 3 派单关闭 ----
panel(40, 590, 660, 350, "三 · G-66 派單關閉：0.0495 量綱標籤推廣")
txt(58, 646, "step-32 掛起 6 項　→　step-33 關閉 1 項　→　剩 5 項", 13, GOLD)
line(54, 658, 684, 658, SAND)
for i, q in enumerate(AUD["metacognition"]["pending"]):
    closed = "0.0495" in q
    txt(58, 684+i*28, ("✓ " if closed else "· ") + q[:52], 11, RED if closed else INK)
    if closed:
        line(74, 691+i*28, 74+min(560, len(q)*11), 691+i*28, RED, .9)
txt(58, 866, '關閉方式：把 kind + source + field + measure 推廣到水洗 25 個長寬比數值；'
             '不改任何數值 / 幾何 / 閾值', 10, CYAN)
txt(58, 888, '專家門 18/18 → 升級門 18/18；融合互證 4 條結論繼承', 10, GOLD)
end()

# ---- 4 几何冻结 ----
panel(720, 590, 640, 350, "四 · 幾何凍結：7 份舊檔 hash 逐位元組一致")
for i, (p, v) in enumerate(UP["frozen_hashes"].items()):
    yy = 646 + i*30
    txt(740, yy, p[:52], 10, INK)
    txt(1180, yy, v, 10, CYAN)
    line(735, yy+8, 1345, yy+8, "#efe8d8", .7)
txt(740, 860, '升級前後 spec 8 斷面 / 1024 面網格 / washer_3d.html 全未改', 10, GOLD)
txt(740, 882, '新頁 washer_3d_upgraded.html 只在原頁基底上新增量綱面板', 10, RED)
end()

txt(50, 980, '三問自檢：ledger = G-66/R66-F1　|　基準 = step-31 的 4 張有效真源（R49 不換真源）　|　'
             '不變清單 = 真源/spec/dna/元素表/網格/原頁/閾值/引擎 7/技能/增長形態 15/UNSET', 12, GOLD)
txt(50, 1006, '升級只發生在認知/表現層；值近 ≠ 同一量（11.04° 真源放射網 vs 11.25° 譜系座標，差 1.87%）；'
              '名義 350/250/200 衝突 3 條仍只登記', 11, RED)
txt(50, 1032, '誠實：AI 真源為微橢圓、標註與像素不自洽；概念級非工程圖紙；UNSET 未填；'
              '元認知 97/100，全綠 ≠ 元認知滿意', 11, CYAN)
txt(50, 1058, '可跑證據：scripts/washer_upgrade.py、build_washer_upgraded_3d.py、'
              'washer_upgraded_runtime.js、washer_upgrade_gate.py', 11, INK)
s.append('</svg>')
svg = "\n".join(s)
assert "<circle" not in svg and "<ellipse" not in svg
p = ROOT / "design/15_水洗升級_審核結論落地"
p.with_suffix(".svg").write_text(svg, encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(), write_to=str(p.with_suffix(".png")), output_width=W, output_height=H)
print(json.dumps({"svg": str(p.with_suffix(".svg")), "png": str(p.with_suffix(".png")),
                  "line_tags": svg.count("<line"), "circle": 0, "ellipse": 0}, ensure_ascii=False))
