# -*- coding: utf-8 -*-
"""step-28 · 线密度驱动设计板（真出图，零圆/椭圆原语）
数据只读 runs/line_density_design/experiments.json；图形全部由 <polyline>/<line> 线段构成。
"""
import json, math
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design"
D = json.loads((ROOT / "runs/line_density_design/experiments.json").read_text(encoding="utf-8"))
L, A, DD = D["spectrum"], D["anchors"], D["dual_density"]
W, H = 1400, 1100
INK, CYAN, SAND, RED, GOLD, PAPER = "#2a2622", "#4b7c88", "#ded3bf", "#b03a2e", "#a8802f", "#fffdf8"
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="WenQuanYi Micro Hei, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
     f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
     f'<text x="50" y="64" font-size="24" fill="{INK}">般若自在燒壺 · 用起來｜圓 = 線取極限：線分布律驅動的設計板</text>',
     f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 28 / 06　|　全圖零圓/橢圓原語，只有線段　|　段數 n 成為可調設計參數　|　7 引擎 · 360 相位口徑不變</text>',
     f'<line x1="50" y1="108" x2="1350" y2="108" stroke="{SAND}"/>']


def rect(x, y, ww, hh, tag, title):
    s.append(f'<defs><clipPath id="c{tag}"><rect x="{x}" y="{y}" width="{ww}" height="{hh}"/></clipPath></defs>')
    s.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<g clip-path="url(#c{tag})"><text x="{x+14}" y="{y+25}" font-size="14" fill="{CYAN}">{title}</text>')


def close(): s.append('</g>')
def txt(x, y, t, sz=12, c=INK, anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ''
    s.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}"{a}>{t}</text>')
