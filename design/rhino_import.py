# -*- coding: utf-8 -*-
"""step-21 可导入 Rhino 的设计曲线（rhinoscriptsyntax，Rhino 8 PythonScript 执行）
数据全部来自 design/curve_points.csv 实测点列，不新增器物尺寸、不填 UNSET。
A = 圆形断面扫掠（R40）；B = 4 角点楔形（step-17 新真源）。**两分支并列，不裁决 TASK-093**。
用法：Rhino → 工具 > PythonScript > 编辑/运行本文件；或 `_RunPythonScript`。
需试错验证：Rhino 版本对 rhinoscriptsyntax 的 AddInterpCurve / AddPolyline 参数差异。
"""
import csv, os, rhinoscriptsyntax as rs
HERE=os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else rs.WorkingFolder()
CSV=os.path.join(HERE,"curve_points.csv")
groups={}
with open(CSV,encoding="utf-8") as f:
    for r in csv.DictReader(f):
        key=(r["group"],r["curve"])
        groups.setdefault(key,[]).append((float(r["x"]),float(r["y"]),float(r["z"])))
def layer(g):
    n="STEP21_"+g
    if not rs.IsLayer(n):rs.AddLayer(n)
    return n
made=0
for (g,name),pts in sorted(groups.items()):
    if len(pts)<2:continue
    rs.CurrentLayer(layer(g))
    if g.startswith("B_"):rs.AddPolyline(pts)          # 4 角点楔形：直边，保硬棱
    else:rs.AddInterpCurve(pts,degree=5)               # 5 阶，与全库阶数口径一致
    made+=1
rs.CurrentLayer("Default")
print("step-21 imported curves:",made,"| A/B 双分支并列 | 概念推定，非工程尺寸")
