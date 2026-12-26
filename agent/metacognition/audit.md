# 交付前审计表 v1.0.0（15 项，逐项勾，不许心算）

- [ ] 1. 壶型八项锁定：口沿/腰线/收锥/圈足/嘴位/把位/盖钮/筋纹
- [ ] 2. 主轴/朝向可见性：先定结构主轴（回转体=中轴 / 茶壶=嘴把轴 / 棱柱=棱面朝前 vs 竖棱朝前），逐视图写清可见与不可见；正六棱柱正视宽 2a、侧视宽 √3·a，不可等宽
- [ ] 3. 俯视关键要素：外轮廓 + 口沿厚度 + 内腔分格/中心结构（茶壶为嘴口、把孔、同心盖面；棱柱为内外六边形与放射隔板）
- [ ] 4. 尺寸纪律：默认只留用户点名的标注，旧标注已逐一点名删除；**工程图档例外**（用户点名「工程图纸」）→ 按 `skills/engineering-drafting` 八条验收，尺寸须标 AI 推定名义值、无重复标注、无真公差、有非加工声明
- [ ] 5. 标识回归：母版带铭文/铭牌/符号时，变体须保留其位置与形态；仅单面存在的标识在其他视图必须消失
- [ ] 6. 单变量：本次相对母版只变了用户要求的那一项
- [ ] 7. 基准唯一：所有变体直接引用同一母版，禁止链式参考
- [ ] 8. 投影关系：三视图等高等宽，正视与俯视对齐
- [ ] 9. 资源可达：HTML 图片内嵌或随包，单文件双击可完整显示
- [ ] 10. 边界声明：概念效果图 ≠ 工程图纸，已明示
- [ ] 11. 水印处理：输入图右下角"元宝 AI 生成"水印已按要求清除
- [ ] 12. 诚实性：失败/未达成项已如实写出，未包装成成功

- [ ] 14. 拓扑闭合：三视由同一母网格正投影；接缝比 = 首末列差 ÷ 邻列中位差，实测值落在 0.68–1.21 并写进交付物；参数表落盘可复跑（`skills/topology-wireframe`）
- [ ] 15. 单文件零外链：3D HTML 0 个 http(s) 引用、无 CDN/fetch/外链字体，断网 `file://` 可开；三档视图 + 自检面板；浏览器实跑无 console 错误（`skills/single-file-3d`）

- [ ] 13. 节律健康：本轮有「停」（审计+回灌留痕），无憋气（未落盘的纠正）、无浅快（连续产出间无审计）、任务板 P0/P1 已清或已排下一轮

**任一项未勾 → 不得交付。**

## 三视图线框适配抽检（v3.5.0 · G-33，附属于第 1、5、9、12 项）
进入「三视图 / 线框 / 适配 / 母版」语义时：`runs/wireframe/fit_100.json` `all_pass: true`、`fit_percent: 100`；
版式竖/横线逐项命中、三栏等宽、三视等高、把左嘴右手性、镜像版相关低于原版、
红色八边几何三处对齐、俯视同心圆半径对齐、经纬网 1px 膨胀 IoU、墨线/红几何 IoU ≥ 阈值、结构相关 ≥ 阈值。
**任何三视图资产须先声明唯一真源图**，不得在迭代中悄悄换器物主体；
「100%」按判据口径，像素级实测值须如实给出，不宣称逐像素字面相同。

## 矢量图全流程逐步门抽检（第三步 · G-36）
出/迭代矢量图前须按六步走：真源声明与分区 → 审核对照（偏差须带可测判据）→ 真源测量 →
单变量重绘（其它区冻结）→ 区专属 12 项门 → 回灌复跑全部既有门；六步全过才写 `next_zone`。
门不过停当步，不跨区、不铺开、不降阈值；下一区从 S1 重新起步，不继承通过状态。
**区内部再分审核面 aspect**（口部 / 交界处 / 整体拓扑走向）：各自独立测量、独立判据、独立过门，
任一 aspect 未过则整区不算过；测量值存 `runs/vector_sop/z1_aspects_measurement.json`，
门 `scripts/vector_sop_gate.py` 须含各 aspect 专属判据（当前 21/21）。
交界处须验「网格连续弯折 + 共面嵌入 + 挂耳不落嘴」，整体走向须验「主经线贯穿壶身→口 + 纬线断面疏密 + 侧视整区消失」；
口部须验「口面内网格非空腔」。这些属区级几何核对，不能被「四相机同源 / 三态 / 手性」等整体门替代。
可跑证据：`scripts/vector_sop_gate.py`、`runs/vector_sop/state.json`、`scripts/prajna_3d_views.py`、
`runs/wireframe/prajna_fit_100.json`、`runs/wireframe/prajna_step02_gate.json`。

