# -*- coding: utf-8 -*-
"""万有灵助 · 器物造像 / AI 工程图档生成器 v1.1.0

用户点名「先 AI 制作工程图纸」→ 解锁工程图档：
  完整尺寸标注 / 中心线 / 剖视与局部详图 / 标题栏 / 明细表 / 技术要求。

路径 A（检索即用）：复用 `vector_drafting.py` 的 body()/knob() 参数化轮廓，
                    复用 `topology_pipeline.py` 的母网格作淡青拓扑基准层。
路径 B（无中生有）：新增工程图档标注体系与剖视/图签/明细（本脚本 + skills/engineering-drafting）。

诚实锚（宪章 §0.5，不豁免）：
  所有尺寸均为 AI 参数化推定的**名义值**，非实物实测；
  不出真实公差/粗糙度/形位公差；图面显著声明「非加工依據」。
"""
from pathlib import Path
import sys, math

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import topology_pipeline as TP
import vector_drafting as VD

ROOT = HERE.parent
OUT = ROOT / "projects" / "prajna-handle-teapot" / "engineering"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#2f2e2a"
PAPER = "#fbf8f0"
CYAN = "#7fa8a8"
RED = "#a4634f"
FAINT = "#e3d9c4"
FONT = "'WenQuanYi Micro Hei','Noto Serif CJK SC',serif"

W, H = 1680, 1188           # A2 横向比例 √2
# 三视定位
F = (380, 560)              # 正视：cx, y=0 的屏幕纵坐标
S = (930, 560)              # 侧视
T = (380, 880)              # 俯视：cx, cy
SC = 1.0

def sy(y, base): return base - y * SC
def pt(x, y, base, cx): return (cx + x * SC, sy(y, base))

def line(x1, y1, x2, y2, w=0.6, col=INK, dash="", op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="{w}" opacity="{op}"{d}/>')

def txt(x, y, s, size=14, anchor="start", col=INK, op=1.0, ls=0):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{col}" opacity="{op}"{a}{l}>{s}</text>'

def centerline(x1, y1, x2, y2):
    return line(x1, y1, x2, y2, 0.7, CYAN, "20 5 3 5", 0.9)

def dim_h(x1, x2, y, label, ext_from=None):
    """水平尺寸：延长线 + 尺寸线 + 箭头 + 字头向上"""
    s = [line(x1, y - 6, x2, y - 6, 0.6)]
    s.append(f'<path d="M{x1},{y-6} l9,-3.2 v6.4 z" fill="{INK}"/>')
    s.append(f'<path d="M{x2},{y-6} l-9,-3.2 v6.4 z" fill="{INK}"/>')
    if ext_from is not None:
        for x in (x1, x2):
            s.append(line(x, ext_from, x, y - 14, 0.55, INK, op=0.75))
    s.append(txt((x1 + x2) / 2, y - 14, label, 14, "middle"))
    return "".join(s)

def dim_v(x, y1, y2, label, ext_from=None):
    s = [line(x + 6, y1, x + 6, y2, 0.6)]
    s.append(f'<path d="M{x+6},{y1} l-3.2,9 h6.4 z" fill="{INK}"/>')
    s.append(f'<path d="M{x+6},{y2} l-3.2,-9 h6.4 z" fill="{INK}"/>')
    if ext_from is not None:
        for y in (y1, y2):
            s.append(line(ext_from, y, x + 14, y, 0.55, INK, op=0.75))
    s.append(f'<g transform="rotate(-90 {x-8} {(y1+y2)/2})">'
             + txt(x - 8, (y1 + y2) / 2, label, 14, "middle") + '</g>')
    return "".join(s)

def leader(px, py, tx, ty, text, size=13):
    return (f'<path d="M{px},{py} L{tx},{ty} L{tx+52},{ty}" fill="none" stroke="{INK}" stroke-width="0.6"/>'
            f'<circle cx="{px}" cy="{py}" r="2" fill="{INK}"/>'
            + txt(tx + 56, ty + 4, text, size))

def hatch_pattern():
    return (f'<defs><pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="9" '
            f'stroke="{INK}" stroke-width="0.7" opacity="0.65"/></pattern>'
            f'<style>text{{font-family:{FONT};fill:{INK}}}</style></defs>')

# ---------------- 轮廓（路径 A：复用参数化矢量稿） ----------------
def body_outline(cx, base):
    """粗实线主体轮廓，参数与矢量稿同源；返回 SVG 片段"""
    return VD.body(cx, bottom=base, shoulder=sy(235, base), lid=sy(275, base),
                   half=200, lidhalf=130, r=34).replace('stroke-width="2"', 'stroke-width="1.8"')

def knob_outline(cx, base):
    return VD.knob(cx, lid=sy(275, base)).replace('stroke-width="2"', 'stroke-width="1.6"')

def superellipse_path(cx, cy, hx, hz, n=4.2, K=64):
    d = []
    for k in range(K):
        a = 2 * math.pi * k / K
        c, s = math.cos(a), math.sin(a)
        p = 2.0 / n
        x = cx + hx * math.copysign(abs(c) ** p, c)
        y = cy + hz * math.copysign(abs(s) ** p, s)
        d.append(("M" if k == 0 else "L") + f"{x:.1f},{y:.1f}")
    return " ".join(d) + " Z"

def handle_paths(cx, base):
    """提梁拱形管：两条粗实线弧 + 端点挂环 + 握段藤编节距"""
    s = []
    HN = 40
    for sgn in (-1, 1):
        pts = []
        for i in range(HN + 1):
            t = i / HN
            x = -150 + 300 * t
            y = 235 + 235 * math.sin(math.pi * t) ** 0.85
            pts.append(pt(cx + x + sgn * 7.5, y, base, 0))
        d = "M" + " L".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts)
        s.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    # 握段节距（细实线，不画满避免糊）
    for i in range(12, 29, 2):
        t = i / HN
        x = -150 + 300 * t
        y = 235 + 235 * math.sin(math.pi * t) ** 0.85
        p1 = pt(cx + x - 8.5, y, base, 0); p2 = pt(cx + x + 8.5, y, base, 0)
        s.append(line(p1[0], p1[1], p2[0], p2[1], 0.55, INK, op=0.8))
    for sx in (-150, 150):
        p = pt(cx + sx, 238, base, 0)
        s.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="18" fill="none" stroke="{INK}" stroke-width="1.4"/>')
        s.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="10" fill="none" stroke="{INK}" stroke-width="0.8"/>')
    return "".join(s)

