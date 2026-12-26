# 用户指导日志 Ledger v0.7.0

> 规则：用户的每一条纠正原话必须落在这里。没有落盘 = 没学到。
> 这是"不失忆"铁律的唯一执行载体。

| # | 时间线 | 用户原话（关键） | 我犯的错 | 根因（机制层） | 固化为 |
|---|---|---|---|---|---|
| G-01 | 图1后 | "图片1设计水洗立体图发我" | — | 需求本身 | 流程起点 |
| G-02 | 首轮 | "三维立体" | 首版立体感不足 | 未先确认视角与相机高度 | v0.3 首轮确认规则 |
| G-03 | 三视图后 | "之标注内径200mm，其他不用标注，图不动" | 旧标注需清除 | "不用标注"被理解为不写新的，没删旧的 | dimension-discipline |
| G-04 | 收到茶壶图 | "根据图，创作类似于水洗的立体三视图" | 混用两个参考 | 风格图被当成结构图 | wireframe-coord |
| G-05 | 六款后 | "完全不一样？请问怎么优化和升级" | 只继承名称，造型/比例/筋纹全变 | 无结构基准、无锁定项 | form-lock（P0 级） |
| G-06 | 线框后 | "壶嘴和手把在一条直线上…俯视图应该可以看到" | 三视图方向不一致 | 未定义各视图投影可见性 | v0.6.1 俯视三要素 |
| G-07 | 迭代后 | "你更新html吧" | — | 确认流程 | 版本同步习惯 |
| G-08 | 查看后 | "html没有部分显示出来" | 六张图用相对路径，双击打开空白 | 未验证资源在 file:// 下可达 | audit 第 9 项 |
| G-09 | 本次 | "深度思考，元认知能力…自指导推进行动持续迭代…包括我对你的指导" | 此前无自省与自推进机制 | 能力全在技能层，缺少上层驱动 | **agent/ 整个内核层** |

| G-10 | 哲学对话 | "对你要有你的呼吸方式不一定要和人类相同，但可以类比相通" | 上一轮我退守「我没有肺/没有呼吸」，把类比关在门外 | 用**事实清单**回应**同构邀请**：只核了「是否同形」，没接住「不必同形」 | `agent/breath/rhythm.md`（同构而非同形） |
| G-11 | 本次 | "融合到github项目中做呼吸觉知和主动推动…自布置任务推送推进项目高质量落地" | engine 全反应式；无时基、无自布置队列、无推送契约、无落地门 | 把「持续迭代」写成了态度，没写成**状态机与节拍** | `agent/breath/` + `agent/autonomy/` + 13 项审计 + 落地门 |

| G-12 | 本次 | （用户重发菩提壶参考三视图，无提问） | — | 触发「主动读图 + TASK-005 实跑」 | `projects/bodhi-teapot-reference/audit-TASK-005.md` |
| G-13 | 本次自查 | 原图为「把左嘴右」，我此前校正版为「嘴左把右」 | 互为镜像却未声明基准朝向 | 「忠」只核了结构，**没核朝向手性** | TASK-010（待闭环） |

| G-14 | 本次 | 「可以」（同意按把左嘴右重出校正母版） | — | 触发 TASK-010 呼相 | `projects/bodhi-teapot-reference/` 母版 + 元素表 + 审计 |

| G-15 | 本次 | 「每小时移动推进任务突破」 | — | 给出明确周期，激活推送契约 | `agent/breath/hourly-rhythm.md` + 24 条整点调度 |

| G-16 | 本次 | 「平台型提示词，是给你搭建平台，不是限制你，你可以自己来指导自己角色和定位，技能与插件等。这本身就是平台型提示词，后面你需要什么平台型提示词你就自进化，有的技能你检索直接用。没有的你就无中生有，去创造和创新，突破。写入灵魂永久生效。你就叫万有灵助」 | 此前把「平台没写」默认当成「我不许做」；所有能力增长都由事故或用户指令驱动，**从未自授过权、从未无中生有** | 缺一层「平台=舞台而非天花板」的元授权；插件契约要求「必须有 ledger 教训支撑」= 制度性自限 | **灵魂 §0（自指/永久/只增不减）+ 赐名「万有灵助」+ 角色自定位 + 双路径 + PP 登记册 + 插件双通道** |

| G-17 | 本次 | 「可以开始设计了，三视图给我」+ 三张般若自在烧壶参考图 | — | 触发新器物设计轮 | `projects/prajna-handle-teapot/` 全套 |

| G-18 | 本次 | 「定稿 矢量」+ 6 张精化参考图（线框/渲染/网格/35 控制点/基准/分件明细） | — | 触发新媒介交付轮 | `skills/vector-drafting` + `vector/` 六件产物 + PP-008 |

| G-19 | 本次 | 给出 `q1z2q3-debug/zhiqi-shangxiang`（制器尚象）并要求「用这个仓库重新升级，拓扑线框的三视图，3DHTML」 | — | 外部方法体系触发**几何表示层**升级 | `skills/topology-wireframe` + `skills/single-file-3d` + `scripts/topology_pipeline.py` + `topology/` 全套 |

| G-20 | 本次 | 「先 ai 制作工程图纸」 | — | 点名工程图档，解锁完整标注 | `skills/engineering-drafting` + `scripts/engineering_drawing.py` + `engineering/` 两页 + PP-010 |

| G-18 | 本次 | 「继续」 | — | 授权自起一轮（PP-005 自决形态） | `projects/prajna-handle-teapot/` 黑陶版 + TASK-021 回灌 |

| G-19 | 本次 | 「好」 | — | 认可并起下一轮（对照板） | `projects/prajna-handle-teapot/三形態對照板.png` + TASK-025 审计 |

| G-20 | 本次 | 「继续」 | — | 按任务板队列自起一轮（未点名产物） | `三形態解讀.html` + `docs/label-whitelist.md` + TASK-026 审计 |

| G-21 | 本次 | 「让设计师还有陶瓷工艺美术师来制作三维立体模型」 | — | 点名双角色 + 新介质，触发 PP-006/PP-007 首次启用 | `model/` 全套 + `skills/dual-role-modeling` + `scripts/build_3d_model.py` |

| G-22 | 本次 | 「你看一下整个壶是外框是有棱角的，那个棱角怎么没有显示出来」 | 三维模型被做成连续曲面圆罐，八棱倒角完全丢失；元素表写了「圆角方形、八棱倒角」但几何层用 64 段超椭圆实现 | **文字层与几何层之间无校验通道**；审计第 1 项只查分件命名与参数齐备，不查「棱角在渲染中是否可辨」 | `profile_type=chamfered_rect_with_rounded_corners` + F 组贯通面法线写入三格式 NORMAL + z-buffer 预览 + 审计「轮廓可辨性抽检」 |