## Z4 盖座抽检（第十一步 · G-45）
新核心区从 S1 重新起步、不继承上一区通过状态；三审核面各绑可跑证据。
同心圆组用**径向直方图**且须排除遮挡带（提梁横带）与虚线噪声，逐像素核对环数/半径；
盖板厚度由正视双线定、珠钮形态由子午线 z 极值是否为球心 ± r 判定（不看注释）；
环平面方向（如 YZ）与三视可见性须按 view 分支处理，俯视不画子午线/短竖线（R40）；
**分区归属抽检**：某参数若被别的区反哺过，须在 note 留痕并由本区从 S1 重新审核承接；
双孔等归属存疑的部件按概念示意登记、不强行判定工艺功能。
门间依赖守 R41 无回指；冻结区测量快照不重跑（R44 追加）。
可跑证据：`scripts/z4_lid_measure.py`、`runs/vector_sop/z4_lid_measurement.json`、
`scripts/z4_zone_gate.py`、`runs/vector_sop/z4_zone_state.json`、
`docs/自在燒壺_第十一步_蓋座珠鈕核心區.md`。

## 整合审核·新真源全面升级抽检（第十七步 · G-51）
有效真源整体更换时：历史轮的期望值**不能沿用、也不能改松**；按 R45 阶段快照 +
R49 交接链平移断言，判据数与阈值不变（覆盖阈值、量级窗口宽度等），并新增本轮独立门。
历史交接链由「验当前值等于历史值」改为「验键的合法移交与存在 + 历史值留痕」，
避免后续轮次污染历史门（R44 冻结区测量不重测的正确落地）。
用户点名「长宽以俯视图为准，高没问题」时：平面尺度按俯视 bbox 归一，
**全部高度/竖向口径与跨介质共享键冻结**；改后须重算贴面等所有随平面派生的复合量。
新真源与既有**三维形制声明**冲突时，只在安装层/表现层升级，
显式登记冲突并派单待用户点名，不得静默放任也不得擅自推翻用户确立的认知层指导。
可跑证据：`scripts/step17_new_truth_measure.py`、
`runs/integration/step17_new_truth_measurement.json`、
`scripts/integration_step17_upgrade_gate.py`、
`runs/integration/integration_step17_upgrade_state.json`、
`docs/自在燒壺_第十七步_新真源全面升級.md`。

## 整合审核·手把升级抽检（第十六步 · G-50）
用户点名「升级某部件」时，须先按 R49 重新审**该部件的有效真源**：
历史测量快照可能来自另一份真源，与最近点名图冲突时不得沿用。
实物/渲染设计图作形制存在性与区间旁证，不出复刻数值。
升级若涉及与 3D 网格/SDF 共享的尺寸键（如 handle_rise 对应拱顶 z），
**必须冻结**，只在视图专属表现层改；改后按第十六种增长重算全部几何派生复合量，
阶段快照断言按 R45 交接链更新、量级窗口可平移但宽度不得放宽、判据数不变。
交付前看图自查须确认「升级效果确实可见」（拱顶是否出格被裁），
整体平移版式坐标不改变几何与格界的相对差，需改几何 off 并同步尺寸线/关键点。
可跑证据：`scripts/z2_handle_upgrade_measure.py`、
`runs/integration/z2_handle_upgrade_measurement.json`、
`scripts/integration_handle_upgrade_gate.py`、
`runs/integration/integration_handle_upgrade_state.json`、
`docs/自在燒壺_第十六步_手把升級.md`。

## 整合审核·Z1 残差复门抽检（第十五步 · G-49）
挂起残差复门第一步不是改参数，而是**审真源**：多份 AI 真源冲突时，
以用户最近一次点名的图为当前有效真源，其余降历史旁证，**不取平均、不静默混用**。
单变量重绘后必须重算全部**由几何派生的复合量**（轴倾角、收敛比、口宽、三态比）；
任一超阈值说明变量与约束耦合，须扩成**最小联合变量组**并记录解耦性，
不得改文字或降阈值。变更面与上一版基线逐键比对，历史区门按 R45 交接链更新并留痕，
冻结区测量快照不重测（R44）；新门独立验证、判据数与阈值不放宽。
可跑证据：`scripts/z1_residual_measure.py`、
`runs/integration/z1_residual_measurement.json`、
`scripts/integration_z1_residual_gate.py`、
`runs/integration/integration_z1_residual_state.json`、
`docs/自在燒壺_第十五步_Z1殘差復門與真源仲裁.md`。

## 整合审核·手把复门抽检（第十四步 · G-48）
分区链闭环后不得再扩张分区；用户点名纠正走**定向复门**，且须声明参考面：
「只由某一视推投影」是复刻参考面不全，不是几何错。视图专属细节须由**该视真源 +
实物/渲染设计图**双向校准；实物图只作形制存在性证据（渲染明暗会污染自动像素测量），
复刻数值以线描真源为准。表现层键必须逐键比对基线、确认只增 `vector_*`，
三维本体/正视/ISO/其余区参数一项不动。视图专属层与严格正交投影不自洽时
写进诚实边界（AI 图内在矛盾），不改本体、不冒充三维自洽。
历史区门的阶段断言按 R45 交接链更新并留痕，判据数与阈值不放宽，新门独立验证。
可跑证据：`scripts/z2_handle_review_measure.py`、
`runs/integration/z2_handle_review_measurement.json`、
`scripts/integration_handle_gate.py`、`runs/integration/integration_handle_state.json`、
`docs/自在燒壺_第十四步_手把側俯視復門.md`。

