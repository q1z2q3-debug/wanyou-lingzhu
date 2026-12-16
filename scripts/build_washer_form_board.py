# -*- coding: utf-8 -*-
"""step-31 · 水洗形制对照板（纯线段，零圆/椭圆原语）
数据源：runs/washer_form_truth/measurements.json、specs/washer_biconical_truth.json、
旧 specs/washer_rotational.json、runs/line_density_design/experiments.json
"""
import json, math
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "runs/washer_form_truth/measurements.json").read_text(encoding="utf-8"))
NEW = json.loads((ROOT / "specs/washer_biconical_truth.json").read_text(encoding="utf-8"))
OLD = json.loads((ROOT / "specs/washer_rotational.json").read_text(encoding="utf-8"))
LD = json.loads((ROOT / "runs/line_density_design/experiments.json").read_text(encoding="utf-8"))["spectrum"]
F, T = M["front_view"], M["top_view"]
INK, CYAN, SAND, RED, GOLD, PAPER = "#2a2622", "#4b7c88", "#ded3bf", "#b03a2e", "#a8802f", "#fffdf8"
W, H = 1400, 1100
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
     f'font-family="WenQuanYi Micro Hei, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
     f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
     f'<text x="50" y="64" font-size="23" fill="{INK}">般若自在燒壺 · 水洗形制真源仲裁與重建｜雙錐菱形</text>',
     f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 31 / 06　|　4 圖為有效真源（R49）　|　舊直壁筒降歷史旁證　|　全圖零圓/橢圓原語，只有線段</text>',
     f'<line x1="50" y1="108" x2="1350" y2="108" stroke="{SAND}"/>']


def esc(t): return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def txt(x, y, t, sz=12, c=INK, anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ''
    s.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}"{a}>{esc(t)}</text>')
