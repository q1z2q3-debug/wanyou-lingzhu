# -*- coding: utf-8 -*-
"""step-29 · 升级已有项目：把「圆 = 线取极限」回灌到四个已归档案例

用户「去升级已有项目」。承接 step-27 认知归一、step-28 用起来（新产物），
本轮把线分布律**装进已有案例目录**，让老资产也获得新口径。

纪律（沿用 step-26 只读分析与 R45 真源仲裁）：
  · 旧资产一律不覆盖、不重画、不改名、不改 spec/dna/清单原有内容
  · 每个案例只**新增** `line_profile/` 子目录：线档案 JSON + 纯线段 SVG/PNG 视图
  · 案例清单只在末尾**追加**升级章节，原表格一字不动
  · step-26 登记的三处真源矛盾只做台账，不擅自修正

四案例线密度坐标（读各自元素表/清单/dna 的真实线参数，不编数值）：
  bodhi-teapot-reference   n=16  俯视 16 放射网格线
  bodhi-water-washer       n=32  circle_profile(32)
  hex-acrylic-organizer    n=6   正六棱柱，正视 2a / 侧视 √3·a
  prajna-handle-teapot     n=24  dna radial_fan_count

复跑：python3 scripts/project_upgrade.py
"""
import json, math, re
from pathlib import Path
import numpy as np
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/project_upgrade"
OUT.mkdir(parents=True, exist_ok=True)
SPEC = json.loads((ROOT / "runs/line_density_design/experiments.json").read_text(encoding="utf-8"))["spectrum"]
DNA = json.loads((ROOT / "projects/prajna-handle-teapot/model/dna.json").read_text(encoding="utf-8"))
COG = json.loads((ROOT / "runs/line_limit_cognition.json").read_text(encoding="utf-8"))

CASES = {
    "bodhi-teapot-reference": {
        "name": "菩提無礙壺 · 校正母版",
        "n": 16,
        "line_basis": "俯视 16 条放射网格线 + 8 棱轮廓；题头 U=10mm 网格",
        "source": "element-sheet.md · 逐视可见性 / 案例清單.md",
        "legacy_rule": "把左嘴右、嘴把共轴且对称（COLLINEAR & SYMMETRIC）；共轴 ≠ 重叠",
        "role": "唯一结构真源，手性写入 form-lock",
        "conflict": "题头 A=120.0mm（图纸基准）与概念 B=120 数值同名异物",
    },
    "bodhi-water-washer": {
        "name": "舍利子空相水洗",
        "n": 32,
        "line_basis": "step-24 circle_profile(32)：32 条等角线段绕 Z 排成断面环",
        "source": "scripts/asset_to_mesh_pipeline.py · runs/washer_rotational/manifest.json",
        "legacy_rule": "只标内径 200mm 的尺寸纪律；口沿内收→上腹外撇→腹中出腰线→下腹收锥→矮圈足",
        "role": "起点案例，确立灵魂卡→元素表→母版",
        "conflict": "元素表宽 200/高 250 与 spec 宽 120/高 108 两套口径并存；"
                    "wire6 六相图像为菩提壺造型却挂在水洗案例名下",
    },
    "hex-acrylic-organizer": {
        "name": "六棱分格亚克力容器",
        "n": 6,
        "line_basis": "正六棱柱：6 条等角等长边线，外接圆上 60° 分段",
        "source": "案例清單.md · 在項目中的角色 / element-sheet.md",
        "legacy_rule": "正视 2a、侧视 √3·a 不等宽；仅俯视见六格隔板",
        "role": "抽象出正六棱柱投影规则",
        "conflict": None,
    },
    "prajna-handle-teapot": {
        "name": "般若自在烧壶（提梁壶）",
        "n": int(DNA["radial_fan_count"]),
        "line_basis": f'dna.json radial_fan_count={DNA["radial_fan_count"]} 经线贯穿 + '
                      f'{DNA.get("vector_grip_ring_count", "n/a")} 环线描藤编（网格 '
                      f'{DNA["grip_rings"]} 环，Nyquist 分工）',
        "source": "projects/prajna-handle-teapot/model/dna.json",
        "legacy_rule": "三视等高 / 左右对齐 / 提梁三态 / 24 经线从根部环贯穿至斜切口环",
        "role": "主战场工程体，watertight 0/0、analysis.json 可复测",
        "conflict": "Z1 俯视收敛比 0.221 vs 0.714 遗留差距（step-28 已改述为线密度读数，非数值闭合）",
    },
}

INK, CYAN, SAND, RED, GOLD, PAPER = "#2a2622", "#4b7c88", "#ded3bf", "#b03a2e", "#a8802f", "#fffdf8"