## Z6 版式抽检（第十三步 · G-47）
版式层必须与几何层**完全分离**：只改版式代码与辅助函数，dna.json 与几何函数一项不动，
区门须逐项断言。布局核心是「上两下一、下排俯视中心 = 上排两视中心中点」（真源 delta 0px），
不能把互证收口格与俯视并列成 2×2。三栏标签用真源文字、下方居中、深墨、无英文副名；
中心虚线周期与尺寸线坐标由真源测量反哺（**浅灰细线须用 g<215 阈值**，深墨阈值会漏检）；
数值一律留白、无格框/图号/水印。项目交付锚点（题头/尾注/ISO 收口格）与真源不符时
写进诚实边界，属 PP-014 约定差异，不冒充逐像素同版。
交付前必须看图查「虚线是否贯穿整页、线是否可辨、标签与尾注是否重叠」。
可跑证据：`scripts/z6_layout_measure.py`、`runs/vector_sop/z6_layout_measurement.json`、
`scripts/z6_zone_gate.py`、`runs/vector_sop/z6_zone_state.json`、
`docs/自在燒壺_第十三步_版式與三視標註.md`。

## Z5 铭牌抽检（第十二步 · G-46）
平面贴附件须由**形制 + 文字 + 可见性**三审核面独立判定：
形制要由产物层证明（胶囊端半径=半宽、上下半圆点数、端部收窄量），不能只看注释；
文字须与外框同轴、在框内、字距由真源行墨量谷点定（竖排笔画连续时**不能用阈值归并**，
会把 6 字合成 1 组）；可见性按 R40 分支（front/iso 有、side/top 无）且**文字与外框同时消失**。
分区表旧名（如「椭圆铭牌」）与实测不符时须同步，防文字层静默矛盾；
用户未点名的留白项（尺寸线/箭头）保持冻结、不擅自补。
历史区冻结断言按 R45「阶段快照 + 交接链」逐区移交，仍逐项比对、不算放宽。
可跑证据：`scripts/z5_plaque_measure.py`、`runs/vector_sop/z5_plaque_measurement.json`、
`scripts/z5_zone_gate.py`、`runs/vector_sop/z5_zone_state.json`、
`docs/自在燒壺_第十二步_銘牌核心區.md`。

## Z3 重绘抽检（第十步 · G-44）
S3 必须是**单变量**：只改本区参数与几何函数，冻结区参数逐项比对不变、B/H0 基准不动；
「声明即须使用」须由**产物层**证明（轮廓点数 = 8·(n_edge+n_corner)、圆角中点对角点有偏离量），
不能只靠注释。肩段斜棱面对照须与 V1/V2 **同口径**（轮廓极值），内棱口径差异写进诚实边界、不冒充闭环。
阶段门的「未启动」断言在 S3 交接后须更新，且**不得读取会回指自身的区门状态**（R41 无环）。
历史脚本中的静态注释（轮廓点数、假设值）须随几何同步，防文字层静默矛盾。
可跑证据：`scripts/z3_body_measure.py`、`runs/vector_sop/z3_body_measurement.json`、
`scripts/z3_zone_gate.py`、`runs/vector_sop/z3_zone_state.json`、
`docs/自在燒壺_第十步_壺身單變量重繪.md`。

## 壶身结构抽检（第九步 · G-43）
用户要求「先把结构确定」时，按 SOP 只走 S0/S1/S2 并**独立交付结构判定，不重绘**；
偏差清单每条必须带 `measure`（不许写「不太像」）；三审核面各绑可跑证据。
平面轮廓由俯视定（削角八棱 + 顶点圆角）、高度分层由正视定（直壁/斜收肩/盖座）、
三视同源与分件锚点由两视合定（R42）；三栏缩放不自洽按各自 (B,H) 归一并写进诚实边界。
**「声明即须使用」抽检**：几何函数的参数须真的参与生成（如 `corner_round`/`corner_steps`
若未进入轮廓点计算，即属声明未实现）；肩段收窄不得靠整圈统一缩放冒充斜棱面。
门间依赖仍守 R41 无回指；S3 状态显式标 `pending`，不继承本轮通过状态。
可跑证据：`scripts/z3_body_measure.py`、`runs/vector_sop/z3_body_measurement.json`、
`scripts/z3_structure_gate.py`、`runs/vector_sop/z3_structure_state.json`、
`docs/自在燒壺_第九步_壺身結構確定.md`。

## 椭圆接触面抽检（第八步 · G-42）
接触面/交界环为**椭圆**：正视定长(Z 半轴)、俯视定宽(Y 半轴)、两视合定中心 (x,y,z)；
不得两半轴共用一个半径。两视缩放不自洽则各自归一 (B,H) 并把误差写进诚实边界、不强行拟合；
本体其余部分守 R40 形制（两半轴沿轴渐变回圆断面）；领圈与拓扑线束同步用椭圆两半轴。
**测半轴须取整圈点取投影极值，不能取单条经线起点**。门间依赖仍守 R41 无回指。
可跑证据：`scripts/z1_ellipse_measure.py`、`runs/vector_sop/z1_ellipse_measurement.json`、
`scripts/z1_ellipse_gate.py`、`runs/vector_sop/z1_ellipse_state.json`、
`docs/自在燒壺_第八步_橢圓接觸面兩視合定.md`。

