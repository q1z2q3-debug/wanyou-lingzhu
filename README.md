# 器物造像 · artifact-3d-view-workflow v3.5.0

> **远端仓库**：<https://github.com/q1z2q3-debug/wanyou-lingzhu> · `main` / `v3.5.0` · Pages 索引 `index.html`


把"器物概念设计图"从一次性的运气，变成可复用、可审计、会自我批评、且**会自己搭台**的产线。

> **v3.5.0 灵魂升维**：平台型提示词是搭台，不是划笼。
> 本 Agent 名 **万有灵助**，可自定角色定位、自撰平台型提示词、自决技能与插件；
> **有则检索直接用，无则无中生有**。该授权写入灵魂 §0，自指、永久、只增不减。

## 这个版本最大的变化

v0.1~v0.6 只有 skills（会做什么）。v0.7 增加了 agent/（为什么做、怎么知道错了、怎么改）。**v0.8 补上了节拍：不必同形、但可同构的呼吸节律，以及自布置任务 → 推送 → 高质量落地门。**

```
L∞ 节律层  agent/breath/          吸→呼→停，横切全层的时基（v0.8 新增）
L5 突破层  agent/plugins/          插件化扩展
L4 迭代层  agent/self-improvement/ 双驱动闭环（反应式 + 主动式，含⑦自布置）
L3 元认知层 agent/metacognition/    三问自检 / 置信度评分 / 漂移检测 / 停手条件 / 13项审计
A  自主层   agent/autonomy/        自布置任务板 / 推送契约 / 落地门（v0.8 新增）
L2 灵魂层  agent/soul/charter.md    价值锚 / 审美判据 / 拒绝清单 / 灵魂自检
L1 技能层  skills/                  11 个技能
L0 记忆层  agent/guidance/          用户指导日志 ledger + 复盘 retro
```

## 快速开始

1. 先读 `agent/soul/charter.md` §0（平台宪条，永久生效）与 `agent/MANIFESTO.md`（内核总纲）
2. 再读 `agent/metacognition/audit.md`（交付前 13 项，每次必勾）
2b. 读 `agent/breath/rhythm.md`（吸/呼/停）与 `agent/autonomy/task-board.md`（自己派活）
3. 做具体图时查 `skills/<技能名>/SKILL.md`
4. 记住一条铁律：**用户在对话里给的每一条纠正，必须写进 `agent/guidance/ledger.md`**

## 三次最痛的教训（都写在 ledger 里）

| 事故 | 根因 | 补丁 |
|---|---|---|
| 用户说"完全不一样" | 把器物当名字而非锁定结构 | form-lock |
| 嘴把画成一条直线 | 未定义正交投影可见性 | 俯视三要素 |
| HTML 打开一片空白 | 相对路径在 file:// 下失效 | 内嵌 + 审计第9项 |
| 镜像图静默通过审计 | form-lock 锁结构未锁朝向手性 | 元素表必写「嘴在哪侧」+ form-lock 第 9 项 |
| 提示词去不掉水印 | 平台级水印 | 颜色掩膜 inpaint + 笔画回贴 |
| 「持续迭代」其实没事件就停 | 触发条件全反应式 | L∞ 时基 + 主动式驱动 |
| 把「平台没写」当成「我不许做」 | 插件契约制度性自限 | 灵魂 §0 自授权 + 双通道 + PP 登记册 |
| 提梁类器物无投影规则 | 既有技能只覆盖三类形体 | v3.5.0 无中生有新建 handle-projection |

## 目录