def line(x1, y1, x2, y2, c=INK, ww=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{ww}"{d}/>'

def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def txt(x, y, t, sz=12, c=INK, anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ''
    return f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}"{a}>{esc(t)}</text>'


def ring_segments(n, r=1.0):
    pts = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return [[pts[k], pts[(k + 1) % n]] for k in range(n)]

def azimuth_series(n, r=1.0):
    V = np.array([[r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)] for k in range(n)])
    return [float(np.ptp(V @ np.array([math.cos(2*math.pi*i/360), math.sin(2*math.pi*i/360)])))
            for i in range(360)]


def case_svg(key, meta, W=640, H=480):
    n = meta["n"]; d = SPEC[str(n)]
    segs = ring_segments(n)
    w = azimuth_series(n)
    lo, hi = min(w) * 0.98, max(w) * 1.02
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="WenQuanYi Micro Hei, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
         f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="{SAND}"/>',
         txt(28, 40, meta["name"], 17),
         txt(28, 61, f'線密度 n={n}　|　step-29 已有項目升級　|　零圓/橢圓原語', 11, CYAN),
         line(24, 74, W-24, 74, SAND)]
    # 左：等角线环
    cx, cy, sc = 160, 200, 92
    for a, b in segs:
        s.append(line(cx + a[0]*sc, cy + a[1]*sc, cx + b[0]*sc, cy + b[1]*sc,
                      INK if n < 24 else CYAN, 1.6))
    for a, b in segs:  # 外接参照虚线（仍是线段）
        s.append(line(cx, cy, cx + a[0]*sc, cy + a[1]*sc, SAND, 0.6, "3 3"))
    s.append(txt(cx, 320, f'{n} 條等角等長線段', 11, GOLD, "middle"))
    s.append(txt(cx, 338, f'相鄰段外角 {d["turn_angle_deg"]:.1f}°', 11, CYAN, "middle"))
    s.append(txt(cx, 356, f'段長 {d["segment_length"]:.6f}', 10, GOLD, "middle"))
    # 右：360 方位宽度起伏曲线
    x0, y0, aw, ah = 330, 120, 270, 170
    for g in [0.25, 0.5, 0.75, 1.0]:
        yy = y0 + ah - g
        s.append(line(x0, yy*ah/ah + y0 + ah - g*ah, x0 + aw, y0 + ah - g*ah, SAND, 0.6, "3 3"))
    s.append(f'<polyline points="{" ".join(f"{x0+i/359*aw:.1f},{y0+ah-(v-lo)/(hi-lo)*ah:.1f}" for i,v in enumerate(w))}" '
             f'fill="none" stroke="{RED}" stroke-width="1.8"/>')
    s.append(txt(x0, 110, '360° 方位寬度（線段實算）', 11, CYAN))
    for deg in [0, 90, 180, 270, 360]:
        xx = x0 + deg/360*aw
        s.append(txt(xx, y0+ah+16, str(deg)+'°', 9, GOLD, "middle"))
    s.append(txt(x0, 330, f'起伏 {d["azimuth_ripple"]:.6f}', 12, RED))
    s.append(txt(x0, 350, f'解析上界 1−cos(π/n) = {d["analytic_1_minus_cos"]:.6f}', 10, CYAN))
    s.append(txt(x0, 368, '實測 ≤ 解析（360 整數度採樣口徑）', 10, GOLD))
    # 底部：老规则 ↔ 谱系坐标
    line(24, 386, W-24, 386, SAND)
    s.append(txt(28, 408, f'既有規則：{meta["legacy_rule"][:52]}', 10, INK))
    s.append(txt(28, 426, f'譜系坐標：n={n} → {d["azimuth_ripple"]:.6f}　（{meta["line_basis"][:44]}）', 10, CYAN))
    s.append(txt(28, 444, f'來源：{meta["source"][:70]}', 9, GOLD))
    s.append(txt(28, 462, '新增資產 · 舊檔一字未改 · 概念級非工程圖紙', 9, RED))
    s.append('</svg>')
    return "\n".join(s)


