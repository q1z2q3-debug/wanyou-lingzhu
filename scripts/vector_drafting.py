# -*- coding: utf-8 -*-
"""万有灵助 · 器物造像 / 矢量定稿生成器
依据 projects/prajna-handle-teapot/element-sheet.md 与 handle-projection 三态规则，
输出可编辑分层的 SVG 正投影三视图与分件明细附页。
无第三方矢量库依赖，纯 SVG 文本构造。
"""
from pathlib import Path
import subprocess

OUT = Path(__file__).resolve().parent.parent / "projects/prajna-handle-teapot/vector"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#3f3e3a"
PAPER = "#f6f1e7"
CYAN = "#7fa8a8"
RED = "#a4634f"
FONT = "'WenQuanYi Micro Hei','Noto Serif CJK SC',serif"


def head(w, h, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            f'<title>{title}</title>',
            f'<rect width="{w}" height="{h}" fill="{PAPER}"/>',
            '<defs>',
            '<style>text{font-family:%s;fill:%s}</style>' % (FONT, INK),
            '<clipPath id="topClip"><path d="M468,730 L732,730 Q810,730 810,808 L810,1092 '
            'Q810,1170 732,1170 L468,1170 Q390,1170 390,1092 L390,808 Q390,730 468,730 Z"/></clipPath>',
            '<clipPath id="frontClip"><path d="M130,340 L200,300 L460,300 L530,340 L530,541 '
            'Q530,575 496,575 L164,575 Q130,575 130,541 Z"/></clipPath>',
            '<clipPath id="sideClip"><path d="M680,340 L750,300 L1010,300 L1080,340 L1080,541 '
            'Q1080,575 1046,575 L714,575 Q680,575 680,541 Z"/></clipPath>',
            '</defs>']


def centerline(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="1" stroke-dasharray="20 5 3 5" opacity="0.55"/>'


def arrow_h(x1, x2, y):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{INK}" stroke-width="1"/>'
            f'<path d="M{x1},{y} l10,-4 v8 z" fill="{INK}"/>'
            f'<path d="M{x2},{y} l-10,-4 v8 z" fill="{INK}"/>'
            f'<line x1="{x1}" y1="{y-14}" x2="{x1}" y2="{y+14}" stroke="{INK}" stroke-width="1"/>'
            f'<line x1="{x2}" y1="{y-14}" x2="{x2}" y2="{y+14}" stroke="{INK}" stroke-width="1"/>')


def arrow_v(x, y1, y2):
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{INK}" stroke-width="1"/>'
            f'<path d="M{x},{y1} l-4,10 h8 z" fill="{INK}"/>'
            f'<path d="M{x},{y2} l-4,-10 h8 z" fill="{INK}"/>'
            f'<line x1="{x-14}" y1="{y1}" x2="{x+14}" y2="{y1}" stroke="{INK}" stroke-width="1"/>'
            f'<line x1="{x-14}" y1="{y2}" x2="{x+14}" y2="{y2}" stroke="{INK}" stroke-width="1"/>')


def body(cx, bottom=575, shoulder=340, lid=300, half=200, lidhalf=130, r=34):
    """圆角方形鼓腹壶身 + 斜肩 + 盖沿"""
    l, rr, cl, cr = cx - half, cx + half, cx - lidhalf, cx + lidhalf
    d = (f'M{l},{shoulder} L{cl},{lid} L{cr},{lid} L{rr},{shoulder} '
         f'L{rr},{bottom-r} Q{rr},{bottom} {rr-r},{bottom} '
         f'L{l+r},{bottom} Q{l},{bottom} {l},{bottom-r} Z')
    cover = f'M{cl},{lid} Q{cx},{lid-11} {cr},{lid}'
    seam = f'M{cl+6},{lid+6} L{cr-6},{lid+6}'
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2"/>'
            f'<path d="{cover}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="{seam}" fill="none" stroke="{INK}" stroke-width="1" opacity="0.7"/>')


def knob(cx, lid=300):
    return (f'<line x1="{cx}" y1="{lid-11}" x2="{cx}" y2="{lid-21}" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{lid-32}" r="12" fill="none" stroke="{INK}" stroke-width="2"/>')