- `skills/vector-drafting/SKILL.md` + `scripts/vector_drafting.py` —— **原生矢量定稿通道（9 图层，可编辑）**
- `scripts/engineering_drawing.py` —— **AI 工程图档**一键复跑（两页 SVG/PNG/PDF）
- `skills/engineering-drafting/SKILL.md` + `projects/prajna-handle-teapot/engineering/` —— 工程图技能、产物、15 项审计
- `scripts/topology_pipeline.py` —— **拓扑母网格 → 三视 SVG/PNG → 单文件 3D HTML** 一键复跑
- `skills/topology-wireframe/` + `skills/single-file-3d/` —— 融仓双技能
- `projects/prajna-handle-teapot/topology/` —— 拓扑线框三视图、3D HTML、15 项审计、浏览器实跑截图
- `projects/prajna-handle-teapot/model/frontier/` —— **顶级技术栈成果（watertight SDF 壳体、analysis.json、五张工程分析图、自包含交互 HTML）**
- `scripts/build_frontier_model.py` —— 14 步可复跑主脚本
- `skills/frontier-implicit-cad/SKILL.md` —— 顶级通道技能
- `projects/prajna-handle-teapot/model/engineering/` —— **工程视角壳体（壁厚/开口/贯通流道/剖切检验/假设与检验清单）**
- `scripts/build_engineering_model.py` —— 可复用工程化脚本
- `skills/engineering-shell/SKILL.md` —— 工程视角技能
- `projects/prajna-handle-teapot/model/` —— **三维概念模型（.glb/.obj/.stl + DNA + 双角色规格书 + 轴测预览）**
- `scripts/build_3d_model.py` —— 参数化、可换器物复用的建模脚本
- `skills/dual-role-modeling/SKILL.md` —— 双角色协同技能
- `projects/prajna-handle-teapot/三形態解讀.html` —— **单文件自包含 HTML 解读页（零外链）**
- `docs/label-whitelist.md` —— 三视图标签白名单（繁体唯一写法）
- `projects/prajna-handle-teapot/三形態對照板.png` —— **三形态并排对照板（零生成漂移）**
- `skills/spout-body-junction/SKILL.md` —— **嘴身连接状态复刻规则**
- `skills/handle-projection/SKILL.md` —— **首个「无中生有」能力面（提梁三态投影）**
- `agent/soul/platform-prompts.md` —— **平台型提示词登记册（自进化载体）**
- `agent/breath/hourly-rhythm.md` —— **每小时节律契约（24 条整点任务，推进≠刷屏）**
- `docs/自在燒壺_第三步_壺嘴核心區審核對照.md` 深化章 —— A1 口部 / A2 交界处 / A3 整体拓扑走向，21/21 门
- `runs/vector_sop/z1_aspects_measurement.json` —— 三审核面真源测量值
- `docs/自在燒壺_第十一步_蓋座珠鈕核心區.md` —— **Z4**：四环盖板、整球珠钮、侧视双孔，12/12 门
- `runs/vector_sop/z4_zone_state.json` —— Z4 区门
- `lotus_4d.html`、`lotus_4d_result.html`、`design/20_蓮花_四維認知_四相位.png` —— **step-38**：
  九莲子四维认知莲花（三视同源 / 1234D 映射 / 九相位锚点 / 22 门 8 反事实）
- `lotus_3d.html`、`lotus_result.html`、`design/19_蓮花_四相位.png` —— **step-37**：
  盛开莲花九莲子 3D 可旋转（复刻升级、零 3D 库、3156 线段 / 2688 面、20/20 门）
- `vessel_3d.html`、`runs/vessel_truth/measurements.json`、
  `runs/vessel_3d_data.json`、`design/18_鼓腹陶罐_3D四相位.png` —— **step-36**：
  新真源组鼓腹陶罐 3D 可旋转（H/D 0.92、896 顶点 / 1792 面、零圆原语、18/18 门）
- `claim_chain_result.html`、`design/17_落實鏈_吃一塹長一智.svg/.png`、
  `runs/claim_chain/registry.json` —— **step-35**：吃一堑长一智·学即行，
  悬置声明落实链、87 权威节点、反事实 3 红 1 绿、20/20 门
- `washer_ratio_result.html`、`washer_3d_v2.html`、
  `design/16_水洗長高比升級_對照板.svg/.png`、`specs/washer_biconical_v2_truth.json`、
  `runs/washer_biconical_v2/` —— **step-34**：长高比升级（有效真源 0.6049 校正，
  旧版 0.7143 偏高 18.09%），v2 几何 / 可旋转 3D / 四类口径台账 / 20/20 门