def line(x1, y1, x2, y2, c=INK, ww=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{ww}"{d}/>')
PANEL_ID = [0]
def panel(x, y, ww, hh, title):
    PANEL_ID[0] += 1
    cid = f'p{PANEL_ID[0]}'
    s.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{ww}" height="{hh}"/></clipPath></defs>')
    s.append(f'<g clip-path="url(#{cid})">')
    txt(x+14, y+26, title, 14, CYAN)
def end(): s.append('</g>')
def ring_seg(cx, cy, rx, ry, n, c, ww=1.0):
    pts = [(cx+rx*math.cos(2*math.pi*k/n), cy+ry*math.sin(2*math.pi*k/n)) for k in range(n)]
    for k in range(n):
        a, b = pts[k], pts[(k+1) % n]
        line(a[0], a[1], b[0], b[1], c, ww)


# ---- 1 真源实测正视轮廓 + 俯视四环 ----
panel(40, 136, 660, 430, "一 · 真源實測（4 圖像素實算，非目測）")
cx, cy, sc = 200, 470, 0.46
# 正视轮廓：口 383 → 赤道 610 → 足 329（半宽）
pts = [(cx-383/2*sc, 175), (cx-610/2*sc, 320), (cx-329/2*sc, 470),
       (cx+329/2*sc, 470), (cx+610/2*sc, 320), (cx+383/2*sc, 175)]
for k in range(len(pts)):
    a, b = pts[k], pts[(k+1) % len(pts)]
    line(a[0], a[1], b[0], b[1], INK, 1.8)
line(cx, 150, cx, 500, GOLD, 0.8, "5 5")
line(60, 320, 340, 320, GOLD, 0.8, "5 5")
txt(70, 175, f'口 {F["mouth_width_px"]}px', 10, CYAN)
txt(70, 315, f'赤道 {F["equator_width_px"]}px（0.523·H 自底）', 10, RED)
txt(70, 490, f'足 {F["foot_width_px"]}px', 10, CYAN)
# 俯视四环（纯线段）
ox, oy, k2 = 510, 330, 0.235
for i, r in enumerate(T["ring_radii_px"]):
    ring_seg(ox, oy, r*k2, r*k2*0.985, 32, INK if i in (0, 3) else CYAN, 1.4 if i in (0, 3) else 1.0)
for k in range(32):
    t = 2*math.pi*k/32
    line(ox+T["ring_radii_px"][0]*k2*math.cos(t), oy+T["ring_radii_px"][0]*k2*.985*math.sin(t),
         ox+T["ring_radii_px"][-1]*k2*math.cos(t), oy+T["ring_radii_px"][-1]*k2*.985*math.sin(t), SAND, .6)
line(ox, 190, ox, 470, GOLD, .7, "5 5")
line(390, oy, 640, oy, GOLD, .7, "5 5")
txt(390, 500, f'俯視 4 組環比 {T["ring_ratio_to_outer"]}', 10, GOLD)
txt(390, 518, f'放射網 {T["radial_line_peaks"]} 峰 · 平均間隔 {T["radial_mean_gap_deg"]}°', 10, CYAN)
end()

# ---- 2 旧 spec vs 新 spec 母线 r(z) ----
panel(720, 136, 640, 430, "二 · 母線 r(z) 對照：舊直壁筒 ↔ 新雙錐菱形")
x0, y0, aw, ah = 770, 190, 540, 300
for g in [0.25, .5, .75, 1.0]:
    line(x0, y0+ah-g*ah, x0+aw, y0+ah-g*ah, SAND, .6, "3 3")
def curve(spec, c, ww):
    S = spec["sections"]; zz = [q[0] for q in S]; rr = [q[1] for q in S]
    Z, R = max(zz), max(rr)
    pts = [(x0+q[0]/Z*aw, y0+ah-q[1]/R*ah) for q in S]
    for k in range(len(pts)-1): line(pts[k][0], pts[k][1], pts[k+1][0], pts[k+1][1], c, ww)
    return pts
curve(OLD, "#b9a98a", 2.0)
curve(NEW, RED, 2.4)
txt(x0, y0-14, '橫軸 z/H　縱軸 r/r_max', 10, GOLD)
txt(x0, y0+ah+18, 'z=0（足）', 10, GOLD); txt(x0+aw-60, y0+ah+18, 'z=H（口）', 10, GOLD)
line(790, 520, 830, 520, "#b9a98a", 2.0); txt(838, 524, '舊 spec：r 54→60 持續 60mm 平台（近直壁筒）', 10, INK)
line(790, 540, 830, 540, RED, 2.4); txt(838, 544, '新 spec：單峰赤道腰線，口/腰 0.628、足/腰 0.539', 10, INK)
end()

# ---- 3 形制偏差清单 ----
panel(40, 590, 660, 370, "三 · 偏差清單（每條帶 measure，不寫「不太像」）")
yy = 645
for dv in M["deviations_from_old_spec"]:
    txt(58, yy, f'· {dv["aspect"]}', 11, GOLD)
    txt(200, yy, f'{str(dv.get("truth", dv.get("truth_labeled", "")))[:40]}', 10, INK)
    txt(58, yy+16, f'  measure：{str(dv["measure"])[:76]}', 9, CYAN)
    yy += 46
end()

# ---- 4 线密度一致性 + 名義口径冲突 ----
panel(720, 590, 640, 370, "四 · 線密度譜系不變 + 名義口徑衝突（只登記）")
txt(740, 645, f'真源放射網平均 {T["radial_mean_gap_deg"]}°　vs　n=32 等角 {LD["32"]["turn_angle_deg"]}°', 12, RED)
txt(740, 665, f'n=32 起伏 {LD["32"]["azimuth_ripple"]}　解析上界 {LD["32"]["analytic_1_minus_cos"]}（step-29 坐標不動）', 11, CYAN)
txt(740, 685, '本次改的是母線形制，不是線密度；引擎 7 / 技能不增 / 增長形態 15', 11, INK)
line(735, 702, 1340, 702, SAND)
txt(740, 724, '名義尺寸 350（最大徑）/ 250（高）/ 200（內徑或底寬）—— 非工程尺寸', 11, GOLD)
yy = 746
for c in M["label_vs_pixel_conflicts"]:
    txt(740, yy, f'· {c["quantity"]}：標註 {c["label"]} / 實測 {c["measured"]}', 10, RED)
    txt(740, yy+16, f'  {str(c["note"])[:66]}', 9, CYAN)
    yy += 40
txt(740, 930, '處置：按像素實測比例建模，不取標註平均、不改文字遷就、不填 UNSET', 11, INK)
end()

txt(50, 1000, 'STEP 31　|　有效真源 4 圖 → 雙錐菱形母線 → 8 斷面 / 32 等角線段 / 1024 面 / 旋轉不變性 True', 13, GOLD)
txt(50, 1024, '舊檔不覆蓋/不重畫/不改名；舊 spec 降歷史旁證；wire6 造型掛名等既有矛盾只登記不擅修', 12, CYAN)
txt(50, 1048, '誠實：AI 真源為微橢圓（環半徑 ~7% 方向起伏）、標註與像素不自洽；新網格為概念級、非 NURBS/工程殼體', 12, RED)
s.append('</svg>')
svg = "\n".join(s)
assert "<circle" not in svg and "<ellipse" not in svg
p = ROOT / "design/13_水写真源形制_對照板"
p.with_suffix(".svg").write_text(svg, encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(), write_to=str(p.with_suffix(".png")), output_width=W, output_height=H)
print(json.dumps({"svg": str(p.with_suffix(".svg")), "png": str(p.with_suffix(".png")),
                  "line_tags": svg.count("<line"), "circle": 0, "ellipse": 0}, ensure_ascii=False))