## 位置/尺度抽检（第七步 · G-41）
用户指出「偏下/偏小」时须先量后改：同一像素口径量真源与成图、归一 (B,H) 出对照表；
由真源反哺 `dna.json` **已有键**的安装参数，**形制声明不动**、三视同一几何（R40）。
根部环须与 +X 棱面共面竖直、断面平面沿轴渐变仍是真圆；改完必须看图并复校导出量。
**门间依赖不得成环**：「既有门未破坏」只读无回指的下游状态（`zone_states.Z1`），不读含自身的总状态。
旧认知残留判据按定义修正处理（测量对象/依赖方向），阈值与判据数不变并留痕。
可跑证据：`scripts/z1_position_measure.py`、`runs/vector_sop/z1_position_measurement.json`、
`scripts/z1_position_gate.py`、`runs/vector_sop/z1_position_state.json`、
`docs/自在燒壺_第七步_壺嘴位置與尺度校準.md`。

## 三维认知抽检（第六步 · G-40）
出/迭代矢量图前须**先声明三维本体形制**：断面族显式给出（如垂直于轴的真圆 + 两正交基、
`hh≈hy·cos(仰角)` 自洽）、交界处声明环形（与棱面相交成椭圆领圈）、经线从领圈外环贯穿到口环且
纬线为闭合圆环；三视共用同一几何与 proj，侧视消失是遮挡结果。
**禁止从单张二维投影反推三维形制**（圆锥台/方棱台单视轮廓不可区分）；二维对照差距只记录进诚实边界，
不为拟合二维图改三维参数；认知口径登记进 `dna.json` 并同步文字标注。
可跑证据：`scripts/z1_3d_cognition_measure.py`、`runs/vector_sop/z1_3d_cognition_measurement.json`、
`scripts/z1_3d_cognition_gate.py`、`runs/vector_sop/z1_3d_cognition_state.json`、
`docs/自在燒壺_第六步_三維認知壺嘴形制.md`。

## Z2 提梁区抽检（第五步 · G-39）
提梁须按三审核面走：B1 拱型三态（正視拱環/側視豎桿/俯視橫帶，不改已达标项）、
B2 藤编握段（密集叠环、覆盖弧段、两端束口、三态同源）、
B3 挂耳（叶形+柱脚+侧视重合单环+俯视卷曲螺旋）。
**表现层与几何层须分别登记**：`grip_rings` 属 3D 网格（Nyquist），`vector_*` 属线描表现层
（真源测量反哺、非器物尺寸），`vector_layer_note` 写明分工，避免文字层矛盾。
多区状态机：`state.json` 的 `current_zone` / `z1_gate` / `z2_gate` / `zone_states` / `next_zone`；
下一区从 S1 重新起步，不继承通过状态。
可跑证据：`scripts/z2_aspects_measure.py`、`runs/vector_sop/z2_aspects_measurement.json`、
`scripts/z2_zone_gate.py`、`runs/vector_sop/z2_state.json`、`docs/自在燒壺_第五步_提梁核心區審核對照.md`。

## 跨区整合抽检（第四步 · G-38）
区级全过后须做整合审核：以 (B,H0) 归一所有部件，跑 360° × 1D/2D/3D/4D 融合互证
（1D 签名 + AST 查私藏系数 → 2D 三视占比 → 3D 360 球面凸包面积比 + 各部件 Cauchy 自证 →
4D 版本零漂移 → 6 条相邻维互证边 + 闭环）。Fibonacci 方向用于均值/覆盖，赤道每 1° 环用于连续性；
未登记比例系数须登记进 `dna.json` 并重出全部产物（口径统一非新增尺寸）。
可跑证据：`scripts/proportion_unity_check.py`、`runs/proportion/proportion_unity.json`、
`runs/proportion/比例統一審核解讀.html`（外链断言 0）。

## 三视升维抽检（第二步 · G-35）
从二维真源出三维图时：须声明数值唯一源与相机族、三维与三视共用同一几何；
「适量」自决但不得铺开渲染/材质/工程图；提梁三态按**部件**（含管径）而非中心线测量；
升维门全过且原真源门不变。
可跑证据：`scripts/prajna_3d_views.py`、`scripts/prajna_step02_gate.py`、`runs/wireframe/prajna_step02_gate.json`；
真源门证据 `runs/wireframe/prajna_fit_100.json` 须保持 `all_pass: true`。

## 双真源各守其源抽检（第一步 · G-34）
涉及「自在烧壶 / 菩提母版」三视图时，须先声明**唯一真源图**并注明版式：
菩提母版三栏横排用 `fit_100.json`，自在烧壶上两下一用 `prajna_fit_100.json`，
**不得互套尺子**。适配门全过、IoU/相关实测如实给出、不新增数值。