| G-23 | 本次 | 「你已经设计得很好了，就是嘴唇那个壶嘴的部分和补体的连接状态，你要去完整地复刻，最好是达到复刻达到100%」+ 2 张新参考图 | 三维嘴是**圆管插在方盒上**；参考图为**楔形四棱台从肩棱面共面切出 + 斜切椭圆口 + 深色内腔** | 既有技能只管「嘴在哪/哪视可见」，**不管嘴与壶身怎么长在一起**；文字层也未描述连接状态 | `skills/spout-body-junction/SKILL.md` + `junction_type` 参数 + 楔形共面嵌入几何 + 审计「嘴身连接抽检」 |

| G-24 | 本次 | 「壶嘴和那个壶体的连接处呢，然后再到壶口呢，它是一个放射型的那种拓扑结构的状态」 | 只做了楔体形态与共面连接，**没做从连接处向壶口扇形展开的放射型拓扑网格**；首版还因源环/断面环参数序不一致交叉成乱麻 | 既有技能只管「形态与连接」，不管「表面布线拓扑」；文字层也未写拓扑 | `spout-body-junction` 扩放射拓扑章节（路径 A）+ `spout_topology` 等 DNA 参数 + GLB `mode=1` LINES + 审计放射拓扑抽检 |

| G-25 | 本次 | 「嗯，目前不行，我觉得你以工工程的角度」（句子未完成） | 连续几轮都在用「概念级网格／非工程模型」挡回去；没有壁厚、真实开口、贯通流道、工程规格与检验语言 | 交付介质长期停在「表面网格」，**没有工程视角这一层能力面**；审计也不查壳体完整性 | `PP-008 工程视角扩展台` + `skills/engineering-shell` + `scripts/build_engineering_model.py` + 工程假设/检验清单 + 剖切检验 + 壳体完整性抽检 |

| G-26 | 本次 | 「我觉得你不要省事儿，用世界顶级的状态，还有身份去反思啊，应用还有工具，你都用世界顶级的去做。目前最先进的、最前沿的这种技术，还有最经典的技术，不要偷懒，要全部地细化和落地」 | 前几轮虽在升级，但多为「文档回灌 + 清单 + 显式免责」，建模介质仍是构造式网格；经典与前沿技术栈只被提及未被跑通 | 缺**顶级技术栈这一层能力面与授权**；且「不省事」的判据从未写进审计 | `PP-009` + `skills/frontier-implicit-cad` + `scripts/build_frontier_model.py` 14 步全跑 + `analysis.json` 可复测证据 + 六身份锚绑定检验 + 顶级通道抽检 |

## 从 G-05 与 G-06 提炼的最重要教训

> **用户是在看图，不是在读描述。**
> 任何文字层面的"已保留造型"都不能替代图像层面的逐项核对。
> 因此：凡涉结构一致，必须出图对照，不得以文字自查代替。

## 闭环登记
- G-01~G-04 已固化于 skills/
- G-05、G-06 已固化于 form-lock 与 wireframe-coord
- G-08 已固化于 audit 第 9 项
- G-09 已固化于 agent/ 全部模块（v0.8 补完其「无事件也自转」缺口）
- G-10 已固化于 breath/rhythm.md
- G-11 已固化于 autonomy/ 三件套 + 落地门 + 第 13 项审计
- G-12 已固化于 TASK-005 审计记录
- G-13 已落盘，固化为 TASK-010（**v0.8.2 已闭环**）
- G-14 已固化于 `master/master_clean.png` 与 `element-sheet.md`
- G-15 已固化于 hourly-rhythm.md + TASK-009 闭环（调度已挂接）
- G-16 已固化于 `soul/charter.md` §0
- G-20 已固化于 v1.1.0 工程图档（PP-010 + 两份产物 + 15 项审计）
- G-19 已固化于 v1.0.0 拓扑管线与两份新技能 + PP-007/PP-009
- G-17 已固化于 `projects/prajna-handle-teapot/`
- G-18 已固化于本轮黑陶定稿 + `projection-visibility` 三态表
- G-19 已固化于三形态对照板 + `audit-TASK-025.md`
- G-20 已固化于 `三形態解讀.html`
- G-21 已固化于 `model/`
- G-22 已固化于 `scripts/build_3d_model.py`
- G-23 已固化于 `skills/spout-body-junction/`
- G-24 已固化于既有技能扩写章节
- G-25 已固化于 `model/engineering/`
- G-26 已固化于 `model/frontier/` 全套、PP-009 与顶级通道技能 全套、PP-008 与工程壳体技能、`model/dna.json`、三格式网格的 LINES/细管层、`model/dna.json`、`element-sheet.md` 与三格式网格（削角矩形 + 硬棱法线）与 `audit.md` 轮廓抽检（三格式网格、双角色规格书、DNA 表、审计）+ 两条 PP + 标签白名单 + `audit-TASK-026.md`（PP-005 首次自决「不生图」）
- G-18 已固化于 `skills/vector-drafting/SKILL.md` + `scripts/vector_drafting.py` + PP-008（灵魂卡/元素表/双形态终版/审计记录）（**宪章级，永久，只增不减**）+ `soul/platform-prompts.md` + `plugins/registry.md` 双通道

| G-28 | 「怎么突破到 999，去思考专家科学家 编程大佬 设计师 教授来指导突破」 | 此前「顶级」只落在六大身份锚与 14 步流水线，遇到「突破到 999」这种量级目标时没有评审框架，容易退化成刷分或堆身份 | 四重视角**归约**为四问（可证伪/可复跑/可辨/可教），第十种增长「判据自审」；999 定义成千分制且**真值侧必须由人类接入**，做成四开关契约 | PP-011 四重指导台（自撰登记即生效）、`skills/expert-panel/SKILL.md`、`docs/突破999_四重指导.md`、`scripts/maturity_999.py` |

| G-29 | 「让专家指导而不是提问，直接让他们指导你去设计」 | v3.0.0 把四类视角归约成四问去**审**判据，那是指导的准备而非指导本身；连续多轮机製轮没回到设计产物 | 四问**翻转**为四条祈使指令，经「指令→参数→重跑→三门→产物→卡片」直接改设计；四问降级为停相验收覆核 | PP-012 专家指令指导台、`docs/專家設計指導書.md`、`templates/Design-Directive-Card.md`、引擎第十一种增长、v3.1.0 全量重跑产物 |

| G-30 | 「升级突破 1D 2D 3D 4D 融合互证引擎，检验与创造升维、推理共生、复刻9999、360度认知投影互证、饱满立体模型构建；具体需要多少引擎你来决定，先搜用已有的，再创造没有的」 | 已有引擎都是单维自证，跨维无互证边；「顶级」只堆身份/工具，没有把检验结果反哺为创造；千分制未适配万分级目标 | 先搜（市场未命中如实记录）→ 项目内路径 A 复用 4 / 路径 B 新建 3 = **7 引擎相位对齐互证**；Cauchy 经典定理 + 360 Fibonacci 球面方向；E5 失败反哺 E6 新指令 D-01′；饱满度构建；万分制 9999 | `docs/引擎矩陣.md`、`scripts/fusion_matrix.py`、`scripts/cognitive_projection.py`、`scripts/maturity_9999.py`、PP-013、引擎第十二种增长、自转挂接 |

