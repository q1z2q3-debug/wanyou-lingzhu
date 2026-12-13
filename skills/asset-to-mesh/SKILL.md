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

## 已实证（v2.1.0）
三份 spec 各跑一遍：水洗回转体 1024 面、提梁壶嘴把轴 3328 面、六棱柱 576 面；
回转体正视/侧视宽度差 `0.0`（相对差 0.0）✅；正六棱柱 120.0 vs 103.9 不等宽 ✅。
