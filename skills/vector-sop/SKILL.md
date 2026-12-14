# Skill: vector-sop（矢量图制作全流程 · 逐步审核门）

## 触发
用户要求「审核对照 / 迭代矢量图 / 形成全流程步骤 / 每步审核通过再进行下一核心区 / 某部件认真对待」，
或对已有矢量图指出局部不对时。**不适用于**从零画一张图、纯格式转换、AI 生图创作。

## 输入
- 唯一真源图（可多张：用户原图、放大线框、渲染对照、已过适配门的图）
- 现有矢量资产（SVG/PNG）与几何脚本
- 唯一参数源（如 `dna.json` / `assumptions.json`）

## 步骤（严格串行，门不过即停）
1. **S0** 逐张声明真源 → 切分核心区 Z1..Zn → 写冻结清单
2. **S1** 我方矢量 vs 真源并置 → 偏差清单，每条须带 `measure` 可测判据
3. **S2** 只从真源测量（bbox / 斜率角 / 线束密度 / 可见性 / 半径）；测量值与设计参数分开存
4. **S3** 只重绘当前区、其它区冻结、数值全同源、同一脚本重出全部产物
5. **S4** 该区 12 项专属门全过
6. **S5** 回灌 + 复跑全部既有门；审核章节须绑定可跑脚本/证据 JSON
7. **S6** 六步全过才写 `next_zone`；下一区从 S1 重新起步，不继承通过状态

## 区内部审核面（aspect）
每个区切成若干审核面（如 Z1：A1 口部 / A2 交界处 / A3 整体拓扑走向），各自独立测量、
独立判据、独立过门：S1 偏差按 aspect 分组、S2 出独立测量 JSON、S4 追加专属判据。
**任一 aspect 未过，整区不算过**，停在 S4；aspect 证据路径须写进审核表。
用户说「除了看 X，还要看 Y / 整体走向」时，按 aspect 重开该区 S1→S5，不跳下一区。

## 跨区整合审核（区级全过之后）
区级全过 ≠ 全图比例统一。以主体为基准 (B,H0) 归一所有部件，跑 360° × 1D/2D/3D/4D 融合互证：
1D 签名+AST 查私藏系数 → 2D 三视占比 → 3D 360 球面凸包面积比 + 各部件 Cauchy 自证 →
4D 版本轨迹零漂移 → 6 条相邻维互证边+闭环。Fibonacci 方向用于均值/覆盖，赤道每 1° 环用于连续性。
发现未登记系数 → 登记进唯一参数源、脚本改读、产物重出（口径统一非新增尺寸）。
可跑证据：`scripts/proportion_unity_check.py`、`runs/proportion/proportion_unity.json`。

## 多区状态机 / 表现层分工
`state.json` 存 `current_zone` / 各区 gate / `zone_states` / `next_zone`；每区独立门脚本，
总门 `all_pass` = 各区全过 + 既有门全绿；下一区从 S1 重新起步，不继承通过状态。
3D 网格高频细节受 MC 步长与 Nyquist 限制（如 `grip_rings=8`），**矢量线描不受此约束**；
两类参数分别登记（`vector_*` 表现层键 + 分工说明，标注非器物尺寸），否则表现层会静默矛盾。
可跑证据：`scripts/z2_aspects_measure.py`、`scripts/z2_zone_gate.py`、`runs/vector_sop/z2_state.json`。

## 输出
`runs/vector_sop/state.json`（steps / z1_gate / next_zone / honesty）、
`runs/vector_sop/z1_aspects_measurement.json`（各 aspect 测量值）、迭代后的 SVG+PNG、
审核对照文档、技能/审计/任务板/复盘回灌。

## 边界
- 门不过：停在当前步，不跨区、不铺开、**不降阈值**
- 判据定义错误（测量对象选错）修校验器并如实记录；几何层与阈值不动
- 不宣称逐像素相同；差值幅度对不上要写进诚实边界
- 概念级线框 ≠ 工程图纸；UNSET 不填；不新增器物数值
- 不新增引擎 / 不升格技能（防膨胀），作为 E5 的一种触发形态

## 复跑
```
python3 scripts/z1_aspects_measure.py
python3 scripts/prajna_3d_views.py
python3 scripts/vector_sop_gate.py
```