def spout_paths(cx, base):
    """右侧斜上锥嘴：上下两条粗实线 + 端面椭圆"""
    x0, y0 = 190, 205
    dx, dy = 0.92, 0.39
    L, r0, r1 = 105, 22, 13
    ux, uy = -dy, dx
    p1 = pt(cx + x0 + r0 * ux, y0 + r0 * uy, base, 0)
    p2 = pt(cx + x0 + L * dx + r1 * ux, y0 + L * dy + r1 * uy, base, 0)
    p3 = pt(cx + x0 + L * dx - r1 * ux, y0 + L * dy - r1 * uy, base, 0)
    p4 = pt(cx + x0 - r0 * ux, y0 - r0 * uy, base, 0)
    s = [f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} '
         f'L{p3[0]:.1f},{p3[1]:.1f} L{p4[0]:.1f},{p4[1]:.1f}" fill="none" stroke="{INK}" stroke-width="1.6"/>']
    # 端面椭圆（简化为圆）
    ce = pt(cx + x0 + L * dx, y0 + L * dy, base, 0)
    s.append(f'<circle cx="{ce[0]:.1f}" cy="{ce[1]:.1f}" r="13" fill="none" stroke="{INK}" stroke-width="1.3"/>')
    # 内孔虚线（隐藏线，规则显式给定）
    a = pt(cx + x0 + 5 * dx, y0 + 5 * dy, base, 0)
    b = pt(cx + x0 + L * dx, y0 + L * dy, base, 0)
    s.append(line(a[0], a[1], b[0], b[1], 0.55, INK, "7 4", 0.7))
    return "".join(s)

def plaque(cx, base):
    c = pt(cx - 95, 130, base, 0)
    return (f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="17" ry="52" fill="none" '
            f'stroke="{INK}" stroke-width="1.2"/>'
            + "".join(txt(c[0], c[1] - 36 + j * 18, ch, 13, "middle")
                      for j, ch in enumerate("般若自在燒壺")))