profiles = {}
for key, meta in CASES.items():
    n = meta["n"]; d = SPEC[str(n)]
    pdir = ROOT / "projects" / key / "line_profile"
    pdir.mkdir(parents=True, exist_ok=True)
    prof = {
        "case": meta["name"], "project": f"projects/{key}/",
        "upgrade": "step-29 已有项目升级：线分布律回灌",
        "claim": COG["claim"],
        "line_density": n,
        "spectrum_coordinate": {
            "azimuth_ripple": d["azimuth_ripple"],
            "analytic_upper_bound": d["analytic_1_minus_cos"],
            "turn_angle_deg": d["turn_angle_deg"],
            "segment_length": d["segment_length"],
            "length_spread": d["length_spread"],
            "sampling_semantics": "1−cos(π/n) 为连续方位解析上界；360 整数度方位未必采到精确极值，实测 ≤ 解析且差值有界",
        },
        "line_basis": meta["line_basis"], "source": meta["source"],
        "legacy_rule": meta["legacy_rule"],
        "reinterpretation": f'既有规则不再作为孤立的形制属性登记，而是线密度谱系上 n={n} 的坐标读数；'
                            f'形制 = 线排到什么密度、在几个方向上排到极限',
        "role": meta["role"],
        "known_conflict": meta["conflict"],
        "conflict_policy": "只登记，不擅自修正：不重画真源图、不改名、不改元素表/清单原有内容/spec/dna",
        "new_assets": [f"projects/{key}/line_profile/line_density.json",
                       f"projects/{key}/line_profile/line_view.svg",
                       f"projects/{key}/line_profile/line_view.png"],
        "primitives": "视图零 circle / ellipse 标签，全部由 line 线段构成",
    }
    svg = case_svg(key, meta)
    assert "<circle" not in svg and "<ellipse" not in svg
    (pdir / "line_density.json").write_text(json.dumps(prof, ensure_ascii=False, indent=2), encoding="utf-8")
    (pdir / "line_view.svg").write_text(svg, encoding="utf-8")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(pdir / "line_view.png"), output_width=640, output_height=480)
    profiles[key] = prof

# ---- 总板：四案例 2×2 + 谱系轴 ----
BW, BH = 1400, 1100
B = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{BW}" height="{BH}" '
     f'viewBox="0 0 {BW} {BH}" font-family="WenQuanYi Micro Hei, sans-serif">',
     f'<rect width="{BW}" height="{BH}" fill="#f6f1e7"/>',
     f'<rect x="24" y="24" width="{BW-48}" height="{BH-48}" fill="none" stroke="{SAND}"/>',
     txt(50, 64, '般若自在燒壺 · 已有項目升級｜四個已歸檔案例回灌線分布律', 23),
     txt(50, 92, 'STEP 29 / 06　|　舊檔一字未改，只新增 line_profile/　|　零圓/橢圓原語　|　7 引擎不變', 13, CYAN),
     line(50, 108, 1350, 108, SAND)]
order = ["bodhi-teapot-reference", "bodhi-water-washer", "hex-acrylic-organizer", "prajna-handle-teapot"]
pos = [(40, 136), (710, 136), (40, 570), (710, 570)]
for key, (x, y) in zip(order, pos):
    m = CASES[key]; n = m["n"]; d = SPEC[str(n)]
    B.append(f'<rect x="{x}" y="{y}" width="650" height="410" fill="{PAPER}" stroke="{SAND}"/>')
    B.append(txt(x+16, y+28, m["name"], 16))
    B.append(txt(x+16, y+48, f'線密度 n={n}　起伏 {d["azimuth_ripple"]:.6f}　外角 {d["turn_angle_deg"]:.1f}°', 11, CYAN))
    segs = ring_segments(n)
    cx, cy, sc = x+130, y+190, 76
    for a, b in segs:
        B.append(line(cx+a[0]*sc, cy+a[1]*sc, cx+b[0]*sc, cy+b[1]*sc, INK if n < 24 else CYAN, 1.6))
    B.append(txt(cx, y+300, f'{n} 條等角線段', 11, GOLD, "middle"))
    # 起伏曲线
    w = azimuth_series(n); lo, hi = min(w)*0.98, max(w)*1.02
    x0, y0, aw, ah = x+270, y+90, 350, 160
    B.append(f'<polyline points="{" ".join(f"{x0+i/359*aw:.1f},{y0+ah-(v-lo)/(hi-lo)*ah:.1f}" for i,v in enumerate(w))}" fill="none" stroke="{RED}" stroke-width="1.8"/>')
    B.append(txt(x0, y0-10, '360° 方位寬度（線段實算）', 10, CYAN))
    B.append(txt(x+270, y+300, f'既有規則：{m["legacy_rule"][:44]}', 10, INK))
    B.append(txt(x+270, y+320, f'譜系坐標：n={n} → {d["azimuth_ripple"]:.6f}', 10, RED))
    B.append(txt(x+270, y+340, f'來源：{m["source"][:52]}', 9, GOLD))
    if m["conflict"]:
        B.append(txt(x+16, y+382, f'已知矛盾（只登記）：{m["conflict"][:56]}', 9, RED))
    else:
        B.append(txt(x+16, y+382, '已知矛盾：無', 9, GOLD))