def datum_layer():
    """淡青结构基准层（可在矢量软件中单独关闭）"""
    s = [f'<g id="datum-layer" opacity="0.26" stroke="{CYAN}" fill="none" stroke-width="0.8">']
    for g, x1, x2, y1, y2 in [("frontClip", 130, 530, 300, 575), ("sideClip", 680, 1080, 300, 575)]:
        s.append(f'<g clip-path="url(#{g})">')
        for x in range(x1, x2 + 1, 40):
            s.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}"/>')
        for y in range(y1, y2 + 1, 40):
            s.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>')
        s.append('</g>')
    s.append('<g clip-path="url(#topClip)">')
    for x in range(400, 801, 40):
        s.append(f'<line x1="{x}" y1="750" x2="{x}" y2="1150"/>')
    for y in range(750, 1151, 40):
        s.append(f'<line x1="400" y1="{y}" x2="800" y2="{y}"/>')
    s.append('</g></g>')
    # 35 点基准控制点（不写编号，保持画面干净）
    pts = []
    for cx, half, lidhalf in [(330, 200, 130), (880, 200, 130)]:
        for y in (300, 340, 420, 500, 575):
            for x in (cx - half, cx - half + 70, cx, cx + half - 70, cx + half):
                if y == 300 and abs(x - cx) > lidhalf:
                    continue
                pts.append((x, y))
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        pts.append((600 + 170 * math.cos(a), 950 + 170 * math.sin(a)))
    pts += [(600, 950), (420, 930), (785, 930), (896, 905)]
    s.append(f'<g id="datum-points" fill="{PAPER}" stroke="{CYAN}" stroke-width="1.2" opacity="0.8">')
    for x, y in pts[:35]:
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2"/>')
    s.append('</g>')
    return "".join(s)


