# step-21 设计数据（可导入 Rhino）

- `design_truth.json`：由 `SPOUT / HANDLE / CIRCLES / KNOB` 几何**实测反算**的设计读数，
  含两处过期声明的核对结论。概念推定，非工程尺寸。
- `curve_points.csv`：实测点列（A 圆断面 8 断面/24 经线/8 交界弯折/12 口面网格、
  提梁 64 点、盖座四环、珠钮 15 线，B 楔形 8×4 角点）。
- `rhino_import.py`：Rhino 8 PythonScript 导入脚本，按 group 分层建曲线；
  **A/B 双分支并列，不裁决 TASK-093**。
- `04_壺嘴設計細部圖.svg / .png`：从同一几何源真出的设计细部图（四窗口 + 实测读数标注）。

口径：未填 UNSET；未改 `spout_len` / `tip_z_bias` / `spout_elev_deg`（防凸出 0.221
与轴倾角 46 的复合量反噬）；引擎仍 7。