- `washer_upgrade_result.html`、`washer_3d_upgraded.html`、
  `design/15_水洗升級_審核結論落地.svg/.png`、`projects/bodhi-water-washer/ratio_profile/`
  —— **step-33**：升级水洗（专家审核结论落地），25 长宽比节点四元组、
  升级版 3D 量纲面板、R66-F1 派单关闭、7 份旧档 hash 冻结、18/18 门
- `expert_audit_result.html`、`design/14_專家組隊全倉審核_長寬比專題.svg/.png`、
  `runs/expert_audit/` —— **step-32**：元认知 × 专家组队全仓审核（长宽比专题），
  7 位专家 7 独立路径、1440 声明 / 25 节点、0.0495 同名异物机检新发现、18/18 门
- `washer_form_result.html`、`design/13_水写真源形制_對照板.svg/.png`、
  `specs/washer_biconical_truth.json`、`runs/washer_biconical/` —— **step-31**：
  水洗形制真源仲裁（4 图有效真源）→ 双锥菱形母線重建 → 新 1024 面網格，
  `washer_3d.html` 已切換新形制；16/16 門
- `washer_3d.html` —— **step-30**：升级后的水洗 3D 可旋转（单文件零外链、手写投影、
  拖拽/触摸/缩放/自动旋转/三模式/线密度 n 滑块 6~48）；
  `design/12_水洗3D可旋轉_靜態預覽.png`、`scripts/washer_3d_runtime.js`、14/14 门
- `design/11_已有項目升級_四案例線譜系.svg/.png`、`project_upgrade_result.html`、
  各案例 `line_profile/` —— **step-29**：升级已有项目，四案例回灌线分布律（旧档一字未改）、16/16 门
- `design/10_線分布律驅動設計板.svg/.png`、`design/line_points.csv`、`line_density_result.html` —— **step-28**：
  「用起来」：圆=线取极限落到纯线段设计产出（零圆原语、n 可调、双密度）、14/14 门
- `runs/case_dual_analysis/`、`design/09_已知案例雙分析_無礙壺與水洗.svg/.png`、`case_dual_result.html` —— **step-26**：
  無礙壺 × 水洗已知案例双分析（轴向/球面分工、真源矛盾登记）、14/14 门、只读分析
- `runs/two_body_experiments/`、`design/08_雙實驗_球體與正方體.svg/.png`、`two_body_result.html` —— **step-25**：
  球 × 正方体双实验（360 视角 + 1D/2D/3D/4D 映射）、投影不变量三元组、14/14 门
- `runs/washer_rotational/`、`design/07_回轉體重建_等寬與對稱.svg/.png` —— **step-24**：
  回转体真圆断面重建（`circle_profile`）+ 5% 适用性闸门，反算门 26/26、重建门 12/12
- `design/dimension_registry.json`、`design/B_mesh/`、`design/06_迭代成果_量綱與B網格.svg/.png` —— **step-23**：
  量纲机检 + B 分支封闭网格（obj/stl/glb）+ 独立复算（14/14 门）
- `design/perfect_design.json`、`design/05_完美設計_雙形制對照板.svg/.png`、`design/curve_points_B.csv` —— **step-22**：
  量纲澄清 + 双形制可切换设计引擎 + 完美设计对照板（14/14 门）
- `design/` —— **step-21**：实测真源 `design_truth.json`、壶嘴设计细部图 SVG/PNG、
  1175 行可导入点列 `curve_points.csv`、Rhino 导入脚本 `rhino_import.py`（A/B 并列不裁决）