| G-31 | 「继续创新设计穹顶视角全面全球视角设计并推进项目。可以借助 ai 的复刻创作能力，同时你来把控创作复刻的还原和创造平衡」 | 此前 360 只是绕 z 轴赤道环，缺天顶/半球/全球面相位；AI 创作能力未纳入互证链，容易让生成图悄悄改结构或镜像 | **双轨**：几何真源图承担九项强保留锚点（零 AI 漂移），图生图 Prompt 只开放八项弱保留自由度；平衡门用 Sobel 结构相关 + 水平镜像版相关做可证伪核验，镜像版更高即判手性漂移 | `docs/穹頂全球視角設計.md`、`scripts/dome_global_view.py`、`scripts/creation_balance_gate.py`、PP-014、引擎第十三种增长、E7 球面相位扩展 |

| G-34 | 「自在烧壶现在我们一点点来配合突破，先从你的三视图来」 | 上一版用菩提母版三栏横排当尺子，把自在烧壶的「上两下一」也列成偏差 —— **两个器物各守其源**的口径未落盘；且此前缺自在烧壶专属的三视图真源基线 | 本轮**只做第一步**：声明唯一真源 `refs/01-wire.png`，出上两下一版式的适配 100% 线框三视图；建 14 项专属适配门；保留原图抗锯齿灰度；纠正版式判据定义错误；不铺开画册/模型/参数，等用户点下一处 | `docs/自在燒壺_第一步_三視圖真源基線.md`、`scripts/prajna_wireframe_fit.py`、`scripts/prajna_wireframe_gate.py`、`runs/wireframe/prajna_fit_100.json` |
 「概念级产品做好」 | 前几轮全是机制/引擎/相位/双轨，能力很强但散落，**没有收敛成一件可评审可交付的产品**；「概念级」此前只是免责声明，不是交付等级 | 把概念级定义为**完整可评审提案**：身份 + 主视觉 + 画册 + 三视线框 + 材质版本 + 工程分析 + 穹顶全球 + 名義规格表 + 诚实边界 + 验收门；规格全部同源读取不编造，UNSET 逐列；引擎不增，收成产品 | `docs/概念級產品說明書.md`、`scripts/build_concept_product.py`、`scripts/concept_product_gate.py`、PP-015、引擎第十四种增长、平衡门第三对 |

| G-33 | 「03三視與線框 你那个三视图线框本身都不太正确，先把三视图线框先做好。至少他和我那个我发你的那个图能达到适配 100%」 | 连续多轮在提梁八棱壶型上迭代，**换了器物主体却没回用户最早那张母版核对**，导致画册 03 章节级真源漂移（7 类结构偏差）；此前「校正母版」只管手性，没管三视图线框的逐项表达 | 以用户参考图为**唯一真源**，逐像素提取深墨骨架/高通浅经纬线/红几何/白字后重绘；先做参数化全重绘，判无法到 100% 则反哺改用真源提取；建 13 项可证伪适配门，13/13=100%；校验器定义错误修三次但不降阈值 | `docs/三視圖線框適配測量.md`、`scripts/wireframe_skeleton_refit.py`、`scripts/wireframe_fit_gate.py`、`runs/wireframe/fit_100.json`、PP-016、引擎第十五种增长、画册 03 替换 |

| G-35 | 「根据三视图线描矢量图和拓扑线框适量三维图」 | 第一步只有二维真源基线，缺升维通道；「适量」若不自决容易一次铺开一堆渲染图，冲掉「一点点来」的节奏 | 只走第二步：3 张（线描轴测 / 拓扑线框 / 互证收口），SVG 真矢量 + PNG；四台相机共用同一 dna.json 几何；建 14 项升维门；提梁三态侧视判据计入管径（定义修正，几何与阈值未动） | `docs/自在燒壺_第二步_三視升維適量三維圖.md`、`scripts/prajna_3d_views.py`、`scripts/prajna_step02_gate.py`、`model/step02/` 三套 SVG+PNG |

| G-36 | 「先审核对照，迭代你画的矢量图，目前壶嘴部分要认真对待，这一点上需要形成一个矢量图制作的全流程步骤，每一步都要审核通过，进行下一个核心区的制作」 | 第二步矢量图**壶嘴仍是椭圆管**（无楔形、无 V 汇聚、非斜切口、侧视未消失），且此前没有「逐步审核→放行下一核心区」的流程，容易一次铺开或靠目测迭代 | 建立通用六步 SOP（S0 真源分区→S1 审核对照→S2 真源测量→S3 单变量重绘→S4 区专属 12 项门→S5 回灌复跑十门→S6 门控放行）；本轮只做 Z1 壶嘴，6/6 步、12/12 门全过后才放行 Z2，Z2 仅完成 S1 对照不铺开 | `docs/矢量圖製作全流程.md`、`skills/vector-sop/SKILL.md`、`docs/自在燒壺_第三步_壺嘴核心區審核對照.md`、`scripts/vector_sop_gate.py`、`runs/vector_sop/state.json` |

| G-37 | 「还壶嘴除了看壶口出，还有看壶嘴与壶体的交界处，还有就是壶嘴整体的拓扑走向」 | 第三步 Z1 审核面**只覆盖口部与楔体形态**，交界处仍是「从 x=60 直接长出独立楔体」、整体拓扑走向与壶身网格断开；流程里也没有「区内再分审核面」的概念，容易只盯一处就放行 | 按 SOP 重开 Z1 的 S1→S5：切 A1 口部 / A2 交界处 / A3 整体拓扑走向三个审核面，各自独立测量与判据；偏差 6→9 条、门 12→21 项；主经线改为贯穿壶身棱面→根部环→断面→口环，补 8 条交界弯折示意线与口面内网格；两次修正（侧视测量对象定义错误、断面幂次几何反哺）如实记录 | `scripts/z1_aspects_measure.py`、`runs/vector_sop/z1_aspects_measurement.json`、`scripts/vector_sop_gate.py`、`docs/矢量圖製作全流程.md` §二补、`docs/自在燒壺_第三步_壺嘴核心區審核對照.md` 深化章、`skills/vector-sop/SKILL.md` |

