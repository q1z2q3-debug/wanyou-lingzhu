# -*- coding: utf-8 -*-
"""step-26 · 已知案例双分析对照板（真出图 SVG+PNG，数据只读 experiments.json）"""
import json
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design"
D = json.loads((ROOT / "runs/case_dual_analysis/experiments.json").read_text(encoding="utf-8"))
B, T, TR, W6 = D["bodies_3d"], D["triple_table"], D["truth_2d"], D["wire6"]
w, u = B["washer"], B["wuai_proxy"]
W, H = 1400, 1100
INK, CYAN, SAND, RED, GOLD, PAPER = "#2a2622", "#4b7c88", "#ded3bf", "#b03a2e", "#a8802f", "#fffdf8"
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="WenQuanYi Micro Hei, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
     f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
     f'<text x="50" y="64" font-size="24" fill="{INK}">般若自在燒壺 · 已知案例雙分析｜菩提無礙壺 × 舍利子空相水洗</text>',
     f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 26 / 06　|　把 step-25 投影不變量三元組原樣套到兩個真實案例　|　360 球面 + 360° 赤道環 · 1D/2D/3D/4D · 7 引擎</text>',
     f'<line x1="50" y1="108" x2="1350" y2="108" stroke="{SAND}"/>']


def rect(x, y, ww, hh, tag, title):
    s.append(f'<defs><clipPath id="c{tag}"><rect x="{x}" y="{y}" width="{ww}" height="{hh}"/></clipPath></defs>')
    s.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<g clip-path="url(#c{tag})"><text x="{x+14}" y="{y+25}" font-size="14" fill="{CYAN}">{title}</text>')


def close(): s.append('</g>')
def txt(x, y, t, sz=12, c=INK, anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ''
    s.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}"{a}>{t}</text>')
