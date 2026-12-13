# Pages 子路径可视化画廊（v2.0.0）

- 入口：<https://q1z2q3-debug.github.io/wanyou-lingzhu/gallery/>
- 生成器：`scripts/build_gallery.py`（可复跑）
- 页面：`gallery/index.html` 画廊首页 + `case-01.html` ~ `case-04.html` 四个案例子页
- 校验产物：`gallery/gallery-check.json`

## 技术口径（G-08 预防性检查）
所有**图片资源**内嵌 base64，生成脚本末尾做「external resource refs」正则检查，
非零即断言失败；`gallery-check.json` 记录 `external_resource_refs: 0`。
导航类 `<a href>` 允许同源相对路径与 GitHub / Release 绝对地址，不计入资源外链——
这是「站点内多页」与「单文件自包含」两种形态的明确分工：
**每个 HTML 单独打开仍完整，合起来则是 Pages 子路径画廊**。

## 四个案例页内容
灵魂卡四句（本体 / 内核 / 隐喻 / 情景）、在项目中角色、版本线、
压缩内嵌的可视化资产组、诚实边界、上下案例导航与 Release 案例包下载链接。

## 边界
全部为概念设计图 / 工程视角假设模型；工艺常数 UNSET 未填；非经工艺确认的生产模型。