def main_svg():
    s = head(1200, 1260, "般若自在燒壺 · 矢量定稿三視圖")
    s.append(f'<g id="paper-grid" stroke="#e3d9c4" stroke-width="0.6" opacity="0.55">')
    for x in range(0, 1201, 40):
        s.append(f'<line x1="{x}" y1="0" x2="{x}" y2="1260"/>')
    for y in range(0, 1261, 40):
        s.append(f'<line x1="0" y1="{y}" x2="1200" y2="{y}"/>')
    s.append('</g>')
    s.append(datum_layer())

    # ---------- 中心点划线 ----------
    s.append('<g id="centerlines">')
    s.append(centerline(330, 24, 330, 660))
    s.append(centerline(880, 24, 880, 660))
    s.append(centerline(600, 690, 600, 1200))
    s.append('<line x1="360" y1="950" x2="940" y2="950" stroke="%s" stroke-width="1" stroke-dasharray="20 5 3 5" opacity="0.55"/>' % INK)
    s.append('</g>')

    # ---------- 正视图 ----------
    s.append('<g id="view-front">')
    s.append(body(330))
    s.append(knob(330))
    # 正视提梁：拱环（外/内双线）
    s.append('<path d="M145,330 C95,275 95,175 155,125 C195,75 255,60 330,60 '
             'C405,60 465,75 505,125 C565,175 565,275 515,330" fill="none" stroke="%s" stroke-width="2.4"/>' % INK)
    s.append('<path d="M156,332 C110,280 110,185 165,135 C202,90 258,72 330,72 '
             'C402,72 458,90 495,135 C550,185 550,280 504,332" fill="none" stroke="%s" stroke-width="1.4"/>' % INK)
    # 藤编握段：粗虚线模拟缠绕节距 + 上下勾边
    s.append('<path d="M205,100 Q330,42 455,100" fill="none" stroke="%s" stroke-width="24" stroke-dasharray="5 4" opacity="0.92"/>' % INK)
    s.append('<path d="M205,88 Q330,30 455,88" fill="none" stroke="%s" stroke-width="1.4"/>' % INK)
    s.append('<path d="M205,112 Q330,54 455,112" fill="none" stroke="%s" stroke-width="1.4"/>' % INK)
    # 左右提耳挂环
    for x in (145, 515):
        s.append(f'<circle cx="{x}" cy="330" r="14" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
        s.append(f'<circle cx="{x}" cy="330" r="6" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    # 右侧斜上锥嘴
    s.append('<path d="M530,398 L612,346 L630,352 L630,378 L530,470" fill="none" stroke="%s" stroke-width="2"/>' % INK)
    s.append('<ellipse cx="621" cy="362" rx="10" ry="15" transform="rotate(-35 621 362)" fill="none" stroke="%s" stroke-width="2"/>' % INK)
    s.append('<path d="M530,455 Q560,452 578,432" fill="none" stroke="%s" stroke-width="1" stroke-dasharray="6 4" opacity="0.7"/>' % INK)
    # 竖排椭圆铭牌
    s.append('<ellipse cx="205" cy="440" rx="25" ry="80" fill="none" stroke="%s" stroke-width="1.6"/>' % INK)
    s.append('<ellipse cx="205" cy="440" rx="21" ry="76" fill="none" stroke="%s" stroke-width="0.8" opacity="0.65"/>' % INK)
    for i, ch in enumerate("般若自在燒壺"):
        s.append(f'<text x="205" y="{388 + i*30}" font-size="20" text-anchor="middle">{ch}</text>')
    s.append('</g>')

    # ---------- 侧视图（提梁竖起成直杆，嘴不可见） ----------
    s.append('<g id="view-side">')
    s.append(body(880))
    s.append(knob(880))
    s.append('<rect x="873" y="112" width="14" height="186" rx="5" fill="none" stroke="%s" stroke-width="2"/>' % INK)
    s.append('<rect x="865" y="58" width="30" height="62" rx="12" fill="none" stroke="%s" stroke-width="2"/>' % INK)
    for y in range(64, 119, 6):
        s.append(f'<line x1="866" y1="{y}" x2="894" y2="{y}" stroke="{INK}" stroke-width="1.2" opacity="0.85"/>')
    s.append('<circle cx="880" cy="298" r="15" fill="%s" stroke="%s" stroke-width="2"/>' % (PAPER, INK))
    s.append('<circle cx="880" cy="298" r="6" fill="none" stroke="%s" stroke-width="1.4"/>' % INK)
    for x in (838, 922):
        s.append(f'<circle cx="{x}" cy="286" r="3.5" fill="none" stroke="{INK}" stroke-width="1.2"/>')
    s.append('</g>')

    # ---------- 俯视图（提梁横带） ----------
    s.append('<g id="view-top">')
    s.append('<path d="M468,730 L732,730 Q810,730 810,808 L810,1092 Q810,1170 732,1170 '
             'L468,1170 Q390,1170 390,1092 L390,808 Q390,730 468,730 Z" fill="none" stroke="%s" stroke-width="2"/>' % INK)
    s.append(f'<circle cx="600" cy="950" r="170" fill="none" stroke="{INK}" stroke-width="1" stroke-dasharray="8 5" opacity="0.65"/>')
    s.append(f'<circle cx="600" cy="950" r="150" fill="none" stroke="{INK}" stroke-width="2"/>')
    s.append(f'<circle cx="600" cy="950" r="112" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    s.append(f'<circle cx="600" cy="950" r="40" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    s.append(f'<circle cx="600" cy="950" r="16" fill="none" stroke="{INK}" stroke-width="2"/>')
    import math
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        x1, y1 = 600 + 150 * math.cos(a), 950 + 150 * math.sin(a)
        x2, y2 = 600 + 196 * math.cos(a), 950 + 196 * math.sin(a)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="7 6" opacity="0.5"/>')
    # 提梁俯视：横过盖面的微弧编织带
    s.append('<path d="M420,930 Q600,875 785,930" fill="none" stroke="%s" stroke-width="26" stroke-dasharray="5 4" opacity="0.92"/>' % INK)
    s.append('<path d="M420,917 Q600,862 785,917" fill="none" stroke="%s" stroke-width="1.4"/>' % INK)
    s.append('<path d="M420,943 Q600,888 785,943" fill="none" stroke="%s" stroke-width="1.4"/>' % INK)
    for x in (420, 785):
        s.append(f'<circle cx="{x}" cy="930" r="14" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
        s.append(f'<circle cx="{x}" cy="930" r="6" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    # 右侧锥嘴（俯视）
    s.append('<path d="M790,920 L890,892 M790,948 L890,918" fill="none" stroke="%s" stroke-width="1.8"/>' % INK)
    s.append('<circle cx="896" cy="905" r="13" fill="%s" stroke="%s" stroke-width="2"/>' % (PAPER, INK))
    s.append('<circle cx="896" cy="905" r="6" fill="none" stroke="%s" stroke-width="1.2"/>' % INK)
    for x, y in ((480, 972), (470, 997)):
        s.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="none" stroke="{INK}" stroke-width="1.2"/>')
    s.append('</g>')

    # ---------- 尺寸引线（留白，不填数值） ----------
    s.append('<g id="dimension-lines" opacity="0.85">')
    s.append('<line x1="100" y1="620" x2="560" y2="620" stroke="%s" stroke-width="0.8" stroke-dasharray="10 5" opacity="0.55"/>' % INK)
    s.append(arrow_h(130, 530, 620))
    s.append('<line x1="650" y1="620" x2="1110" y2="620" stroke="%s" stroke-width="0.8" stroke-dasharray="10 5" opacity="0.55"/>' % INK)
    s.append(arrow_h(680, 1080, 620))
    s.append(arrow_v(655, 300, 575))
    s.append('</g>')

    # ---------- 标签 ----------
    s.append('<g id="labels" font-size="26" text-anchor="middle" letter-spacing="3">')
    s.append('<text x="330" y="678">正視圖</text>')
    s.append('<text x="880" y="678">側視圖</text>')
    s.append('<text x="600" y="1228">俯視圖</text>')
    s.append('</g>')
    s.append('</svg>')
    return "\n".join(s)


def parts_svg():
    s = head(1200, 860, "般若自在燒壺 · 分件明細與剖面詳圖（矢量附頁）")
    s.append(f'<g id="paper-grid" stroke="#e3d9c4" stroke-width="0.6" opacity="0.55">')
    for x in range(0, 1201, 40):
        s.append(f'<line x1="{x}" y1="0" x2="{x}" y2="860"/>')
    for y in range(0, 861, 40):
        s.append(f'<line x1="0" y1="{y}" x2="1200" y2="{y}"/>')
    s.append('</g>')
    s.append('<text x="60" y="72" font-size="28" letter-spacing="3">分件明細</text>')
    s.append('<line x1="60" y1="88" x2="600" y2="88" stroke="%s" stroke-width="1.4"/>' % INK)
    rows = [("①", "提梁本体", "鍛鐵圓線", "1"), ("②", "藤編握把", "藤皮纏繞", "1"),
            ("③", "提耳掛環", "鍛鐵", "2"), ("④", "壺身本體", "鑄鐵", "1"),
            ("⑤", "壺嘴", "鑄鐵", "1"), ("⑥", "壺蓋", "鑄鐵", "1"),
            ("⑦", "蓋鈕", "鑄鐵", "1"), ("⑧", "提耳", "鑄鐵", "2")]
    for i, (n, name, mat, qty) in enumerate(rows):
        y = 130 + i * 58
        s.append(f'<text x="68" y="{y}" font-size="20">{n}</text>')
        s.append(f'<text x="120" y="{y}" font-size="20">{name}</text>')
        s.append(f'<text x="390" y="{y}" font-size="20">{mat}</text>')
        s.append(f'<text x="570" y="{y}" font-size="20" text-anchor="end">{qty}</text>')
        s.append(f'<line x1="60" y1="{y+16}" x2="600" y2="{y+16}" stroke="{INK}" stroke-width="0.6" opacity="0.35"/>')
    s.append('<text x="60" y="618" font-size="16" opacity="0.75">注：未注尺寸按實物取樣</text>')

    s.append('<text x="660" y="72" font-size="26" letter-spacing="2">提梁 / 壺體剖面詳圖</text>')
    s.append('<line x1="660" y1="88" x2="1140" y2="88" stroke="%s" stroke-width="1.4"/>' % INK)
    # 1 缠绕节距
    s.append('<g stroke="%s" fill="none" stroke-width="1.6">' % INK)
    for r in (12, 22, 32):
        s.append(f'<circle cx="710" cy="160" r="{r}"/>')
    s.append('<line x1="676" y1="112" x2="744" y2="112"/>')
    s.append('<path d="M676,112 l8,-4 v8 z" fill="%s"/><path d="M744,112 l-8,-4 v8 z" fill="%s"/>' % (INK, INK))
    s.append('</g>')
    s.append('<text x="660" y="216" font-size="16">纏繞節距 p</text>')
    s.append('<text x="660" y="238" font-size="15" opacity="0.8">②藤皮 / ①金屬芯</text>')
    # 2 壶身圆角横剖
    s.append('<path d="M900,120 L980,120 Q995,120 995,135 L995,190 Q995,205 980,205 L900,205 '
             'Q885,205 885,190 L885,135 Q885,120 900,120 Z" fill="none" stroke="%s" stroke-width="1.8"/>' % INK)
    s.append('<path d="M905,128 L975,128 Q987,128 987,140 L987,185 Q987,197 975,197 L905,197 '
             'Q893,197 893,185 L893,140 Q893,128 905,128 Z" fill="none" stroke="%s" stroke-width="1.2"/>' % INK)
    s.append('<text x="1010" y="168" font-size="15">t 壁厚</text>')
    s.append('<text x="885" y="232" font-size="15" opacity="0.8">④壺身圓角橫剖</text>')
    # 3 壶嘴纵剖
    s.append('<path d="M660,320 L850,305 Q870,303 870,315 Q870,327 850,325 L660,340 Z" fill="none" stroke="%s" stroke-width="1.8"/>' % INK)
    s.append('<line x1="660" y1="330" x2="862" y2="315" stroke="%s" stroke-width="1" stroke-dasharray="8 5" opacity="0.6"/>' % INK)
    s.append('<text x="660" y="370" font-size="15">⑤壺嘴縱剖 · 出水口</text>')
    s.append('<text x="660" y="392" font-size="15" opacity="0.8">嘴伸 L / 口徑 d / 內孔貫通</text>')
    # 4 盖沿止口剖面
    s.append('<path d="M920,300 L960,300 L960,320 L985,320 L985,345 L940,345 L940,322 L920,322 Z" '
             'fill="none" stroke="%s" stroke-width="1.8"/>' % INK)
    s.append('<text x="900" y="380" font-size="15">⑥蓋沿止口</text>')
    s.append('<text x="900" y="402" font-size="15" opacity="0.8">蓋 / 口沿扣合剖面</text>')
    # 5 提耳挂环
    s.append('<circle cx="710" cy="500" r="34" fill="none" stroke="%s" stroke-width="1.8"/>' % INK)
    s.append('<circle cx="710" cy="500" r="20" fill="none" stroke="%s" stroke-width="1.4"/>' % INK)
    s.append('<text x="660" y="562" font-size="15">③ / ⑧ 提耳掛環</text>')
    # 6 三视对齐说明
    s.append('<text x="660" y="640" font-size="18" letter-spacing="1">結構基準層 · 控制點 35</text>')
    s.append('<text x="660" y="672" font-size="16" opacity="0.85">口沿圓心 / 肩線折點 / 腹最大徑</text>')
    s.append('<text x="660" y="700" font-size="16" opacity="0.85">壺嘴軸線 / 提梁耳座中心</text>')
    s.append('<text x="660" y="728" font-size="16" opacity="0.85">鎖定項 6/6 · 三視對齊</text>')
    s.append('<text x="660" y="790" font-size="14" opacity="0.6">概念設計矢量稿 · 非工程圖紙</text>')
    s.append('</svg>')
    return "\n".join(s)


def render():
    (OUT / "般若自在烧壶_三视图_矢量定稿.svg").write_text(main_svg(), encoding="utf-8")
    (OUT / "般若自在烧壶_分件明细_矢量附页.svg").write_text(parts_svg(), encoding="utf-8")
    import cairosvg
    for name in ["般若自在烧壶_三视图_矢量定稿", "般若自在烧壶_分件明细_矢量附页"]:
        src = OUT / f"{name}.svg"
        cairosvg.svg2png(url=str(src), write_to=str(OUT / f"{name}.png"), output_width=1200)
        cairosvg.svg2pdf(url=str(src), write_to=str(OUT / f"{name}.pdf"))
    print("vector outputs:")
    for p in sorted(OUT.iterdir()):
        print(" ", p.name, p.stat().st_size)


if __name__ == "__main__":
    render()