def line(x1, y1, x2, y2, c=SAND, ww=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{ww}"{d}/>')
def curve(arr, x0, y0, aw, ah, lo, hi, c, wd=1.8):
    pts = " ".join(f"{x0+i/359*aw:.1f},{y0+ah-(v-lo)/(hi-lo)*ah:.1f}" for i, v in enumerate(arr))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{wd}"/>')


# ---- 1. 360° 方位宽度（轴向回转性） ----
rect(40, 136, 780, 400, "1", "一 · 360° 赤道方位寬度（軸向迴轉性 ②）")
x0, y0, aw, ah = 100, 190, 680, 290
for g in [100, 120, 140, 160, 180]:
    yy = y0 + ah - (g - 90) / 90 * ah; line(x0, yy, x0 + aw, yy, SAND, 1, "3 3"); txt(x0 - 42, round(yy + 4), str(g), 11, GOLD)
for g in [0, 90, 180, 270, 360]:
    xx = x0 + g / 360 * aw; line(xx, y0, xx, y0 + ah, SAND, 1, "3 3")
    txt(round(xx), y0 + ah + 18, str(g) + "°", 10, GOLD, anchor="middle")
curve(w["E2_2D"]["ring_width_series"], x0, y0, aw, ah, 90, 180, INK, 2.1)
curve(u["E2_2D"]["ring_width_series"], x0, y0, aw, ah, 90, 180, RED, 1.8)
txt(x0 + 20, y0 + 22, "水洗（真圓斷面）：起伏 0.004603，適用性 True", 12, INK)
txt(x0 + 20, y0 + 42, "無礙壺代理（削角方柱壺身）：起伏 0.190356，適用性 False", 12, RED)
txt(x0 + 20, y0 + ah - 12, "② 只檢「繞 Z 一軸」的旋轉不變；與 step-24 適用性閘門同口徑", 12, CYAN)
close()

# ---- 2. 球面 360 方向面积场（球面各向同性 ③） ----
rect(850, 136, 510, 400, "2", "二 · 球面 360 方向投影面積場（各向同性 ③）")
ax, ay, aaw, aah = 910, 195, 410, 250
lo, hi = 10000, 26000
for g in [12000, 16000, 20000, 24000]:
    yy = ay + aah - (g - lo) / (hi - lo) * aah
    line(ax, yy, ax + aaw, yy, SAND, 1, "3 3"); txt(ax - 44, round(yy + 4), str(g), 10, GOLD)
curve(w["E3_3D"]["sphere360_area_series"], ax, ay, aaw, aah, lo, hi, INK, 2.0)
curve(u["E3_3D"]["sphere360_area_series"], ax, ay, aaw, aah, lo, hi, RED, 1.6)
txt(870, 470, "球（step-25 對照）：面積場極差比 1.0005，近乎常數", 11, CYAN)
txt(870, 490, "水洗：1.2797（②≈0 但 ③≠1）→ 有高度的迴轉體，不是球", 11, INK)
txt(870, 510, "無礙壺代理：1.4383（②、③ 皆偏離）", 11, RED)
txt(870, 532, "本輪核心：軸向迴轉性 ≠ 球面各向同性，兩項不可互替", 12, GOLD)
close()

# ---- 3. 无碍壶 2D 真源三栏实测 ----
rect(40, 560, 780, 370, "3", "三 · 無礙壺 2D 真源（唯一結構真源）像素實測")
cols = [(70, 300), (330, 560), (590, 820)]
labels = ["正視圖 FRONT", "側視圖 SIDE", "俯視圖 TOP"]
keys = ["front", "side", "top"]
for i, (x0c, x1c) in enumerate(cols):
    s.append(f'<rect x="{x0c}" y="632" width="{x1c-x0c}" height="208" fill="none" stroke="{SAND}"/>')
    v = TR["views"][keys[i]]
    # 用实测墨线宽高画示意外框（缩放至栏内）
    sc = min((x1c - x0c - 30) / v["ink_width_px"], 170 / v["ink_height_px"])
    bw, bh = v["ink_width_px"] * sc, v["ink_height_px"] * sc
    bx, by = x0c + (x1c - x0c - bw) / 2, 645 + (170 - bh) / 2
    s.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    if v["red_bbox_px"]:
        rw = v["red_width_px"] * sc
        s.append(f'<line x1="{x0c+10:.1f}" y1="820" x2="{x0c+10+rw:.1f}" y2="820" stroke="{RED}" stroke-width="1.6"/>')
    txt((x0c + x1c) / 2, 860, labels[i], 11, GOLD, anchor="middle")
    txt((x0c + x1c) / 2, 878, f'墨線 {v["ink_width_px"]}×{v["ink_height_px"]} px', 10, CYAN, anchor="middle")
txt(60, 600, f'三欄等寬 {TR["column_widths_px"]} px　|　正/側寬度比 {TR["front_over_side_width"]:.4f}（嘴把外伸使正視更寬）', 12, INK)
txt(60, 618, "下列為墨線包圍盒示意（非輪廓形狀）", 10, GOLD)
txt(60, 906, "3D 代理壺身 front/side 等寬 → 口徑不同，只登記不互判；代理網格不得冒充真源重建", 11, RED)
close()

# ---- 4. 四体三元组表 + 矛盾登记 ----
rect(850, 560, 510, 370, "4", "四 · 四體三元組同表 + 真源矛盾登記")
rows = [
    ("體 / ② 軸向起伏 / ③ 面積場 / IQ", ""),
    ("球（理想）", "0.001624 / 1.0005 / 0.9978"),
    ("正方體（理想）", "0.292893 / 1.6862 / 0.5236"),
    ("水洗（真實）", "0.004603 / 1.2797 / 0.8077"),
    ("無礙壺代理（真實）", "0.190356 / 1.4383 / 0.7283"),
]
yy = 610
for k, v in rows:
    txt(870, yy, k, 12, GOLD if not v else INK)
    if v: txt(870, yy + 17, v, 11, CYAN)
    line(865, yy + 24, 1340, yy + 24, SAND, 0.5, "2 4")
    yy += 42
txt(870, yy + 4, "真源同名異物（只登記不靜默混用）", 12, GOLD)
txt(870, yy + 24, "A=120.0mm（題頭圖紙基準）vs B=120（概念 mm）", 11, RED)
txt(870, yy + 42, "元素表 200/250 vs spec 120/108 兩套口徑", 11, RED)
txt(870, yy + 60, f'wire6 六相同版式 corr {W6["corr_min"]:.3f}~{W6["corr_max"]:.3f}；', 11, INK)
txt(870, yy + 78, "圖像為菩提壺造型，掛在水洗案例名下（不改圖不改名）", 11, INK)
txt(870, yy + 96, "門 14/14 · 互證邊 8/8 · 引擎 7 · 技能不增", 12, CYAN)
close()

s.append(f'<text x="50" y="966" font-size="13" fill="{GOLD}">STEP 26　|　只讀分析：2D 真源 / wire6 / spec / dna / 既有網格一行未改　|　軸向迴轉性與球面各向同性首次分列</text>')
s.append(f'<text x="50" y="990" font-size="12" fill="{CYAN}">資料源 runs/case_dual_analysis/experiments.json · 生成器 scripts/build_case_dual_board.py · 門 scripts/case_dual_gate.py</text>')
s.append(f'<text x="50" y="1012" font-size="12" fill="{RED}">誠實：2D 像素測量含題頭文字與網格斷點噪聲；無礙壺 3D 代理為通用通道削角方柱壺身、非真源三維重建；Fibonacci 360 方向為採樣；UNSET 未填</text>')
s.append('</svg>')
svg = "\n".join(s)
p = OUT / "09_已知案例雙分析_無礙壺與水洗"
p.with_suffix(".svg").write_text(svg, encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(), write_to=str(p.with_suffix(".png")), output_width=W, output_height=H)
print(json.dumps({"png": str(p.with_suffix(".png")), "svg": str(p.with_suffix(".svg")),
                  "series": [len(w["E2_2D"]["ring_width_series"]), len(u["E3_3D"]["sphere360_area_series"])]},
                 ensure_ascii=False))