## 概念级产品抽检（v3.4.0 · G-32，附属于第 1、5、12、13 项）
进入「概念级产品 / 产品提案 / 画册」语义时：`runs/concept_product/concept_product_gate.json` `all_pass: true`；
产品身份六要素齐备、视觉资产 ≥16 项、规格名义值全部读自 `dna/assumptions/analysis` 且标「AI 推定名義值 · 非加工依據」；
画册单文件零外链、内嵌图全可解码、含「非加工依據 / UNSET / 概念級 / 名義值」标记；
六门全绿、form-lock 九项与手性未动、主视觉纳入平衡门且相关 ≥0.45。
**概念级 ≠ 工程级**：不得因「产品做好」放宽 UNSET、公差或非生产模型声明。

## 穹顶/全球视角与平衡门抽检（v3.3.0 · G-31，附属于第 1、9、12、13 项）
进入「穹顶 / 全球视角 / AI 创作 / 复刻平衡」语义时：
`runs/dome_global/geometry_truth.json` 与 `balance_gate.json` 存在且 `all_pass: true`；
两组结构相关 ≥0.45、镜像版相关须低于原图（R9 手性机器化）、平衡系数落在 [0.45,0.65]；
九锚点由几何真源图承担、八自由度由 Prompt 承担；AI 图不进工程验收、form-lock 九项与手性未动、UNSET 未填；
水印按 R7 纪律清除且接缝如实记录。**相关不通过 → 退回真源图重生成，不放宽阈值凑数。**

## 融合互证与认知投影抽检（v3.2.0 · G-30，附属于第 1、9、12、13 项）
进入「多维引擎 / 融合互证 / 9999 / 360 投影 / 饱满构建」语义时：
`runs/fusion/fusion_matrix.json` 11/11 且 `cognitive_projection.json` 6/6；
Cauchy 相对误差 <3%；360/360 认知视角绑定证据、四维各 90、七引擎全覆盖、36 扇区；
E6 反哺闭环须有「失败 → 不放宽判据 → 新指令 → 重跑通过」完整留痕；
form-lock 九项与手性未动、UNSET 未填。
**任一结论须被另一维度独立路径复现，否则不算结论。**

## 专家指令落地抽检（v3.1.0 · G-29，附属于第 1、9、13 项）
进入「专家指导 / 指令设计 / 新版本设计」语义时：四条指令须各有祈使句、落点、验收；
`analysis.json.expert_directives.material_primitives == 4` 且 `glb` 实际 primitives 数一致；
form-lock 九项与手性未变（对照 `dna.json`）；厚度 p5/p95 落在验收线内；
`runs/expert_directive/` 有前后对照证据；新增产物须过三道门。
**指令未落地 = 只是文档层，不算设计轮。**

## 判据自审抽检（v3.0.0 · G-28，附属于第 1、12、13 项）
`runs/rigor_scan.json` 11/11 且 `runs/maturity_999.json` 口径自洽（cap 合计 1000、current = 各维之和）；
每个抽检章节须绑定 `.py` 或 `.json` 证据；增长形态总表 1..10 连续；
UNSET 未填、无凭证落盘、HTML 零外链资源；findings 如实列出而非清空。
四问（可证伪 / 可复跑 / 可辨 / 可教）各须指向至少一条可执行检验（详见 `skills/expert-panel/SKILL.md`）。
**不过 → 修判据或修机制，不改公式、不放宽、不刷分。**

## SDF 端到端反算抽检（v2.3.0 · 附属于顶级通道抽检）
进入「SDF / 隐式场 / 前沿介质 / 端到端」语义时：`runs/sdf_reverse_check.json` 存在且 `all_pass: true`；
A 投影场与 B MC 网格的三视跨度差在离散容差内；零水平集残差 p95 ≤ 1.2·max(dxy,dz)；
watertight 与 `analysis.json`、`glb extras` 三方一致；文字层常量（handle_rise/grip_rings）在几何里真的生效。
不过 → 退回场定义修几何层，**不得改文字层或放宽判据让它过**（R26/R27）。

## 可见性反算抽检（v2.2.0 · G-27，附属于第 1、3、8 项）
进入「新器物 / 通用通道 / 三视图」语义时：`runs/reverse_check.json` 存在且 `all_pass: true`；
四份 spec 的 `width_rule` 与网格反算包围盒逐项对齐；三视等高与左右/前后对齐过；
非对称件的镜像对称性、质心偏轴、偏置声明、消失项齐备。
抽检不过 → 退回通道层修正轮廓，**不得只改文字规则让检查通过**（R26）。

## 顶级通道抽检（v2.0.0 · G-26，附属于第 1、9、12 项）
进入「顶级 / 不要省事 / 前沿 + 经典」语义时：
- `analysis.json` 存在且 `nonmanifold_edges=0`、`boundary_edges=0`
- 六身份锚各有**一条已跑通**的检验；14 步流水线无跳步
- 数值严谨性五条（逐点归一化 / 域覆盖 / 全量面渲染 / 计量口径 / 符号合理）逐项过
- 五张工程分析图 + 三格式可解析 + UNSET 未被填写
- 不过 → 退回上一介质，不得以「顶级」名义交付

