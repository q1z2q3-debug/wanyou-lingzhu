---
name: asset-to-mesh
description: 二维资产 → 三维网格「通用通道」。输入参数化元素表 JSON，输出 glb/obj/stl + 三视图可见性推导 + 机器可校验 manifest。换一份 spec 即可跑新器物，不改代码。
---
# 二维资产 → 三维网格通用通道（TASK-032 · v2.1.0）

## 为什么是「通用」
此前 `build_engineering_model.py` / `build_frontier_model.py` 都把器物轮廓、嘴把、提梁写死在脚本里，
换个器物要改代码 —— 这是**能力**，不是**通道**。
本通道把「器物是什么」抽成 `specs/*.json`，把「怎么建、怎么推可见性、怎么导出」留在代码里。

## 三步法
1. **写 spec**：`sections[[z,a,b]]` + 轮廓参数（削角、顶点圆角、边段数、壁厚）+ `symmetry`
   （`rotational` / `prism` / `spout_handle`）+ 可选 `cross_view_part`
2. **跑通道**：`python3 scripts/asset_to_mesh_pipeline.py specs/X.json runs/X`
3. **读 manifest**：`parts / triangles / visibility.width_rule / handedness`，以及 glb/obj/mtl/stl 四格式

## 可见性推导（与 `projection-visibility` 对齐，机器可读）
| symmetry | 宽度规则 | 手性 |
|---|---|---|
| rotational | 正视 = 侧视 = 2·max(r) | **显式 N/A**，不可留空 |
| prism | 正视 2a / 侧视 √3·a，**不等宽** | 按棱面朝向声明 |
| spout_handle | 正视分居两端 / 侧视重合 / 俯视对穿 | 必须写嘴在哪侧；共轴 ≠ 重叠 |

`cross_view_part` 自动带出「同一部件的三种投影，非三个部件」注记（提梁三态）。

## 否定式禁令
- 严禁把器物参数写回代码（换器物只准换 spec）
- 严禁回转体手性留空（写 `N/A (explicit)`）
- 严禁把概念网格称为可加工模型；工艺常数 UNSET 不填
- 严禁跳过 `manifest.json`，它是「通道跑通」的唯一凭据

## 第四步：反算验收门（v2.2.0 增）
`python3 scripts/reverse_projection_check.py` → `runs/reverse_check.json`。
从网格反算三视包围盒，与 `width_rule` 数值对照；通用查三视等高/左右对齐/前后对齐，
分类查等宽性、棱柱 2/√3 比例、手性、跨视三态、镜像对称性、质心偏轴、偏置声明。
**不过不算通道跑通**：文字层与几何层必须机器对齐（R19 通用化）。

**step-24 增**：`rotational` 类另查 **3 项回转适用性**（`rotational_applicability()`）——
绕 Z 每 1° 的 360 方位投影宽度起伏 ≤5%、同 z 断面按半径分簇后的簇内圆度 ≤5%、
方位等角性 `max_angular_gap_ratio` ≤1.2，以及 `width_rule` 的 2·max(r) 数值对照。
**等宽只是回转的必要条件，不是充分条件**：正方形正视/侧视也等宽，旧削角方柱 5/5 全过却不是回转面。
口径借鉴公开项目 `zmzxy/suyuan-cad` 的 5% 对称性闸门，实现独立、未引入其代码。

| symmetry | 几何轮廓 | 宽度规则 | 手性 |
|---|---|---|---|
| rotational | **真圆断面** `circle_profile`（母线绕 Z 回转） | 正视=侧视=2·max(r) | 显式 N/A |
| prism(sides=6) | **真六棱柱** `hex_profile` | 正视 2a / 侧视 √3·a | 棱面朝向声明 |
| spout_handle | 削角矩形 + 嘴把轴 | 分居/重合/对穿 | 必须写嘴在哪侧 |
| asymmetric | 削角矩形 + `center_offset` | 包围盒实算，**禁镜像复用** | 必须声明偏置方向 |

## 已实证（v2.1.0）
四份 spec 各跑一遍：水洗回转体 1024 面、提梁壶嘴把轴 3328 面、真六棱柱 432 面、非对称件 2496 面；
回转体正视/侧视宽度差 `0.0`（相对差 0.0）✅；正六棱柱 118.89 vs 103.92 不等宽 ✅；反算门 23/23 全过（step-24 后 26/26）。

## 已实证（step-24 回转体重建）
`specs/washer_rotational.json` 不改一行，`circle_profile` 重建四格式：仍是 4 分件 / 1024 面，
但 360 方位宽度起伏 **0.292893 → 0.004604**（32 边形离散效应）、方位等角比 **6.999 → 1.000**、
断面圆度 **0.0**，适用性闸门 `applicable: true`。旧网格用同一闸门回测判 `false`。
口径登记：真回转体要求绕轴旋转不变，不是「哪两个方向看起来一样宽」。