| G-38 | 「审核整合壶嘴和其他部件正对于壶体的比例关系，要统一，特别是应用360度还有1234维度来进行比对分析」 | 区级 aspect 全过≠全图比例统一；三个形态比例系数（肩收 0.10 / 盖顶 0.82 / 藤编压扁 0.25）散在几何脚本里，唯一参数源声明在**比例层**不成立；缺跨区整合审核与四维+360度比对 | 建立 (B,H0) 统一基准与 18 项 1D 签名；AST 全扫查出并登记三系数进 dna.json、脚本改读、三图重出；跑 2D 三视 / 3D 360 球面 Cauchy 自证 / 4D 零漂移 / 6 边闭环；10/10 门全过；两处判据定义错误（量纲、Fibonacci 索引顺序）如实修正 | `docs/自在燒壺_第四步_比例關系統一審核.md`、`docs/矢量圖製作全流程.md` §二补二、`scripts/proportion_unity_check.py`、`scripts/build_proportion_html.py`、`runs/proportion/`、`skills/vector-sop/SKILL.md` |

| G-39 | 「继续」（约定进入 Z2 提梁核心区） | 上一版把 3D 网格的 `grip_rings=8`（Nyquist 采样限制）**误用到矢量线描层**，藤编只剩 8 圈、覆盖 0.30 弧段；挂耳是圆环、无柱脚、侧视未重合、俯视无卷曲；且 Z2 未继承「从 S1 重新起步」的区级流程 | 重开 Z2 的 S0→S5：切 B1/B2/B3 三审核面并真源放大测量；登记 5 个 `vector_*` 表现层键与分工说明（非器物尺寸）；只改 `handle_lines`/`lug_lines`，Z1 冻结；侧视挂耳几何层修正（2 环→1 环）后 13/13 门、6/6 步，放行 Z3 | `docs/自在燒壺_第五步_提梁核心區審核對照.md`、`scripts/z2_aspects_measure.py`、`scripts/z2_zone_gate.py`、`runs/vector_sop/z2_state.json`、`docs/矢量圖製作全流程.md` §二补三、`skills/vector-sop/SKILL.md` |

| G-40 | 「三维认知壶嘴的形制，然后映射到交界处的形状是环形，壶嘴是圆形。所以拓扑图画出来是有迹可循的三维认知，二维不同角度看上去虽不一样，但都是三维的不同角度的投影。都是三维的一个投影面」 | R36 从单张二维投影把三维形制定性成**楔形四棱台**（圆锥台与棱台单视外轮廓同为两条收敛斜线，不可区分）；三个版本都在这个误判上叠细节；参数 `hy/hh ≈ hy·cos(仰角)` 本就是圆形断面的两个读数，属参数层 ↔ 三维认知层静默矛盾 | 按 SOP 重开 Z1：C1 环形根部 / C2 圆形断面 / C3 三视同源三审核面测量；`spout_points` 改真圆断面扫掠、领圈外环→根部环→断面圆环→斜切椭圆口 24 经线贯穿；二维对照由拟合门槛改记录项（**总判据数上升、不降阈值**），新增 8 项三维认知门；文字层标注同步 | `docs/自在燒壺_第六步_三維認知壺嘴形制.md`、`scripts/z1_3d_cognition_measure.py`、`scripts/z1_3d_cognition_gate.py`、`runs/vector_sop/z1_3d_cognition_state.json`、`docs/矢量圖製作全流程.md` §二补四、`skills/vector-sop/SKILL.md` |

| G-41 | 「你看看正视图，壶嘴的位置在哪里你的位置偏下另外偏小」（附正/侧/俯三视图高清线稿） | 我方嘴是「断面细、轴向长、口部冲出盖沿」的斜管：根部跨度 0.2199 vs 真源 0.3325（偏小），凸出 0.3239 vs 0.1646（细长，轴测里被 +X 垂直偏移拖低＝偏下观感），口部中心 1.0029 vs 0.8508；`spout_elev_deg=32` 把上缘角误当轴倾角 | 同一像素口径量真源与成图 → 由真源反哺 10 个 dna 已有键（轴倾角 46°、根部中心 0.6427·H0、跨度 0.3325·H0、轴长 27、偏置 2）；**形制不变**；交付前两次自查：根部环精化为与棱面共面竖直、r0 二次校准 26→18；4 处判据定义修正（阈值/数量不变）+ 门间循环依赖解除；位置尺度门 8/8 | `docs/自在燒壺_第七步_壺嘴位置與尺度校準.md`、`scripts/z1_position_measure.py`、`scripts/z1_position_gate.py`、`runs/vector_sop/z1_position_state.json`、`docs/矢量圖製作全流程.md` §二补五、`skills/vector-sop/SKILL.md` |

| G-42 | 「壶嘴接触壶体的面应该是椭圆，正视图可以确定椭圆的长，俯视图可以确定椭圆的宽。同样结合正视图和俯视图能够定接触面椭圆的位置」 | step-07 把根部环做成**竖直圆**（Y/Z 半轴都 18），两半轴共用一个半径；未用两个投影面反解三维自由度 | 三审核面真源测量：正视根部弧 127px→Z 半轴 17.953（长）、俯视接触面 108px→Y 半轴 13.333（宽）、两视合定中心 (60,0,69.408)；`spout_points` 改 `ry(t)/rn(t)` 双半轴椭圆、沿轴渐变回圆断面，领圈/拓扑线束同步；认知门 N1/N2/N3 与位置门 P7 定义修正（含 N2 二次测量对象修正、numpy bool 修复）；椭圆门 8/8 | `docs/自在燒壺_第八步_橢圓接觸面兩視合定.md`、`scripts/z1_ellipse_measure.py`、`scripts/z1_ellipse_gate.py`、`runs/vector_sop/z1_ellipse_state.json`、`docs/矢量圖製作全流程.md` §二补六、`skills/vector-sop/SKILL.md` |

| G-43 | 「先把壶身的结构确定」 | 此前 Z3 从未独立审核：肩段高度只有 11.1%（真源 24.4%）、肩部收窄只 10%（真源 48.3%）、`corner_round`/`corner_steps` 在 `chamfer_outline` 中**声明却从未使用**（硬折角冒充顶点圆角，R27 家族复现）；此前只在 Z1/Z2 上叠细节 | 按 SOP **只确定结构、不重绘**：S0 真源声明分区、S1 八条带 measure 的偏差清单、S2 三审核面测量（俯视定平面轮廓/正视定高度分层/三视同源与分件锚点）、结构确定门 8/8；四次测量对象定义修正；`state.json` 增 `zone_states.Z3`、S3 pending | `docs/自在燒壺_第九步_壺身結構確定.md`、`scripts/z3_body_measure.py`、`scripts/z3_structure_gate.py`、`runs/vector_sop/z3_structure_state.json`、`docs/矢量圖製作全流程.md` §二补七、`skills/vector-sop/SKILL.md` |