## 壳体完整性抽检（v1.0.0 · G-25，附属于第 1 项）
> 判据自审（v3.0.0 TASK-050）补证据绑定：`projects/prajna-handle-teapot/model/engineering/工程化剖切預覽.png`、
> `projects/prajna-handle-teapot/engineering/般若自在烧壶_分件工程详图.svg`、
> `projects/prajna-handle-teapot/model/frontier/analysis.json`（watertight 0/0）。
进入工程视角时：内外壁与封口闭合 / 开口有洞壁 / 流道与洞口参数对齐 /
三格式可解析 / **UNSET 项一个都未被填写** / 「非生产模型」声明仍在。
抽检不过 → 退回概念层，不得以工程名义交付。

## 嘴身连接抽检（v0.9.7 · G-23，附属于第 1 项）
若元素表描述含「连接 / 过渡 / 一体化 / 从…切出」：
- `dna.json` 的 `junction_type` 必须与元素表一致
- 嘴体形态（楔形 / 圆管）、根部是否共面于棱面、口部是否斜切椭圆 + 内腔、侧视是否消失
- **文字层与几何层逐项对齐才算通过**（R19 补丁的首次实证）
- **放射拓扑项（v0.9.8 · G-24）**：元素表若写「放射 / 扇形 / 拓扑」，
  `dna.json` 的 `spout_topology` 必须一致；经线数/断面数对得上、GLB 含 `mode=1` LINES、
  源环与断面环同参数序（无交叉）、拓扑线**已落进模型文件**而非仅预览叠加。

## 轮廓可辨性抽检（v0.9.6 · R19，附属于第 1 项）
元素表若写「棱 / 棱面 / 倒角 / 八棱」，几何层必须能**在渲染中看出硬棱**，
且面组法线须写入网格文件的 NORMAL（不能只靠预览着色）。
抽检：`dna.json` 的 `profile_type` 与 `element-sheet` 的形体描述是否一致、`chamfer` 是否非零。

## 标签抽检（v0.9.4 · TASK-022，附属于第 5 项）
> 判据自审（v3.0.0 TASK-050）补证据绑定：`projects/prajna-handle-teapot/vector/般若自在烧壶_三视图_矢量定稿.svg`、
> `runs/backlog/矢量定稿_中文转曲版.svg`（15 组 text→路径、缺字 0，由 `scripts/run_backlog_verification.py` 产出）。
三栏标签逐字核对 `docs/label-whitelist.md`：`正視圖 / 側視圖 / 俯視圖`，一律繁体。
不一致 → 记入扣分项；**未触及结构时不重出终版图**，改提示词与模板即可。

## 节律附注（v0.8）
**水印兜底细化（R15）**：清除右下角水印时，禁止「复制单行背景横向铺满」——会产生竖条纹；
应取水印区**正上方同尺寸纯背景块整体下移覆盖**，保留纸纹连续性。

第 13 项由 `agent/breath/rhythm.md` 定义；「停」相不自转，则前 12 项再全也不算闭环。
第 4 项工程图档例外由 v1.1.0 增补（解锁标注但不豁免诚实）。
第 14/15 项由 v1.0.0 融仓升级引入，分别对应「几何交给程序」与「单文件零外链」。

## 提示词写法铁律（R6 追加）
写三视图提示词时，除正面术语外必须同时写**否定式禁令**：
「顶面完全不可见 / 严禁画顶面六边形、斜向口沿边、内部隔板 / 口沿只能是两条水平线」。
只写「正投影」三个字，模型会按产品展示图习惯偷偷加俯角。


## 專家組隊全倉審核抽檢（第三十二步 · G-66）
進入「元認知 / 專家組隊 / 全倉審核 / 長寬比」語義時：
`runs/expert_audit/report.json` 七位專家全過、`runs/expert_audit_gate.json` **18/18**；
`runs/expert_audit/ratio_registry.json` 的 25 節點逐條帶 `kind + source + field + measure`，
機檢 collision / alias / near_alias / 三元組缺失；4 條融合互證結論各被另一位專家獨立路徑復現。
**長寬比專題鐵律**：值近 ≠ 同量（N02/N03 是兩個不同軸）、解析 ≈ 網格實測須標採樣誤差
（N21/N22 = √3/1.6862，2.65%）、三欄縮放不自洽各自歸一不強行擬合、
名義標註與像素衝突只登記不取平均、俯視長寬為準時全部豎向鍵凍結。
0.0495 同名異物（S_over_V ↔ 弧垂比）為量綱標籤推廣派單，**不改任何數值/幾何/閾值**。
審核腳本自身的 3 類判據錯（簡繁口徑 / 寫死對象假設 / 目錄級 status）須寫進
`report.json.self_audit` 可證偽，不許只寫「已修正」。
可跑證據：`scripts/expert_panel_audit.py`、`scripts/expert_panel_gate.py`、
`scripts/build_expert_audit_board.py`、`design/14_專家組隊全倉審核_長寬比專題.svg/.png`。
全綠 ≠ 元認知滿意；專家為方法學錨點非真人署名；UNSET 未填；引擎 7、技能不增、增長形態 15。