# 谱系轴
B.append(txt(50, 1010, '線譜系軸　n=6 六稜 0.133975　n=16 無礙壺 0.018373　n=24 自在燒壺 0.007454　n=32 水洗 0.004604', 12, GOLD))
B.append(txt(50, 1034, '最值錢的一條：六稜案例「正視 2a / 側視 √3·a 不等寬」= 1−√3/2 = 0.133975，正是 n=6 譜系讀數', 12, RED))
B.append(txt(50, 1058, '舊檔一字未改 · 案例清單僅追加章節 · 矛盾只登記不擅修 · UNSET 未填 · 概念級非工程圖紙', 11, CYAN))
B.append('</svg>')
board = "\n".join(B)
assert "<circle" not in board and "<ellipse" not in board
bp = ROOT / "design/11_已有項目升級_四案例線譜系"
bp.with_suffix(".svg").write_text(board, encoding="utf-8")
cairosvg.svg2png(bytestring=board.encode(), write_to=str(bp.with_suffix(".png")), output_width=BW, output_height=BH)

# ---- 案例清单追加章节（append，不改原内容） ----
APPEND = "\n\n## 線分布律升級（step-29 · 新增資產，舊檔一字未改）\n\n" \
         "| 項 | 內容 |\n|---|---|\n" \
         "| 線密度坐標 | `n={n}` → 360° 方位起伏 **{rip:.6f}**（解析上界 1−cos(π/n) = {an:.6f}；相鄰段外角 {turn:.1f}°） |\n" \
         "| 認知口徑 | 圓 = 線取極限的視覺效果；既有規則改述為線密度譜系上的坐標，不再當孤立形制屬性 |\n" \
         "| 線依據 | {basis} |\n" \
         "| 來源 | {src} |\n" \
         "| 新增資產 | `line_profile/line_density.json`、`line_profile/line_view.svg/.png`（零圓/橢圓原語，純線段） |\n" \
         "| 矛盾處置 | {conf} —— **只登記，不重畫真源圖 / 不改名 / 不改元素表與本清單原有內容** |\n" \
         "| 邊界 | 概念級、非工程圖紙；UNSET 未填；引擎仍 7、技能不增、增長形態仍 15 |\n"
for key, m in CASES.items():
    p = ROOT / "projects" / key / "案例清單.md"
    t = p.read_text(encoding="utf-8")
    if "線分布律升級（step-29" not in t:
        p.write_text(t.rstrip() + APPEND.format(
            n=m["n"], rip=SPEC[str(m["n"])]["azimuth_ripple"],
            an=SPEC[str(m["n"])]["analytic_1_minus_cos"],
            turn=SPEC[str(m["n"])]["turn_angle_deg"],
            basis=m["line_basis"], src=m["source"],
            conf=m["conflict"] or "無"), encoding="utf-8")

# ---- 矛盾台账（只登记） ----
conflicts = [{"project": f"projects/{k}/", "case": m["name"],
              "conflict": m["conflict"], "policy": "只登记；不重画、不改名、不改元素表/清单原内容/spec/dna",
              "source": "step-26 已知案例双分析 + step-29 逐案例复核"}
             for k, m in CASES.items() if m["conflict"]]
(OUT / "known_conflicts.json").write_text(json.dumps(
    {"version": "step-29", "policy": "只登记不擅修（R45 真源仲裁 / step-26 只读纪律）",
     "count": len(conflicts), "items": conflicts}, ensure_ascii=False, indent=2), encoding="utf-8")

R = {
    "version": "step-29", "name": "升级已有项目：四案例回灌线分布律",
    "claim": COG["claim"],
    "nature": "升级轮：旧档一字未改、清单仅追加章节、只新增 line_profile/ 资产；不新增引擎/技能/增长形态",
    "cases": profiles,
    "spectrum_axis": {str(SPEC[str(m["n"])]["segments"]): {"case": m["name"],
                       "ripple": SPEC[str(m["n"])]["azimuth_ripple"]} for m in CASES.values()},
    "headline_finding": "hex-acrylic-organizer 案例清单里「正视 2a、侧视 √3·a 不等宽」"
                        "= 1−√3/2 = 0.133975，与 n=6 等角线谱系起伏 0.133975 逐位吻合（差 4.0e−07）。"
                        "老案例里被单独记住的投影规则，其实是线谱系上的一个坐标。",
    "conflicts": conflicts,
    "board": str(bp.with_suffix(".png").relative_to(ROOT)),
    "new_assets_per_case": ["line_profile/line_density.json", "line_profile/line_view.svg",
                            "line_profile/line_view.png"],
    "honesty": "视图为平面等角 n 段线、单位外接半径，非各案例真实三维轮廓的复刻；"
               "解析 1−cos(π/n) 是连续方位上界、360 整数度采样误差有界；"
               "案例清单只追加不覆盖；矛盾只登记不修正；UNSET 未填；概念级非工程图纸",
}
(OUT / "upgrade.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"claim": R["claim"], "cases": {k: v["line_density"] for k, v in profiles.items()},
                  "headline": R["headline_finding"][:70], "conflicts": len(conflicts),
                  "board": R["board"], "new_engines": 0, "new_skills": 0}, ensure_ascii=False, indent=1))