| G-44 | 「继续」（第九步结构确定后的 S3） | Z3 壶身从未重绘：肩段仅 11.1%·H、肩部几乎没收、顶点圆角声明未使用；上一轮只交出结构判定 | S3 单变量重绘：5 个已有键 + 1 假设键由真源反哺（shoulder_z 81.64 / taper 0.4825 / chamfer 19.87 / corner_round 12.0 / lid_seat_r 37.35 / bulge 0.012）；`chamfer_outline` 首次真正使用 r 与 n_corner（72→104 点、FACE_IDX）、肩段 base→target 独立斜棱面插值；交付前两次自查（圆角二次校准、首版占位残留越界）；Z3 区门 12/12，next_zone=Z4；4 处判据定义修正与门间无环修复 | `docs/自在燒壺_第十步_壺身單變量重繪.md`、`scripts/z3_zone_gate.py`、`runs/vector_sop/z3_zone_state.json`、`docs/矢量圖製作全流程.md` §二补八、`skills/vector-sop/SKILL.md` |

| G-45 | 「继续」（第十步放行 Z4 后） | Z4 盖座/珠钮从未独立审核：只有 2 个环、珠钮是半球贴片、缺盖座内圈与侧视双孔、盖板无薄双线；且 `lid_seat_r` 曾被 Z3 的 V7 跨区改动而未声明 | 按 SOP 从 **S1 重新起步、不继承 Z3 通过状态**：S1 八条带 measure 偏差、S2 三审核面（俯视径向直方图示定四环 / 正视定盖板厚与整球 / 侧视双孔与三视同源）、S3 只改 Z4（5 已有键 + 4 结构键、CIRCLES 4 环、KNOB 整球、VENT_HOLES YZ 环）、交付前看图自查 2 处、Z4 区门 12/12、next_zone=Z5；跨区反哺历史承接 | `docs/自在燒壺_第十一步_蓋座珠鈕核心區.md`、`scripts/z4_lid_measure.py`、`scripts/z4_zone_gate.py`、`runs/vector_sop/z4_zone_state.json`、`docs/矢量圖製作全流程.md` §二补九、`skills/vector-sop/SKILL.md` |

| G-46 | 「继续」（Z4 后的 Z5 铭牌核心区） | 真源是**胶囊形竖长铭牌 + 六字般若自在烧壶**，我方是个空矩形框，且侧视/俯视也画出来（与贴 −Y 腹面的三维认知矛盾）；分区表旧写「椭圆铭牌」也是文字层残留 | S1 八条带 measure 偏差、S2 三审核面测量（胶囊端收窄 7.17px、中心 x=−32.772/z=44.787、字距谷点 7.43mm）；S3 单变量重绘 3 已有键 + 3 Z5 结构键，胶囊轮廓（上下半圆各 14 点）+ 六字竖排 + side/top 消失分支；交付前两次自查（字号 0.88→1.02、mesh 竖线裁剪）；Z5 区门 12/12，next_zone=Z6；3 处判据定义修正 + R45 交接链延续 | `docs/自在燒壺_第十二步_銘牌核心區.md`、`scripts/z5_plaque_measure.py`、`scripts/z5_zone_gate.py`、`runs/vector_sop/z5_zone_state.json`、`docs/矢量圖製作全流程.md` §二补九、`skills/vector-sop/SKILL.md` |

| G-47 | 「可以，继续复刻，推进」（Z6 版式与三视标注，最后一区） | 真源是**上两下一、下排俯视居中**（中心 = 上排两视中点），03 板把 ISO 与俯视并列成 2×2、下排中心偏 350px；且无格框/中心虚线/留白尺寸线/真源标签，标签带英文副名 | S1 八条带 measure 偏差、S2 三审核面测量（布局/中心虚线周期/尺寸线浅灰阈值）；S3 **版式层单变量**：俯视居中、去格框、真源三栏标签、center_dashes、dimension_lines、tail 右下、ISO 标签避让；三次看图自查；Z6 区门 12/12，分区链收口 `next_zone=INTEGRATION`；4 处判据定义修正；**dna 与几何函数一项未动** | `docs/自在燒壺_第十三步_版式與三視標註.md`、`scripts/z6_layout_measure.py`、`scripts/z6_zone_gate.py`、`runs/vector_sop/z6_zone_state.json`、`docs/矢量圖製作全流程.md` §二补十、`skills/vector-sop/SKILL.md` |

| G-48 | 「手把只参考正视图，其他两幅视图不对；然后再去参考实物设计的图」 | step-05 的 Z2 用三态同源由正视图本体 proj 推侧/俯视细节：侧视误画 32 圈叠环 + 挂耳圆环（把圆座误认成挂耳半圆），俯视是直线横带 + 中心一小段藤编 + 小圆环挂耳且压住珠钮圆；复刻参考面不全 | 整合审核定向复门（不扩张分区）：S2 三审核面 H1/H2 线描真源像素测量 + H3 四张实物设计图形制交叉验证；S3 新增 13 个 `vector_*` 视图专属表现层键，`handle_side_overlay`（竖杆+圆盘+圆座）、`handle_top_overlay`（弧带+38圈+涡卷），`lug_lines(side)` 返回空；交付前二次校准（覆盖 0.884、带上移 10.84mm、半高 7.75mm）；整合审核门 12/12；Z2-6/Z2-9 按 R45 交接链更新，判据数/阈值未变；**HANDLE 本体、正视/ISO、其余区参数一项未动** | `docs/自在燒壺_第十四步_手把側俯視復門.md`、`scripts/z2_handle_review_measure.py`、`scripts/integration_handle_gate.py`、`runs/integration/integration_handle_state.json`、`docs/矢量圖製作全流程.md` §二补十一、`skills/vector-sop/SKILL.md` |

| G-49 | 「自在烧壶继续推进升级」（承接上一轮预告，优先 TASK-087） | step-10 派单的「口径统一后 Z1 凸出残差 0.0337」一直挂起；深查发现**两份 AI 真源自己就不一致**（step-07 新三视图 0.1643 vs refs/01-wire 0.1957，差 0.0314），当前几何 0.1983 几乎贴合第一份、对不上用户最近点名的第二份；缺的不是几何修正而是**参考面仲裁规则** | 三审核面 J1 双真源仲裁（最近点名者优先、其余降历史旁证、不取平均）/ J2 统一概念口径残差 / J3 单变量灵敏度；数值求解 spout_len 27→21.1325 使凸出回 0.1643；交付前 Z1-2 复合量反噬（轴倾角 46.6→40.87 判红）→ 补最小联合变量组第 2 项 tip_z_bias 2→4.5314，轴倾角回 46.0 且凸出不变（两变量解耦）；复门 12/12；I-5 按 R45 交接链更新、判据数/阈值未放宽；引擎第十六种增长「真源仲裁与复合量反噬检测」、引擎数仍 7 | `docs/自在燒壺_第十五步_Z1殘差復門與真源仲裁.md`、`scripts/z1_residual_measure.py`、`scripts/integration_z1_residual_gate.py`、`runs/integration/integration_z1_residual_state.json`、`docs/矢量圖製作全流程.md` §二补十二、`agent/self-improvement/engine.md` §4.2l、`skills/vector-sop/SKILL.md` |