## 水洗升級抽檢（第三十三步 · G-67）
進入「升級 / 派單落地 / 量綱標籤推廣」語義時：
先跑三問自檢（ledger / 基準 / 不變清單）並落盤 `runs/washer_upgrade/upgrade.json`；
`projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json` 的 25 節點
逐條帶 `kind + source + field + measure`，`scripts/washer_upgrade_gate.py` **18/18**。
**升級鐵律**：只在認知/表現層升級，7 份舊檔 sha256[:16] 前後一致、
原頁核心函數一字未丟、閾值與判據數不放寬；用升級前後對照表逐項標 `frozen / added`。
**值近 ≠ 同一量**須成為產物內建防呆：W12/W13 = 11.04°/11.25°（真源放射網 vs 譜系座標，1.87%）、
W14/W15 = 0.004604/0.004815（實測 vs 解析上界，4.38%）；別名 250、32 逐條登記；
名義 350/250/200 衝突 3 條仍只登記、不取平均、不回填幾何。
派單關閉須寫明方式（推廣標籤而非改數值）與剩餘掛起項（6 → 5）；
新頁無頭真跑須與幾何邏輯一起跑（`washer_upgraded_runtime.js`）。
可跑證據：`scripts/washer_upgrade.py`、`scripts/build_washer_upgraded_3d.py`、
`scripts/build_washer_upgrade_board.py`、`scripts/washer_upgrade_gate.py`。
UNSET 未填；概念級非工程圖紙；引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。


## 長高比升級抽檢（第三十四步 · G-68）
進入「長高比 / 整體尺度 / 標註與像素衝突」語義時：
先跑 `scripts/washer_ratio_measure.py` 出三份並列讀數，
按 R49 指定有效正投影真源；軸測/產品視角圖只作形制旁證、不出複刻數值，
**不取平均、不靜默混用**。
`specs/washer_biconical_v2_truth.json` 須顯式分層 `nominal_scale`（名義標註）
與 `geometry_scale`（幾何尺度）；整體 H/D 須進幾何門驗收項
（`scripts/washer_ratio_gate.py` **20/20**）。
**只登記的標註↔像素衝突須聲明在哪層產物生效或明確不生效**；
「按實測建模」類聲明須由產物層逐項核對，不能只看文字。
校正只改 z 時，r / D / 三個形制比 / 赤道位置 / 8 斷面 / 32 段 / 壁參數須逐鍵凍結；
舊檔降歷史旁證、不刪不改名；v2 網格 1024 面與旋轉不變性 True；
新 3D 頁無頭真跑須與兩面板、長高比對照切換一起綠。
可跑證據：`scripts/washer_ratio_measure.py`、`scripts/washer_ratio_upgrade.py`、
`scripts/build_washer_3d_v2.py`、`scripts/washer_3d_v2_runtime.js`、
`design/16_水洗長高比升級_對照板.svg/.png`。
UNSET 未填；概念級非工程圖紙；引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。


## 落實鏈抽檢（第三十五步 · G-69 · 每輪全門清單固定帶）
進入「只登記 / 只作旁證 / 不取平均 / 衝突 / 降歷史旁證 / UNSET 未填 / 名義標註」
或任何「聲明與產物是否落實」語義時：
先跑 `scripts/claim_chain.py` 出 `runs/claim_chain/registry.json`，
再跑 `scripts/claim_chain_gate.py` **20/20**（含 3 組反事實）。
**鐵律**：每條懸置聲明須帶 `disposition`（生效層 + 明確不生效層）並綁定產物欄位與門項；
權威位點與敘述回響分離，回響只計數不綁定；
生效層證據逐條實讀一致、不生效層做反噬檢查、文本層讀數與產物層實測一致。
**只登記的衝突須聲明在哪層產物生效或明確不生效**；
「按實測建模」類聲明須由產物層逐項核對，不能只看文字。
反事實 V1 未綁定 / V2 名義值回流 / V3 R68 塹重放必須全部判紅，實際版判綠；
僅記憶體注入、不寫盤。
可跑證據：`scripts/claim_chain.py`、`scripts/claim_chain_gate.py`、
`scripts/build_claim_chain_board.py`、`design/17_落實鏈_吃一塹長一智.svg/.png`。
UNSET 未填；概念級非工程圖紙；引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。