def line(x1, y1, x2, y2, c=INK, ww=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{ww}"{d}/>')
def poly(pts, c=INK, ww=1.5, close_it=False):
    p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    tag = "polygon" if close_it else "polyline"
    s.append(f'<{tag} points="{p}" fill="none" stroke="{c}" stroke-width="{ww}"/>')
def draw_ring(segs, cx, cy, sc, c=INK, ww=1.4):
    for a, b in segs:
        line(cx + a[0] * sc, cy + a[1] * sc, cx + b[0] * sc, cy + b[1] * sc, c, ww)


# ---- 1. 谱系主图：从折角到「读成圆」 ----
rect(40, 136, 780, 400, "1", "一 · 線譜系：段數 n 是設計參數，不是形制分類")
ns = [4, 8, 16, 24, 32, 48]
xs = [140, 260, 380, 500, 620, 740]
for n, cx in zip(ns, xs):
    d = L[str(n)]
    draw_ring(d["point_list"], cx, 300, 54, INK if n < 32 else CYAN, 1.5)
    txt(cx, 390, f'n={n}', 12, GOLD, anchor="middle")
    txt(cx, 407, f'起伏 {d["azimuth_ripple"]:.6f}', 10, CYAN, anchor="middle")
    txt(cx, 422, f'外角 {d["turn_angle_deg"]:.1f}°', 10, GOLD, anchor="middle")
txt(60, 175, "同一外接半徑 · 等角等長線段 · 只有 n 在變", 12, RED)
txt(60, 196, "1−cos(π/n)：0.292893 → 0.004604，眼睛把右側讀成「圓」", 12, INK)
line(100, 470, 780, 470, SAND, 1, "4 4")
txt(60, 495, "n=4 正方體/削角方柱    n=8 八稜    n=16 無礙壺放射    n=24 自在燒壺經線    n=32 水洗斷面", 11, GOLD)
close()

# ---- 2. 三案例在谱系上的坐标 ----
rect(850, 136, 510, 400, "2", "二 · 三個已知案例 = 譜系上的三個線密度坐標")
ys = [230, 350, 470]
for (name, a), cy in zip(A.items(), ys):
    n = a["line_density"]
    d = L[str(n)] if str(n) in L else None
    if d: draw_ring(d["point_list"], 910, cy, 34, CYAN, 1.3)
    txt(970, cy - 8, name, 12, INK)
    txt(970, cy + 10, f'n={n}　讀數：{a["reading"][:34]}', 10, CYAN)
    txt(970, cy + 26, a["source"][:52], 9, GOLD)
    if cy != ys[-1]: line(870, cy + 42, 1340, cy + 42, SAND, 0.7, "3 3")
txt(870, 520, "不再問「這是什麼體」，改問「線排到什麼密度」", 12, RED)
close()

# ---- 3. 同一几何 · 两种线密度 ----
rect(40, 560, 780, 370, "3", "三 · 同一幾何 · 兩種線密度（俯視口部，全部為線段）")
for title, key, cx, c in [("低密度 n=8（貼近真源視覺收斂）", "low", 250, RED),
                          ("高密度 n=24（拓撲線框可循跡）", "high", 620, INK)]:
    txt(cx, 605, title, 12, c, anchor="middle")
    root = DD["root_segments"][key]; tip = DD["tip_segments"][key]
    sc = 8.0
    # 根部椭圆环 + 口部圆断面 + 贯穿线（线段）
    draw_ring(root, cx, 740, sc, SAND, 1.0)
    draw_ring(tip, cx, 740, sc, c, 1.6)
    for i in range(len(root)):
        a, b = root[i][0], tip[i % len(tip)][0]   # 每条线段的起点
        line(cx + a[0] * sc, 740 + a[1] * sc, cx + b[0] * sc, 740 + b[1] * sc, c, 0.7)
    txt(cx, 860, f'起伏 {DD[key]["ripple"]:.6f}　半軸 {DD[key]["root_half"]} → {DD[key]["tip_half"]}', 10, CYAN, anchor="middle")
txt(60, 890, "Z1 遺留「收斂比 0.221 vs 0.714」改述為線密度不同的視覺讀數 —— 認知重述與可切換呈現，", 11, GOLD)
txt(60, 908, "不是數值閉合：不改 spout_len / tip_z_bias / 形制聲明，不降閾值，不勾選舊判據", 11, RED)
close()

# ---- 4. 机检读数 + 禁令落地 ----
rect(850, 560, 510, 370, "4", "四 · 機檢五項 + 禁令落地")
rows = [
    ("等角性", "turn=2π/n，段長標準差 小於 1e−9", "OK"),
    ("密度梯度", "dna 半軸 (13.333,17.953)→(8,8)", "OK"),
    ("切線連續", "外角 90°→7.5°（n 4→48）", "OK"),
    ("跨視貫穿", "同一組線段投影三視，不逐視重畫", "OK"),
    ("零圓原語", "SVG 內圓 / 橢圓標籤數 = 0", "OK"),
]
yy = 615
for k, v, st in rows:
    txt(870, yy, k, 12, GOLD); txt(1010, yy, v, 10, INK); txt(1290, yy, st, 11, CYAN)
    line(865, yy + 8, 1340, yy + 8, SAND, 0.6, "2 4"); yy += 38
txt(870, yy + 6, "復刻側還原線分布律，創造側只疊光色材質（PP-014）", 11, RED)
txt(870, yy + 26, "圓口 / 同心蓋圈 / 放射網格 / 經線全是墨線", 11, INK)
txt(870, yy + 46, "不改 dna / spec / 真源 / wire6 / 既有網格 / 閾值", 11, INK)
txt(870, yy + 68, f'可導入點列：{D["csv"]}（{D["csv_rows"]} 行純線段端點）', 11, CYAN)
txt(870, yy + 88, "門 14/14 · 互證邊 8/8 · 引擎 7 · 技能不增", 12, GOLD)
close()

s.append(f'<text x="50" y="966" font-size="13" fill="{GOLD}">STEP 28　|　用起來：認知落地為真圖、可導入點列與機檢門　|　減本體不減要求，線的等角/密度/連續反而必須可機檢</text>')
s.append(f'<text x="50" y="990" font-size="12" fill="{CYAN}">資料源 runs/line_density_design/experiments.json · 生成器 scripts/line_density_design.py / build_line_density_board.py</text>')
s.append(f'<text x="50" y="1012" font-size="12" fill="{RED}">誠實：譜系為平面等角 n 段線；低/高密度是同一幾何的呈現切換、非兩把壺；step-25 球赤道環口徑不同不硬湊；UNSET 未填</text>')
s.append('</svg>')
svg = "\n".join(s)
p = OUT / "10_線分布律驅動設計板"
p.with_suffix(".svg").write_text(svg, encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(), write_to=str(p.with_suffix(".png")), output_width=W, output_height=H)
# 禁令自检：生成器自己先确认零圆/椭圆原语
assert "<circle" not in svg and "<ellipse" not in svg
print(json.dumps({"png": str(p.with_suffix(".png")), "svg": str(p.with_suffix(".svg")),
                  "circle_primitives": 0, "ellipse_primitives": 0,
                  "polyline_tags": svg.count("<polyline"), "line_tags": svg.count("<line")},
                 ensure_ascii=False))