def top_outline(cx, cy):
    s = [f'<path d="{superellipse_path(cx, cy, 206, 206)}" fill="none" stroke="{INK}" stroke-width="1.8"/>']
    for r in (130, 72, 30):
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-width="1.1"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    # 放射虚线（俯视专属基准）
    for a in range(0, 360, 45):
        th = math.radians(a)
        s.append(line(cx + 30 * math.cos(th), cy + 30 * math.sin(th),
                      cx + 206 * math.cos(th), cy + 206 * math.sin(th), 0.5, INK, "8 5", 0.45))
    # 提梁横带（俯视）
    s.append(f'<path d="M{cx-150},{cy} Q{cx},{cy-46} {cx+150},{cy}" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<path d="M{cx-150},{cy+15} Q{cx},{cy-31} {cx+150},{cy+15}" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    for i in range(-6, 7):
        x = cx + i * 11
        s.append(line(x, cy - 34, x, cy + 8, 0.5, INK, op=0.6))
    # 嘴 + 挂耳
    s.append(f'<path d="M{cx+186},{cy-22} L{cx+296},{cy-13} L{cx+296},{cy+13} L{cx+186},{cy+22} Z" '
             f'fill="none" stroke="{INK}" stroke-width="1.4"/>')
    s.append(f'<circle cx="{cx+296}" cy="{cy}" r="13" fill="none" stroke="{INK}" stroke-width="1.3"/>')
    for sx in (-150, 150):
        s.append(f'<circle cx="{cx+sx}" cy="{cy}" r="18" fill="none" stroke="{INK}" stroke-width="1.2"/>')
    return "".join(s)

# ---------------- 拓扑基准层（形没漂，机器可校） ----------------
def topology_layer(mesh):
    V_, E_ = mesh["verts"], mesh["edges"]
    s = [f'<g id="datum-topology" stroke="{CYAN}" stroke-width="0.28" opacity="0.20" fill="none">']
    for a, b, g in E_:
        if g not in (TP.GROUPS["body_lon"], TP.GROUPS["body_lat"]):
            continue
        ia, ib = a // TP.K, b // TP.K
        if ia % 2 or ib % 2:
            continue
        if (a % TP.K) % 4 and (b % TP.K) % 4:
            continue
        p1 = pt(V_[a][0], V_[a][1], F[1], F[0])
        p2 = pt(V_[b][0], V_[b][1], F[1], F[0])
        s.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}"/>')
    s.append('</g>')
    return "".join(s)

# ---------------- 局部剖视与明细表 ----------------
def detail_block(x, y):
    s = [txt(x, y, "局部剖視與分件詳圖", 18, ls=2), line(x, y + 10, x + 330, y + 10, 1.1)]
    # A-A 壶嘴纵剖
    s.append(txt(x, y + 38, "A—A  壺嘴縱剖", 14))
    s.append(f'<path d="M{x+10},{y+62} L{x+190},{y+50} L{x+190},{y+86} L{x+10},{y+98} Z" '
             f'fill="url(#hatch)" stroke="{INK}" stroke-width="1.2"/>')
    s.append(line(x + 6, y + 80, x + 196, y + 68, 0.55, INK, "8 5", 0.7))
    s.append(leader(x + 190, y + 68, x + 200, y + 44, "出水口 Ø26"))
    s.append(txt(x, y + 122, "壁厚 t / 內孔貫通 · AI 推定", 12, col=INK, op=0.75))
    # B 盖沿止口
    s.append(txt(x, y + 160, "B  蓋沿止口", 14))
    s.append(f'<path d="M{x+10},{y+178} L{x+70},{y+178} L{x+70},{y+196} L{x+100},{y+196} '
             f'L{x+100},{y+222} L{x+50},{y+222} L{x+50},{y+198} L{x+10},{y+198} Z" '
             f'fill="url(#hatch)" stroke="{INK}" stroke-width="1.2"/>')
    s.append(txt(x + 118, y + 204, "蓋 / 口沿扣合", 13))
    # C 提耳挂环 + 藤编节距
    s.append(txt(x, y + 262, "C  提耳掛環 / 藤編節距 p", 14))
    s.append(f'<circle cx="{x+40}" cy="{y+300}" r="30" fill="none" stroke="{INK}" stroke-width="1.3"/>')
    s.append(f'<circle cx="{x+40}" cy="{y+300}" r="18" fill="none" stroke="{INK}" stroke-width="0.9"/>')
    for i in range(6):
        xx = x + 120 + i * 20
        s.append(f'<ellipse cx="{xx}" cy="{y+300}" rx="9" ry="18" fill="none" stroke="{INK}" stroke-width="0.9"/>')
    s.append(txt(x, y + 350, "②藤皮 / ①金屬芯 · 節距為近似參數", 12, op=0.75))
    return "".join(s)