## 新真源 3D 產物抽檢（第三十六步 · G-70 · 每輪全門清單固定帶）
進入「新真源 / 鼓腹罐 / 做成 3D」語義時：
先跑 `scripts/build_vessel_3d.py` 出 `runs/vessel_truth/measurements.json`
與 `runs/vessel_3d_data.json`，再跑 `scripts/vessel_3d_runtime.js`（無頭真跑）
與 `scripts/vessel_3d_gate.py` **18/18**。
**鐵律**：墨線三視為有效正投影可出複刻數值；兩張實物圖只作形制旁證、
不出數值、不取平均；線框三視供經緯分布律；
`disposition` 三條須寫明生效層與明確不生效層並綁定門項；
既有 spec / dna / 網格 / 閾值 / 門、既有案例歸屬**明確不生效**（不裁決、不改名、不新建案例目錄）。
半輪廓須用逐行左右極值（非 contour 點集）、跳過 y354 不完整首行、末端由 y805 延至 y814；
母線須由 `convex_belly()` 判為外凸鼓腹曲線，雙錐直線反事實必判紅；
3D 幾何 896 頂點 / 1792 面 / 28 環 / 32 段，零圓/橢圓原語、零外鏈、零 3D 庫。
可跑證據：`scripts/build_vessel_3d.py`、`scripts/vessel_3d_runtime.js`、
`scripts/vessel_3d_gate.py`、`design/18_鼓腹陶罐_3D四相位.png`。
UNSET 未填；概念級非工程圖紙；引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。


## 蓮花 3D 復刻抽檢（第三十七步 · G-71 · 每輪全門清單固定帶）
進入「復刻 / 外部 HTML 參考 / 蓮花九蓮子」語義時：
先跑 `scripts/lotus_segments_export.js` 出 `runs/lotus_geometry_segments.json`，
再跑 `scripts/build_lotus_3d.py`、`scripts/lotus_3d_runtime.js`（無頭真跑）
與 `scripts/lotus_3d_gate.py` **20/20**。
**鐵律**：用戶 HTML 為形制與交互有效參考（只讀）；其內聯 3D 引擎源碼、
既有 spec / dna / 網格 / 閾值 / 門、既有案例歸屬**明確不生效**（不裁決、不改名、不新建案例目錄）。
幾何只有一份 `scripts/lotus_geometry.js` 的 `buildGeometry(P,n)`，HTML 內嵌同一份；
八參數範圍與預設須逐項與 `form_reference.json` 一致（用 `param_slider_keys` 顯式八鍵，
不得遍歷所有 len==3 列表）；九宮格須由 `nine_grid_check()` 判 3×3=9，
八/十蓮子反事實必判紅；引入外部引擎反事實必判紅。
零 3D 庫 / 零外鏈 / 零 `<script src>` / 零 UMD 引擎 / 零圓橢圓原語；
3156 線段 / 2688 面 / 38 瓣 / 9 蓮子 / 32 段等角環；
單文件 < 718120/4 位元組；四相位預覽由 Python 獨立投影讀同一份匯出。
可跑證據：`scripts/lotus_geometry.js`、`scripts/build_lotus_3d.py`、
`scripts/lotus_3d_runtime.js`、`scripts/lotus_3d_gate.py`、`design/19_蓮花_四相位.png`。
UNSET 未填；概念級非工程圖紙；引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。


## 四維認知蓮花抽檢（第三十八步 · G-72 · 每輪全門清單固定帶）
進入「創造性複刻 / 四維認知 / 1234D / 相位錨點」語義時：
先跑 `scripts/lotus_4d_export.js` 出 `runs/lotus_4d_truth/geometry_metrics.json`，
再跑 `scripts/build_lotus_4d.py`、`scripts/lotus_4d_runtime.js`（無頭真跑）、
`scripts/lotus_4d_counterfactual.js`（8 組反事實）與 `scripts/lotus_4d_gate.py` **22/22**。
**鐵律**：復刻的是形制識別特徵（3156 線段 / 2688 面 / 38 瓣 / 9 蓮子，承自 step-37），
創造的是認知組織；用戶離線版為只讀形制與交互參考，其內聯引擎源碼、
既有 spec / dna / 網格 / 閾值 / 門、既有案例歸屬**明確不生效**（不裁決、不改名、不新建案例目錄）。
三視窗須由同一 `buildGeometry` 頂點集 + `projView` 導出；正側差比 <0.02、top/front >2；
1234D 四層逐層帶 kind，4D 不變量零漂移；
九蓮子相位須為 0/40/…/320° 且點選聯動 yaw；n 進入生成律（非顯示層示意）；
3D 本體起伏 0.032115 與 n=32 譜系 0.004604 **不得互判**（量綱台賬逐項帶 kind）。
三條計算路徑共用 `scripts/lotus_4d_geometry.js`：Node `metrics4D()`、
Python Andrew monotone chain + 方位譜、Python 獨立旋轉投影預覽；
第二/三路徑為同幾何獨立實作、非外部真值。
零 3D 庫 / 零外鏈 / 零 `<script src>` / 零 UMD / 零圓橢圓原語；
反事實八/十/重複相位、外部引擎、圓原語、三視換源、量綱冒充、非計數欄位必判紅。
可跑證據：`scripts/lotus_4d_geometry.js`、`scripts/build_lotus_4d.py`、
`scripts/lotus_4d_runtime.js`、`scripts/lotus_4d_counterfactual.js`、
`scripts/lotus_4d_gate.py`、`design/20_蓮花_四維認知_四相位.png`。
UNSET 未填；概念級非工程圖紙；引擎 7、技能不增、增長形態 15；全綠 ≠ 元認知滿意。