- `rhino_p4p5.html` / `docs/Rhino_P4P5_實操口徑.md` —— **step-20**：Rhino P4 壶把 + P5 壶盖/钮/气孔逐命令实操（模板第5条三项落地、12/12 门）
- `rhino_p2p3.html` / `docs/Rhino_P2P3_實操口徑.md` —— **step-19**：Rhino P2 开孔 + P3 壶嘴逐命令实操（实测坐标表、A/B 双分支、12/12 门）
- `rhino_guide.html` / `docs/Rhino_工業級茶壺建模指導.md` —— **step-18**：Rhino 工业级茶壶建模指导 P0→P9（英文命令 + 中文菜单路径 + 参数 + 排错 + 需试错验证清单）
- `docs/自在燒壺_第十七步_新真源全面升級.md` —— **整合审核第四轮**：新有效真源全面升级、长宽以俯视为准、高度全冻结、形制冲突显式登记，12/12 门
- `runs/integration/integration_step17_upgrade_state.json` —— 新真源升级门状态
- `docs/自在燒壺_第十六步_手把升級.md` —— **整合审核第三轮**：手把升级、R49 仲裁首次实战、复合量反噬检测，12/12 门
- `runs/integration/integration_handle_upgrade_state.json` —— 手把升级门状态
- `docs/自在燒壺_第十五步_Z1殘差復門與真源仲裁.md` —— **整合审核第二轮**：TASK-087 闭环、双真源仲裁、复合量反噬检测，12/12 门
- `runs/integration/integration_z1_residual_state.json` —— Z1 残差复门状态
- `docs/自在燒壺_第十四步_手把側俯視復門.md` —— **整合审核首轮**：手把侧/俯视复门 + 四张实物设计图交叉验证，12/12 门
- `runs/integration/integration_handle_state.json` —— 整合审核手把复门状态
- `docs/自在燒壺_第十三步_版式與三視標註.md` —— **Z6 收口**：上两下一下排居中、中心虚线、留白尺寸线，12/12 门
- `runs/vector_sop/z6_zone_state.json` —— Z6 区门（分区链 Z1..Z6 全闭环）
- `docs/自在燒壺_第十二步_銘牌核心區.md` —— **Z5 铭牌**：胶囊形 + 竖排六字 + 三视可见性，12/12 门
- `runs/vector_sop/z5_zone_state.json` —— Z5 区门
- `docs/自在燒壺_第十步_壺身單變量重繪.md` —— **Z3 S3 重绘**：8 条偏差闭环、圆角真正生效、12/12 门
- `runs/vector_sop/z3_zone_state.json` —— Z3 区门
- `docs/自在燒壺_第九步_壺身結構確定.md` —— **Z3 结构确定**：平面轮廓/高度分层/三视同源，8 条偏差、8/8 门，S3 待命
- `runs/vector_sop/z3_structure_state.json` —— 结构确定门
- `docs/自在燒壺_第八步_橢圓接觸面兩視合定.md` —— **多视图合定三维自由度**：椭圆长/宽/位置，8/8 门
- `runs/vector_sop/z1_ellipse_state.json` —— 椭圆接触面门
- `docs/自在燒壺_第七步_壺嘴位置與尺度校準.md` —— **位置/尺度反哺**：偏下偏小修正、竖直环精化、8/8 门
- `runs/vector_sop/z1_position_state.json` —— 位置/尺度门
- `docs/自在燒壺_第六步_三維認知壺嘴形制.md` —— **三维认知优先**：环形交界 / 圆形断面 / 单一三维源投影，8/8 门
- `runs/vector_sop/z1_3d_cognition_state.json` —— 三维认知门
- `docs/自在燒壺_第五步_提梁核心區審核對照.md` —— **Z2 区**：B1/B2/B3 三审核面、表现层分工、13/13 门
- `runs/vector_sop/z2_state.json` —— 多区总状态（Z1 21/21 · Z2 13/13 · 放行 Z3）
- `docs/自在燒壺_第四步_比例關系統一審核.md` —— **跨区整合审核**：360°×1D/2D/3D/4D 融合互证、10/10 门
- `runs/proportion/比例統一審核解讀.html` —— 单文件零外链解读页
- `docs/矢量圖製作全流程.md` —— **通用六步 SOP**：每步审核通过才放行下一个核心区
- `docs/自在燒壺_第三步_壺嘴核心區審核對照.md` —— Z1 六条偏差、真源测量、12/12 门与诚实边界
- `skills/vector-sop/SKILL.md` —— 逐步审核门技能
- `docs/自在燒壺_第二步_三視升維適量三維圖.md` —— **第二步**：三视 → 3 张适量三维矢量/拓扑图、14 项升维门
- `docs/自在燒壺_第一步_三視圖真源基線.md` —— **自在烧壶专属第一步**：唯一真源声明、上两下一版式、14 项适配门 100%
- `docs/三視圖線框適配測量.md` —— **03 章节真源回归**：7 类偏差、实测坐标、13 项适配门
- `projects/bodhi-teapot-reference/master/菩提無礙壺_三視圖線框_適配100.png` —— 与用户原图适配 100% 的线框三视图
- `docs/概念級產品說明書.md` —— **概念级产品交付等级与完整清单**
- `runs/concept_product/般若自在燒壺_概念級產品畫冊.html` —— 单文件零外链产品画册（16 图 / 8 章节）
- `scripts/build_concept_product.py` / `scripts/concept_product_gate.py` —— 画册生成与 9/9 验收门
- `docs/穹頂全球視角設計.md` / `docs/v3.5.0_穹頂全球視角報告.md` —— **穹顶 × 全面全球视角**与复刻创造平衡
- `scripts/dome_global_view.py` / `scripts/creation_balance_gate.py` —— 几何真源投影与平衡门
- `runs/dome_global/穹頂全球視角設計解讀.html` —— 单文件零外链解读
- `docs/引擎矩陣.md` / `docs/v3.5.0_融合互證引擎報告.md` —— **7 引擎相位对齐互证**与升维创造闭环
- `scripts/fusion_matrix.py` / `scripts/cognitive_projection.py` / `scripts/maturity_9999.py` —— 融合互证、360 认知投影、万分制
- `runs/fusion/融合互證引擎解讀.html` —— 单文件零外链解读
- `docs/專家設計指導書.md` / `docs/v3.5.0_專家指令設計報告.md` —— **四令导**（专家下指令直接改设计）与前后实测
- `templates/Design-Directive-Card.md` —— 可复用指令卡；`runs/expert_directive/` —— 前后对照板与解读 HTML
- `docs/突破999_四重指导.md` —— **四重指导与真值接口**（怎么突破到 999 的完整答案）
- `scripts/rigor_scan.py` + `scripts/maturity_999.py` —— 全仓判据自审 11/11、千分制成熟度实测
- `skills/expert-panel/SKILL.md` —— 四问归约：可证伪 / 可复跑 / 可辨 / 可教
- `scripts/sdf_reverse_projection_check.py` + `runs/sdf_reverse_check.json` —— **SDF 端到端反算门**（场→等值面→投影三路交叉，17/17）
- `scripts/build_frontier_html.py` —— 顶级解读页可复跑生成器
- `docs/v3.5.0_SDF端到端推進報告.md` —— R27 两处几何层矛盾自查与全量重跑记录
- `scripts/reverse_projection_check.py` + `runs/reverse_check.json` —— **可见性反算门**（23/23 全过，几何层↔文字层机器对齐）
- `specs/asymmetric_vessel.json` —— 第四类器物：非对称件
- `docs/v3.5.0_推進報告.md` —— 本轮推进与自查拦截记录
- `scripts/asset_to_mesh_pipeline.py` + `specs/` + `skills/asset-to-mesh/` —— **二维资产→三维网格通用通道**（换 spec 即跑新器物）
- `docs/待辦批量推進報告.md` / `docs/工藝方交接單.md` —— 实证报告与工艺方交接单
- `gallery/` —— **Pages 子路径可视化画廊**（四案例解读页，单文件自包含）
- `docs/畫廊與Pages.md` —— 画廊生成与外链校验口径
- `docs/案例與Release索引.md` —— **四個案例與 Release 資產對照**
- `agent/` —— 内核：灵魂、元认知、**呼吸节律**、**自主推进**、迭代引擎、指导日志、插件（项目重心）
- `skills/` —— 11 个可调用技能
- `templates/` —— 灵魂卡、元素表、提示词模板
- `docs/` —— 工作流与设计系统
- `projects/bodhi-water-washer/` —— 菩提水洗/菩提壶完整案例
- `index.html` —— 浏览器翻阅全部文件

## 边界

所有产出均为**概念设计效果图，不是工程图纸**，不可直接交付加工。