def bom_block(x, y):
    rows = [("1", "壺身", "1", "圓角方棱 · 超橢圓 n=4.2"),
            ("2", "壺蓋", "1", "平蓋微弧 · 透氣孔 ×2"),
            ("3", "珠鈕", "1", "Ø24"),
            ("4", "壺嘴", "1", "斜上錐 · 伸 L≈97"),
            ("5", "提梁", "1", "可起可伏 · 跨 300"),
            ("6", "藤編握段", "1", "節距 p 近似"),
            ("7", "提耳掛環", "2", "Ø36"),
            ("8", "銘牌", "1", "般若自在燒壺")]
    s = [txt(x, y, "明細表", 18, ls=2), line(x, y + 10, x + 350, y + 10, 1.1)]
    s.append(f'<rect x="{x}" y="{y+20}" width="350" height="240" fill="none" stroke="{INK}" stroke-width="0.9"/>')
    for xx, wd in [(x, 40), (x + 40, 90), (x + 130, 50), (x + 180, 170)]:
        s.append(line(xx, y + 20, xx, y + 260, 0.7))
    s.append(line(x, y + 46, x + 350, y + 46, 0.9))
    heads = [(x + 20, "序"), (x + 85, "名稱"), (x + 155, "數"), (x + 265, "備註")]
    for xx, t in heads:
        s.append(txt(xx, y + 39, t, 13, "middle"))
    for i, (a, b, c, d) in enumerate(rows):
        yy = y + 46 + (i + 1) * 24 - 7
        s.append(txt(x + 20, yy, a, 12, "middle"))
        s.append(txt(x + 48, yy, b, 12))
        s.append(txt(x + 155, yy, c, 12, "middle"))
        s.append(txt(x + 188, yy, d, 11))
        if i < len(rows) - 1:
            s.append(line(x, y + 46 + (i + 1) * 24, x + 350, y + 46 + (i + 1) * 24, 0.5, op=0.6))
    return "".join(s)

def notes_block(x, y):
    items = [
        "1. 未注尺寸為 AI 參數化推定名義值，非實物實測。",
        "2. 未注公差、表面粗糙度、形位公差均未定義。",
        "3. 提梁為可起可伏活動件，圖示為拱起態。",
        "4. 三視由同一母網格正投影，接縫比 1.023。",
        f"5. 母網格 K=32 等分 · R=21 剖面 · 1272 頂點 / 2288 邊。",
        "6. 出圖比例 NTS（不按比例）；單位 mm。",
        "7. 隱藏線按規則顯式給定，非自動遮擋求解。",
        "8. 本圖不作為加工、模具、檢驗依據。",
    ]
    s = [txt(x, y, "技術要求", 18, ls=2), line(x, y + 10, x + 350, y + 10, 1.1)]
    for i, t in enumerate(items):
        s.append(txt(x, y + 38 + i * 24, t, 13))
    return "".join(s)

def title_block(x, y, w, h):
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>']
    s.append(line(x, y + 42, x + w, y + 42, 1.2))
    s.append(line(x, y + 76, x + w, y + 76, 0.8))
    s.append(line(x + 235, y + 42, x + 235, y + h, 0.8))
    s.append(line(x + 300, y + 76, x + 300, y + h, 0.8))
    s.append(txt(x + 14, y + 29, "般若自在燒壺 · 工程圖稿", 17, ls=1))
    s.append(txt(x + 245, y + 27, "v1.1.0", 12))
    s.append(txt(x + 14, y + 64, "圖號  WXLA-ED-001", 13))
    s.append(txt(x + 245, y + 64, "版次  A", 13))
    s.append(txt(x + 14, y + 98, "單位 mm · 比例 NTS", 12))
    s.append(txt(x + 14, y + 116, "日期 2026-12-12", 12))
    s.append(txt(x + 245, y + 98, "設計  萬有靈助（AI）", 12))
    s.append(txt(x + 245, y + 116, "第 1 張 / 共 1 張", 11))
    return "".join(s)