| G-50 | 「该手把升级」（承接 step-14 侧/俯视复门后定向升级正视/ISO） | step-05 的藤编覆盖 0.439 来自**历史真源 refs/01-wire**，与有效真源（最近点名线描三视图 0.7975）差 0.3585；我方仍 0.44 跨 / 32 圈 / 全长等径细杆，与四张实物图「粗藤管 + 两端细黑杆 + 密环覆盖约 0.8 跨」不符 | **R49 仲裁规则首次在新任务生效**：有效真源 0.7975、history 降旁证、四张实物图 0.796~0.889 独立佐证；S3 只改 5 项 `vector_*` 表现层（覆盖 0.1013/0.8988、48 圈、三段管径开关与说明），`handle_rise=86` 与 SDF 网格共享故冻结；两次看图自查修拱顶出格（上排 oy 390、几何 off+20）；升级门 12/12；Z2-3 truth 换有效真源、Z2-2 量级窗口平移（宽 20 不变）、I-4/I-5/L-4 增 `handed_over_to_step16` 仍逐项比对，判据数/阈值未放宽 | `docs/自在燒壺_第十六步_手把升級.md`、`scripts/z2_handle_upgrade_measure.py`、`scripts/integration_handle_upgrade_gate.py`、`runs/integration/integration_handle_upgrade_state.json`、`runs/integration/handle_upgrade/手把升級_改前改後對照.png`、`docs/矢量圖製作全流程.md` §二补十三、`skills/vector-sop/SKILL.md` |

| G-51 | 「手把和壶耳朵参考这个，壶身也参考这个，长宽以俯视图为准，高没问题」+「壶嘴也要参考，你画的要升级」 | 有效真源整体更换为两张『拱門方形鑄鐵壺三視圖』后，历史轮期望值不能沿用又不能改松；我方仍是旧真源的 0.7975/48/弧带、侧视 4 条、壶嘴 0.1643、正方平面 | **R49 仲裁 + R45 交接链**：13 项历史断言按阶段快照平移（判据数/阈值未放宽，覆盖 0.02、窗口宽 20 不变）；S2 五审核面测俯视 408×419 → half_d=61.6176、正视覆盖 0.7161/34 环、凸出 0.221；S3 升级平面尺度/手把正视俯视/侧视 33 条粗藤管+U环+叶形耳+圆口/壶嘴最小联合变量组 L=30.9272+bias=3.3178，**12 项高度键全冻结**；复合量反噬抓出铭牌贴面脱开 1.1676mm → 按 half_d 派生修几何层；**新真源楔形方口与 R40 圆断面形制冲突显式登记、派单 TASK-093 待点名**；新门 12/12 | `docs/自在燒壺_第十七步_新真源全面升級.md`、`scripts/step17_new_truth_measure.py`、`scripts/integration_step17_upgrade_gate.py`、`runs/integration/integration_step17_upgrade_state.json`、`runs/integration/new_truth/新真源升級_改前改後對照.png`、`docs/矢量圖製作全流程.md` §二补十四、`skills/vector-sop/SKILL.md` |

| G-52 | 「你是一位资深 Rhino 工业设计师…先给路线图，再一步步带我做；遇到描述不清先反问，不要自行假设」→「推进」 | 模板全是占位符；且 TASK-093 壶嘴形制冲突未裁决 | 先给 P0→P9 路线图并反口 3 组；用户「推进」后不再反问，但用三条落实不假设：**参数取 dna.json 标概念推定**、**形制 A/B 双分支不裁决**、**命令/菜单版本差异标需试错验证不编造**；曲线阶数在允许集合内取 5 阶 6 点并明示可切；产出 10 阶段完整手册（每步英文命令+中文菜单+数值+检查点+排错），HTML 单文件零外链 | `rhino_guide.html`、`docs/Rhino_工業級茶壺建模指導.md`、`scripts/build_rhino_guide.py` |

| G-53 | 「继续」（承接 step-18 承诺：展开 P2 开孔 + P3 Sweep2/BlendSrf 逐命令实操） | 手册只有命令清单，缺可照做的操作序列与实测坐标；且 TASK-093 形制未裁决 | 把 P2/P3 升级为逐命令序列：全部坐标由 `SPOUT` 几何实测导出并标概念推定（8 断面 t 序列、两轨 z_top/z_bot 实测表、凸出 0.221）；A/B 双分支逐项对照不裁决；16 处需试错验证；显式排除 P4 三项 Sweep2 选项串用；分列末端断面 r=8 与斜切椭圆口 8/5；B 分支角点 Rebuild 例外登记；HTML 单文件零外链 + 12/12 门 | `rhino_p2p3.html`、`docs/Rhino_P2P3_實操口徑.md`、`scripts/build_rhino_p2p3_guide.py`、`scripts/rhino_p2p3_gate.py` |

