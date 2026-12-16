# -*- coding: utf-8 -*-
"""step-32 · 专家组队全仓审核对照板（纯线段，零圆/椭圆原语）"""
import json, math
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "runs/expert_audit/report.json").read_text(encoding="utf-8"))
REG = json.loads((ROOT / "runs/expert_audit/ratio_registry.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / "runs/expert_audit_gate.json").read_text(encoding="utf-8"))
INK, CYAN, SAND, RED, GOLD, PAPER, GREY = "#2a2622", "#4b7c88", "#ded3bf", "#b03a2e", "#a8802f", "#fffdf8", "#b9a98a"
W, H = 1400, 1160
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
     f'font-family="WenQuanYi Micro Hei, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="#f6f1e7"/>',
     f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{SAND}"/>',
     f'<text x="50" y="64" font-size="23" fill="{INK}">般若自在燒壺 · 元認知 × 專家組隊全倉審核｜長寬比專題</text>',
     f'<text x="50" y="92" font-size="13" fill="{CYAN}">STEP 32 / 06　|　7 位專家 = 7 條獨立審核路徑（E1..E7）　|　'
     f'全倉 {REG["scan"]["all_files"]} 檔 / {REG["scan"]["text_files"]} 文本 / {R["key_numbers"]["ratio_declarations"]} 條比值聲明　|　零圓/橢圓原語</text>',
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
    cid = f'ep{PID[0]}'
    s.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{PAPER}" stroke="{SAND}"/>')
    s.append(f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{ww}" height="{hh}"/></clipPath></defs>')
    s.append(f'<g clip-path="url(#{cid})">')
    txt(x+14, y+26, title, 14, CYAN)
def end(): s.append('</g>')

# ---- 1 七位专家相位环（纯线段） ----
panel(40, 136, 660, 430, "一 · 七位專家 / 七條獨立路徑（祈使令，非提問）")
cx, cy, rr = 190, 350, 118
pts = []
for k in range(7):
    a = -math.pi/2 + 2*math.pi*k/7
    pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
for k in range(7):
    A, B = pts[k], pts[(k+1) % 7]
    line(A[0], A[1], B[0], B[1], CYAN, 1.6)
    line(cx, cy, A[0], A[1], SAND, .7, "3 3")
for k, p in enumerate(R["panel"]):
    a = -math.pi/2 + 2*math.pi*k/7
    lx, ly = cx + (rr+26)*math.cos(a), cy + (rr+26)*math.sin(a)
    txt(lx, ly, p["id"] + " " + p["phase"].split(" · ")[0], 10, GOLD, "middle")
    txt(lx, ly+14, p["role"].split(" / ")[0][:8], 9, INK, "middle")
# 右侧列指令
yy = 182
for p in R["panel"]:
    txt(370, yy, f'{p["id"]} {p["role"]}', 11, INK)
    txt(370, yy+16, p["directive"][:44], 9, CYAN)
    yy += 55
end()

# ---- 2 长宽比量纲谱系（对数横轴 + 节点） ----
panel(720, 136, 640, 430, "二 · 長寬比量綱譜系（10 類 kind · 25 節點）")
x0, y0, aw = 760, 210, 560
# 对数轴 0.001..1000
def lx(v):
    v = max(1e-3, min(1e3, abs(v)))
    return x0 + (math.log10(v) + 3) / 6 * aw
for dec in [-3, -2, -1, 0, 1, 2, 3]:
    xx = lx(10**dec)
    line(xx, 190, xx, 490, SAND, .6, "3 3")
    txt(xx, 508, f'10^{dec}', 9, GOLD, "middle")
kinds = list(REG["kinds"].keys())
colors = [INK, CYAN, RED, GOLD, GREY, "#8d8578", "#6a8f7a", "#9a6f8f", "#7c8fa0", "#a08d68"]
for i, k in enumerate(kinds):
    yy = 200 + i*27
    line(x0-30, yy, x0+aw+10, yy, "#efe8d8", .7)
    txt(746, yy+4, k[:20], 9, colors[i % len(colors)])
for n in REG["nodes"]:
    ki = kinds.index(n["kind"])
    xx, yy = lx(n["value"]), 200 + ki*27
    line(xx, yy-6, xx, yy+6, RED if n["value"] in (0.0495, 0.0495146, 0.221) else colors[ki % len(colors)], 2.0)
line(lx(0.0495), 190, lx(0.0495), 490, RED, 1.0, "5 4")
line(lx(0.221), 190, lx(0.221), 490, RED, 1.0, "5 4")
txt(760, 532, '紅虛線 = 兩組同名異物：0.0495（S_over_V ↔ 弧垂比）/ 0.221（三種量綱）', 10, RED)
end()

# ---- 3 新发现 + 近值 alias ----
panel(40, 590, 660, 350, "三 · 本輪新發現（無人點名，機檢先發現）")
txt(58, 646, R["new_finding"]["id"] + "　" + R["new_finding"]["title"], 13, RED)
line(54, 658, 684, 658, SAND)
for i, seg in enumerate([
    "case_dual 的 S_over_V = 0.0495146",
    "　→ 1D 表面積/體積比（球 3/R 與正方體 6/a 的巧合）",
    "z2_handle_review 的 arc_sag_over_B_px = 0.0495",
    "　→ 2D 弧垂/身寬（手把俯視弧高 23px / B=465）",
    "兩者在 4 位小數重合，量綱完全不同",
    "step-23 的 dimension_registry.json 只登記 0.221 一組",
    "　→ 本例屬 R55 家族未登記實例，已寫入本輪台賬",
]):
    txt(58, 680+i*23, seg, 11, INK if i % 2 == 0 else CYAN)
txt(58, 892, '處置：只登記為量綱標籤推廣派單，不改任何數值 / 幾何 / 閾值', 11, RED)
end()

panel(720, 590, 640, 350, "四 · 兩組近值 alias（同量綱、差 <3%）")
txt(740, 646, 'N02 / N03：61.6176 vs 60.0（rel 0.02625）', 12, GOLD)
txt(740, 666, '俯視長寬為準下的兩個不同軸，值近但不可互判', 10, CYAN)
txt(740, 696, 'N21 / N22：1.7321(√3) vs 1.6862（rel 0.0265）', 12, GOLD)
txt(740, 716, '解析真值 ↔ Fibonacci 360 方向網格實測（採樣誤差 2.65%）', 10, CYAN)
line(735, 736, 1340, 736, SAND)
txt(740, 758, '長寬比口徑鏈（五介質，不換尺子）：', 11, INK)
for i, q in enumerate(["2D 真源像素比", "spec 8 斷面", "1024 面網格", "3D 可旋轉 HTML", "n=32 線密度譜系"]):
    xx = 745 + i*117
    txt(xx, 790, q[:12], 9, CYAN)
    if i < 4: line(xx+95, 783, xx+110, 783, GOLD, 1.4)
txt(740, 826, '名義標註 350/250/200 與像素不自洽（3 條）只登記、不取平均、不回填幾何', 10, RED)
txt(740, 848, '三欄縮放 3.54 / 4.05 px/mm 各自歸一；T1 width_over_depth = 1.0716', 10, INK)
end()

# ---- 4 门与互证 ----
txt(50, 985, f'專家門 {G["passed"]}/{G["total"]}　|　融合互證 4 條結論各被另一專家獨立復現　|　'
             f'既有門全綠、rigor_scan 11/11　|　元認知置信度 {R["metacognition"]["confidence"]}/100', 13, GOLD)
txt(50, 1009, '審核自查：P2/P4 與 A-7/A-8/A-16 共 3 類判據定義錯（簡繁口徑 / 寫死對象假設 / 目錄級 status），'
              '已修為語義化與結構化檢查 —— 與 P5 結論同族，產物與閾值未動', 11, RED)
txt(50, 1033, '舊檔一字未改 · 專家為方法學錨點非真人署名 · 台賬 25 節點為關鍵聲明登記非窮盡全庫字面', 11, CYAN)
txt(50, 1057, 'UNSET 未填 · 概念級非工程圖紙 · 引擎仍 7 / 技能不增 / 增長形態仍 15 · 全綠 ≠ 元認知滿意', 11, INK)
s.append('</svg>')
svg = "\n".join(s)
assert "<circle" not in svg and "<ellipse" not in svg
p = ROOT / "design/14_專家組隊全倉審核_長寬比專題"
p.with_suffix(".svg").write_text(svg, encoding="utf-8")
cairosvg.svg2png(bytestring=svg.encode(), write_to=str(p.with_suffix(".png")), output_width=W, output_height=H)
print(json.dumps({"svg": str(p.with_suffix(".svg")), "png": str(p.with_suffix(".png")),
                  "line_tags": svg.count("<line"), "circle": 0, "ellipse": 0}, ensure_ascii=False))