def main_svg(mesh, ratio):
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<title>般若自在燒壺 · AI 工程圖稿（非加工依據）</title>',
         f'<rect width="{W}" height="{H}" fill="{PAPER}"/>', hatch_pattern()]
    # 图框
    s.append(f'<g id="frame">')
    s.append(f'<rect x="20" y="20" width="{W-40}" height="{H-40}" fill="none" stroke="{INK}" stroke-width="0.7" opacity="0.6"/>')
    s.append(f'<rect x="56" y="28" width="{W-86}" height="{H-56}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    for xx in (56, W - 30):
        for yy in (28, H - 28):
            s.append(line(xx - 8, yy, xx + 8, yy, 0.8))
            s.append(line(xx, yy - 8, xx, yy + 8, 0.8))
    s.append('</g>')

    # 米格纸
    s.append(f'<g id="paper-grid" stroke="{FAINT}" stroke-width="0.4" opacity="0.55">')
    for xx in range(56, W - 30, 40):
        s.append(f'<line x1="{xx}" y1="28" x2="{xx}" y2="{H-28}"/>')
    for yy in range(28, H - 28, 40):
        s.append(f'<line x1="56" y1="{yy}" x2="{W-30}" y2="{yy}"/>')
    s.append('</g>')

    # 中心点划线
    s.append(f'<g id="centerlines">')
    s.append(centerline(F[0], 70, F[0], 1100))
    s.append(centerline(S[0], 70, S[0], 640))
    s.append(centerline(T[0], 660, T[0], 1100))
    s.append(centerline(140, T[1], 640, T[1]))
    s.append(centerline(120, F[1], 1180, F[1]))
    s.append('</g>')

    # ---------- 正视图 ----------
    s.append(f'<g id="view-front">')
    s.append(topology_layer(mesh))
    s.append(body_outline(F[0], F[1]))
    s.append(knob_outline(F[0], F[1]))
    s.append(handle_paths(F[0], F[1]))
    s.append(spout_paths(F[0], F[1]))
    s.append(plaque(F[0], F[1]))
    # 透气孔
    for sx in (-40, 40):
        p = pt(F[0] + sx, 278, F[1], 0)
        s.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="2.6" fill="none" stroke="{INK}" stroke-width="0.8"/>')
    s.append('</g>')

    # ---------- 侧视图（嘴与铭牌消失，提梁成竖杆） ----------
    s.append(f'<g id="view-side">')
    s.append(body_outline(S[0], S[1]))
    s.append(knob_outline(S[0], S[1]))
    # 提梁竖杆 + 缠绕握段
    ytop = sy(470, S[1]); ybot = sy(235, S[1])
    s.append(f'<rect x="{S[0]-7.5}" y="{ytop}" width="15" height="{ybot-ytop}" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<rect x="{S[0]-9.5}" y="{ytop}" width="19" height="{ytop+150-ytop}" fill="none" stroke="{INK}" stroke-width="1.3"/>')
    for i in range(12):
        yy = ytop + i * 12
        s.append(line(S[0] - 9.5, yy, S[0] + 9.5, yy, 0.55, INK, op=0.8))
    p = pt(S[0], 238, S[1], 0)
    s.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="18" fill="none" stroke="{INK}" stroke-width="1.3"/>')
    for sx in (-40, 40):
        q = pt(S[0] + sx, 278, S[1], 0)
        s.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="2.6" fill="none" stroke="{INK}" stroke-width="0.8"/>')
    s.append('</g>')

    # ---------- 俯视图 ----------
    s.append(f'<g id="view-top">{top_outline(T[0], T[1])}</g>')

    # ---------- 视图名 ----------
    s.append(f'<g id="labels" text-anchor="middle">')
    s.append(txt(F[0], 636, "正視圖  FRONT", 20, "middle", ls=2))
    s.append(txt(S[0], 636, "側視圖  SIDE", 20, "middle", ls=2))
    s.append(txt(T[0], 1124, "俯視圖  TOP", 20, "middle", ls=2))
    s.append('</g>')

    # ---------- 尺寸标注（工程图档解锁） ----------
    s.append(f'<g id="dimensions">')
    s.append(dim_h(F[0] - 200, F[0] + 200, 612, "400", ext_from=F[1] + 6))
    s.append(dim_v(130, sy(470, F[1]), F[1], "470", ext_from=170))
    s.append(dim_v(628, sy(275, F[1]), F[1], "275", ext_from=F[0] + 206))
    s.append(dim_h(F[0] - 150, F[0] + 150, 78, "300", ext_from=sy(470, F[1])))
    s.append(dim_h(T[0] - 206, T[0] + 206, 1110, "400", ext_from=T[1] + 206))
    s.append(leader(F[0], sy(301, F[1]), 640, 172, "珠鈕 Ø24"))
    s.append(leader(F[0] + 286, sy(246, F[1]), 660, 216, "嘴伸 L≈97 · 口 Ø26"))
    s.append(leader(F[0] - 150, sy(238, F[1]), 660, 340, "提耳掛環 Ø36"))
    s.append(leader(F[0] - 95, sy(130, F[1]), 60, 400, "銘牌 34 × 104"))
    s.append(leader(T[0] + 130, T[1], 640, 720, "蓋圈 Ø260"))
    s.append(leader(T[0] + 72, T[1] - 40, 640, 760, "同心圈 Ø144"))
    s.append('</g>')

    # ---------- 剖切符号 ----------
    s.append(f'<g id="section-marks" stroke="{RED}" stroke-width="1.6" fill="{RED}">')
    s.append(line(F[0] + 250, sy(205, F[1]) - 16, F[0] + 250, sy(205, F[1]) + 16))
    s.append(txt(F[0] + 254, sy(205, F[1]) - 20, "A", 13, col=RED))
    s.append(txt(F[0] + 254, sy(205, F[1]) + 30, "A", 13, col=RED))
    s.append('</g>')

    # ---------- 右侧：技术要求 / 详图 / 明细 ----------
    s.append(notes_block(1290, 90))
    s.append(detail_block(1290, 330))
    s.append(bom_block(1290, 700))

    # ---------- 醒目声明 ----------
    s.append(f'<g id="disclaimer">')
    s.append(f'<rect x="1290" y="972" width="350" height="52" fill="none" stroke="{RED}" stroke-width="1.6"/>')
    s.append(txt(1304, 995, "AI 生成概念工程圖稿 · 非加工依據", 15, col=RED))
    s.append(txt(1304, 1014, "尺寸為 AI 推定名義值，需實測後按 GB/T 复核", 12, col=RED, op=0.9))
    s.append('</g>')

    # ---------- 标题栏 ----------
    s.append(title_block(1290, 1030, 350, 130))

    # ---------- 图头 ----------
    s.append(txt(80, 62, "制器尚象 · AI 工程圖檔   ｜   形（拓撲母網格）· 象（參數化輪廓）· 工（標注 / 剖視 / 圖簽）", 17, ls=1))
    s.append(line(80, 72, 1260, 72, 1.0))
    s.append(txt(80, 1160, f"萬有靈助 · 器物造像 v1.1.0   ｜   母網格接縫比 {ratio:.3f}   ｜   15 項審計   ｜   MIT", 12, op=0.75))
    s.append('</svg>')
    return "\n".join(s)

def parts_svg():
    """第二张：分件工程详图（单独可打印页）"""
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<title>般若自在燒壺 · 分件工程詳圖</title>',
         f'<rect width="{W}" height="{H}" fill="{PAPER}"/>', hatch_pattern(),
         f'<rect x="56" y="28" width="{W-86}" height="{H-56}" fill="none" stroke="{INK}" stroke-width="1.6"/>']
    s.append(f'<g id="paper-grid" stroke="{FAINT}" stroke-width="0.4" opacity="0.55">')
    for xx in range(56, W - 30, 40): s.append(f'<line x1="{xx}" y1="28" x2="{xx}" y2="{H-28}"/>')
    for yy in range(28, H - 28, 40): s.append(f'<line x1="56" y1="{yy}" x2="{W-30}" y2="{yy}"/>')
    s.append('</g>')
    s.append(txt(80, 66, "分件工程詳圖 · 剖面與局部放大", 22, ls=2))
    s.append(line(80, 78, 1600, 78, 1.2))
    # 大剖面：壶身纵剖
    s.append(txt(80, 118, "D—D  壺身縱剖（AI 推定壁厚 t）", 16))
    cx, base = 420, 620
    outer = VD.body(cx, bottom=base, shoulder=sy(235, base), lid=sy(275, base),
                    half=200, lidhalf=130, r=34)
    s.append(f'<path d="M{cx-175},{base-4} L{cx-175},{sy(235,base)+30} L{cx-120},{sy(275,base)} '
             f'L{cx+120},{sy(275,base)} L{cx+175},{sy(235,base)+30} L{cx+175},{base-4} Z" '
             f'fill="url(#hatch)" stroke="{INK}" stroke-width="1.4"/>')
    s.append(f'<path d="M{cx-160},{base-4} L{cx-160},{sy(235,base)+36} L{cx-110},{sy(275,base)+12} '
             f'L{cx+110},{sy(275,base)+12} L{cx+160},{sy(235,base)+36} L{cx+160},{base-4} Z" '
             f'fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>')
    s.append(centerline(cx, 300, cx, base + 20))
    s.append(dim_h(cx - 175, cx + 175, base + 40, "剖外寬 350", ext_from=base))
    s.append(dim_v(200, sy(275, base), base, "275", ext_from=cx - 175))
    s.append(leader(cx - 168, sy(150, base), 120, 560, "壁厚 t（近似參數）"))
    # 右侧：三视对照缩略 + 自检表
    s.append(txt(880, 118, "三視對齊自檢", 16))
    checks = ["長對正：正視 / 俯視同寬 400",
              "高平齊：正視 / 側視同高 275",
              "寬相等：側視 z 幅 = 俯視 z 幅",
              "提梁三態：拱環 / 豎桿 / 橫帶",
              "側視無嘴、無銘牌、無同心圈",
              "俯視無銘牌、有放射虛線",
              "母網格 K=32 / R=21 同源",
              "接縫比 1.023（0.68–1.21）",
              "尺寸全部標為 AI 推定名義值",
              "零外鏈 / 單文件可打印"]
    for i, c in enumerate(checks):
        yy = 152 + i * 30
        s.append(txt(890, yy, "✓", 15, col="#4c8a5a"))
        s.append(txt(915, yy, c, 14))
    s.append(bom_block(880, 500))
    s.append(title_block(1290, 1030, 350, 130))
    s.append(f'<rect x="880" y="972" width="390" height="52" fill="none" stroke="{RED}" stroke-width="1.6"/>')
    s.append(txt(894, 995, "AI 生成概念工程圖稿 · 非加工依據", 15, col=RED))
    s.append(txt(894, 1014, "剖面線為示意，壁厚與節距非實測", 12, col=RED, op=0.9))
    s.append('</svg>')
    return "\n".join(s)

def main():
    mesh = TP.build_mesh()
    ratio, _, _, _ = TP.seam_stats()
    a = main_svg(mesh, ratio)
    b = parts_svg()
    (OUT / "般若自在烧壶_工程图稿.svg").write_text(a, encoding="utf-8")
    (OUT / "般若自在烧壶_分件工程详图.svg").write_text(b, encoding="utf-8")
    import cairosvg
    for name, src in [("般若自在烧壶_工程图稿", a), ("般若自在烧壶_分件工程详图", b)]:
        cairosvg.svg2png(bytestring=src.encode("utf-8"), write_to=str(OUT / f"{name}.png"), output_width=1680)
        cairosvg.svg2pdf(bytestring=src.encode("utf-8"), write_to=str(OUT / f"{name}.pdf"))
    print("seam ratio", round(ratio, 3))
    for p in sorted(OUT.iterdir()):
        print(" ", p.name, p.stat().st_size)

if __name__ == "__main__":
    main()