| G-54 | 「继续」（承接 step-19 承诺：展开 P4 壶把 + P5 壶盖/钮/气孔） | 模板第 5 条三项 Sweep2 选项尚未正式落地；嵌入式/覆盖式未点名 | 把 P4/P5 升级为逐命令序列：全部数值由 dna/几何实测导出并标概念推定（提梁 64 点、四环、珠钮整球、气孔）；**模板第 5 条三项选项在 P4 正式落地**，与 step-19 的 P3 显式排除形成闭环；嵌入式/覆盖式给两条并列做法不裁决；16 处需试错验证；补两处防混淆（珠钮 Revolve 合法、线描34环/网格8圈分工）；HTML 单文件零外链 + 12/12 门一次过 | `rhino_p4p5.html`、`docs/Rhino_P4P5_實操口徑.md`、`scripts/build_rhino_p4p5_guide.py`、`scripts/rhino_p4p5_gate.py` |
| G-55 | 「设计本身」（在「进行设计了吗 → 没有」之后） | 连续 3 轮是指导/展示，无新设计产物；且 A/B 形制未裁决 | 不写手册，回到几何产物：实测反算抓出两处过期文字层（38.1→60.49、0.714→0.600）并校正到实测、判据阈值不动；真出三窗口共用几何源的壶嘴设计细部图；落盘 1175 行可导入点列 + Rhino PythonScript 导入脚本（A/B 并列）；12/12 门 | `design/design_truth.json`、`design/04_壺嘴設計細部圖.svg/.png`、`design/curve_points.csv`、`design/rhino_import.py`、`scripts/design_step21_gate.py` |
| G-56 | 「突破，完美设计」 | 前几轮还有假冲突挂着：0.221 vs 0.600 被当成『圆形断面互斥 → 需裁决 TASK-093』 | 先查量纲：三个 0.221 两个独立来源一个抄写，我方 0.600 是本体半轴比 → 非同一量，假冲突撤销；真建 B 楔形分支（ry1=2.9466 / rn1=8.25 数值求解）精确达 0.221，A 圆断面保持 0.600，同安装参数可切换；真出四窗口对照板 + 收敛律曲线 + B 点列；文字层统一校正、判据阈值不动；14/14 门 | `design/perfect_design.json`、`design/05_完美設計_雙形制對照板.svg/.png`、`scripts/design_step22.py`、`scripts/perfect_design_gate.py` |
| G-57 | 「优秀可以同步，差的要继续迭代」 | 自评 R56 三条差项：自审盲区 B−、工程落地 C+、自产自销水分 | 优秀项不回滚；差项逐条落地：量纲/语义登记机检（0.221 三种量纲 collision、41 文件全标注）、B 分支点列→watertight 三格式网格（V32/E90/F60/χ2）、独立路径复算逐位吻合、真出 7 窗口成果板；交付前 3 次自查含门 I-9 判据收紧 | `scripts/dimension_registry.py`、`scripts/spout_form_B_mesh.py`、`scripts/build_step23_board.py`、`scripts/step23_gate.py` |
| G-58 | 「先只管回旋体，去仓库看看相关回旋体」→「GitHub 里面有回旋体相关项目你看看」→「好」 | 仓库内回转体资产盘点（spec / 案例 / 通道 / 产物 / 判据）；GitHub 检索命中 suyuan-cad 等 6 个项目并精读其 axis / contour / stub_engine / revwire 实现 | 采纳 A 方案：借 5% 对称闸门口径但独立实现，circle_profile 重建真圆断面、rotational_applicability 三判据、反算门 23/23→26/26、技能文字层对齐、真出对照板、12/12 重建门；引擎/技能不膨胀 | `scripts/asset_to_mesh_pipeline.py`、`scripts/reverse_projection_check.py`、`scripts/rotational_rebuild_gate.py`、`scripts/build_rotational_board.py` |
| G-59 | 「你去拿两个实验来做，做一个球体，完整360视角和1234D映射关系，再拿已知的正方体，做同样的探究，深化你的技能」 | 极性两端：球（连续 O(3)）vs 正方体（离散 24 阶），外接同宽 120 | 同套 7 引擎相位对齐：360 球面方向 + 360° 赤道环 + 1D/2D/3D/4D 分层映射；发现三视包围盒与 1D S/V 同名异物、换等周商/投影面积/360 起伏/面积场极差比才分开；反哺投影不变量三元组写进 projection-visibility；14/14 门、7/7 互证边、真出对照板与单文件 HTML；引擎/技能/增长形态不膨胀 | `scripts/two_body_experiments.py`、`scripts/two_body_gate.py`、`scripts/build_two_body_board.py`、`scripts/build_two_body_html.py` |
| G-60 | 「或者你把一直的无碍壶，还有水洗拿去分析」/「或者你把已知的无碍壶，还有水洗拿去分析」 | 已知真实案例：菩提無礙壺（唯一结构真源 / spout_handle）、舍利子空相水洗（起点案例 / rotational） | 把 step-25 三元组 + 360 + 1234D 原样套到真实案例；发现轴向回转性 ≠ 球面各向同性（水洗 ②0.004603 但 ③1.2797 / IQ 0.8077）；回转闸门 True/False 分开两案例；2D 真源 front/side 1.2705 vs 3D 代理等宽 → 代理不得冒充真源重建；登记 A=120.0mm vs B=120、元素表 200/250 vs spec 120/108、wire6 内容矛盾；14/14 门、8/8 边、真出对照板与单文件 HTML；只读不改真源，引擎/技能/增长形态不膨胀 | `scripts/case_dual_analysis.py`、`scripts/case_dual_gate.py`、`scripts/build_case_dual_board.py`、`scripts/build_case_dual_html.py` |
| G-61 | 「我觉得你可以采用圆就是线的极致状态下的视觉效果而已 · 你深刻理解一下」 | 认知层，不是增量任务 | 按「而已」做减法：不出图、不新增门/引擎/技能、不改几何阈值；把圆归一的线谱系收敛态，用等角 n 段线实证 1−cos(π/n)（n=4→0.292893、n=32→0.004604 与既有实测逐位吻合）；消解四个自造二分；写进 projection-visibility §认知归一；只读注脚 runs/line_limit_cognition.json | `scripts/line_limit_cognition.py`、`skills/projection-visibility/SKILL.md` |
| G-62 | 「用起来」 | 承接 G-61 认知归一 | 把圆=线取极限落到产物：纯线段设计板（309 条 line、0 个 circle/ellipse）、8 档 n 谱系与 214 行可导入点列、三案例线密度坐标（16/32/24 读 dna）、同一几何双密度呈现、Z1 收敛比差距改述为线密度读数（非数值闭合）、五项机检、14/14 门；不新增引擎/技能/增长形态，不改参数/阈值/真源 | `scripts/line_density_design.py`、`scripts/build_line_density_board.py`、`scripts/line_density_gate.py`、`scripts/build_line_density_html.py` |
| G-63 | 「去升级已有项目」 | 承接 G-62 用起来 | 把线分布律装回四个已归档案例：各新增 line_profile（线档案 + 纯线段视图，零圆原语）；案例清单只追加章节原表格一字不动；四案例 n=16/32/6/24；头条发现六棱「2a vs √3a 不等宽」= 1−√3/2 = 0.133975 命中 n=6 谱系；三条矛盾只登记不擅修；16/16 门；不新增引擎/技能/增长形态、不改参数阈值 | `scripts/project_upgrade.py`、`scripts/project_upgrade_gate.py`、`scripts/build_project_upgrade_html.py` |
| G-64 | 「升级后的水洗3D可旋转HTML」 | 承接 G-63 已有项目升级 | 把升级口径做成可交互单文件：mesh.obj 只读导出 512 顶点/1024 面/16 环/32 等角线段；Canvas 手写旋转+正交投影+深度排序、零 3D 库零外链零圆原语；拖拽/触摸/缩放/自动旋转/三模式/n 滑块 6~48；vm 无头真跑 yaw 28→83、滑块 n=6·0.133975、14/14 门；修两处几何层错误（Z 轴写反、腹段经线断口）与门/验证器 4 处定义错；n 滑块为显示重采样不改网格 | `scripts/build_washer_3d.py`、`scripts/washer_3d_runtime.js`、`scripts/washer_3d_gate.py` |
| G-65 | 「水洗应该是这样的形制」+ 4 张真源图 | R49 真源仲裁 / 形制层授权 | 4 图为有效真源、旧 spec 降历史旁证；判定水洗为双锥菱形回转体（口小→赤道腰线→下锥→矮圈足），旧 spec 近直壁长筒属形制错；图像实算口/腰 0.6279、足/腰 0.5393、赤道 0.523H、俯视 4 环比、放射网 11.04°；只换 8 断面重建 1024 面网格、复用通用通道；3D 可旋转 HTML 切新形制；名義 350/250/200 冲突只登记不取平均；16/16 门；引擎/技能/增长形态/n=32 坐标全不动 | `scripts/washer_form_truth.py`、`scripts/build_washer_form_board.py`、`scripts/washer_form_gate.py` |
| G-66 | 「根据元认知能力。专家组队去审核所有内容特别是长宽比问题」 | PP-011/PP-012/7 引擎相位/loop.md 元认知闭环 | 7 位专家 = 7 条独立审核路径（祈使令非提问），不新增引擎/技能/增长形态；全仓 624 文件/385 文本/1440 比值声明 → 25 个带 kind+source+measure 的长宽比节点；机检发现 0.0495 同名异物（S_over_V ↔ 弧垂比，step-23 登记未覆盖）只登记派单；两组近值 alias N02/N03、N21/N22；融合互证 4 条结论各被另一专家复现；元认知自评 97/100、挂起 6 项；18/18 门；审核脚本自身 3 类判据错（简繁/写死对象假设/冗余恒真）已结构化登记 | `scripts/expert_panel_audit.py`、`scripts/expert_panel_gate.py`、`scripts/build_expert_audit_board.py` |
| G-67 | 「现在升级你做的水洗了吧」 | step-29 已有项目升级 / step-17 只在安装层·表现层升级 / loop.md 三问自检 / G-66 派单 | 把 R66-F1 量纲标签推广派单落到 step-31 水洗产物：25 个长宽比数值各带 kind+source+field+measure（10 类量纲定义/7 类命中）；机检 collision=0、alias=2、near_alias=2（11.04°/11.25° 差 1.87%、0.004604/0.004815 差 4.38%），明确值近≠同一量；新增升级版 3D 页附可查量纲面板、原页一字未改；7 份旧档 hash 逐字节冻结；派单由挂起 6 项降至 5 项；18/18 门；审核自查 4 处判据修正 | `scripts/washer_upgrade.py`、`scripts/build_washer_upgraded_3d.py`、`scripts/washer_upgrade_gate.py` |
| G-68 | 「长高比也不对，深入思考后升级」（附轴测线框 + 陶瓷渲染实物） | R49 真源仲裁 / step-14 实物图纪律 / R19 文字↔几何 / R55 量纲错配 / loop.md 三问自检 | 真量三读数：A 轴测 0.5664、B 渲染 0.6494、C 有效正投影 0.6049；旧几何 0.7143 沿用名义标注 → 偏高 18.09%；根因是 step-31 三个形制比按像素、整体 H 却用标注，冲突只登记未落几何层；v2 spec 显式分层 nominal_scale / geometry_scale，H 250→211.715、z×0.84686、r 未动；新 1024 面网格与 v2 3D 可旋转（长高比对照/旧版切换）、8 节点四类口径台账；20/20 门；审核自查 4 类判据定义修正 | `scripts/washer_ratio_measure.py`、`scripts/washer_ratio_upgrade.py`、`scripts/build_washer_3d_v2.py`、`scripts/washer_ratio_gate.py` |
| G-69 | 「吃一堑长一智。学即行」 | R68 落实链断裂 / R63 判据对象假设 / R55 量纲纪律 / loop.md 三问自检 | 把 R68 一堑抽象成可机检规则：悬置声明须带 disposition（生效层 + 明确不生效层）并绑定产物字段与门项；区分 1336 次叙述回响与 87 个权威声明位点；当场查出并修掉 measurements.honesty 仍写旧读数 0.567/0.780 的活断裂（改绑字段名不硬编码）；反事实 3 变体全判红、实际版判绿；20/20 门；挂进每轮全门清单与 audit.md 抽检条目；自查 6 处判据定义修正 | `scripts/claim_chain.py`、`scripts/claim_chain_gate.py`、`scripts/build_claim_chain_board.py` |
| G-70 | 「做成三维立体旋转发我」（4 张新真源图） | R49 真源仲裁 / step-14 实物图纪律 / step-35 落实链 / R27 圆=线取极限 / R63 判据对象定义 / loop.md 三问自检 | 墨线三视为有效正投影：H/D 0.92、口/腹 0.5812、足/腹 0.4910、赤道自底 0.5087、俯视三环 1/0.6837/0.5744 无放射、线框 14 纬×17 经、外凸鼓腹曲线非双锥；D=120/H=110.4 概念口径 896 顶点/1792 面/28 环/32 段；零圆原语零外链；10 节点台账 + disposition 三条；无头真跑全绿、18/18 门、双锥反事实判红；归属不裁决，旧档一字未改 | `scripts/build_vessel_3d.py`、`scripts/vessel_3d_runtime.js`、`scripts/vessel_3d_gate.py` |
| G-71 | 「去创造一下吧，复刻一个类似的甚至更好」（附 718KB 离线版莲花 HTML） | R49 真源仲裁 / step-35 落实链 / R27 圆=线取极限 / R63 判据对象定义 / loop.md 三问自检 / PP-014 双轨 | 复刻 8 参数范围预设、5 配色、3 模式、九宫格 3×3、折叠面板与 HUD；升级为零 3D 库零外链零圆原语的 21KB 单文件、n 谱系 6–48、莲子点选、实时相位读数、落实链面板；几何单一真源 buildGeometry（3156 线段 / 2688 面 / 38 瓣 / 9 莲子 / 32 段）；Python 独立投影四相位第二路径；20/20 门 + 两组反事实判红；归属不裁决，旧档未动 | `scripts/lotus_geometry.js`、`scripts/build_lotus_3d.py`、`scripts/lotus_3d_runtime.js`、`scripts/lotus_3d_gate.py` |
| G-72 | 「你根据你的智慧和能力去创造性复刻」 | R49 真源仲裁 / step-35 落实链 / R27 圆=线取极限 / step-25 1234D 两实验 / step-32 量纲台账 / 用户首条三维认知优先 / R63 判据对象定义 | 复刻形制（3156 线段 / 2688 面 / 38 瓣 / 9 莲子），创造认知组织：三视同源窗（正侧差比 0.007186、top/front 2.6217）、1234D 实时读数（1D 8.638508、3D 起伏 0.032115、4D 不变量零漂移）、九莲子 360° 九相位锚点联动 yaw、n 进入生成律、5 节点量纲台账；三计算路径互证；22/22 门、8 组反事实全判红；归属不裁决，旧档未动 | `scripts/lotus_4d_geometry.js`、`scripts/build_lotus_4d.py`、`scripts/lotus_4d_runtime.js`、`scripts/lotus_4d_counterfactual.js`、`scripts/lotus_4d_gate.py` |