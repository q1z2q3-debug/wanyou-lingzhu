# GitHub 同步指南 · v2.0.0

> 状态：**已同步到远端 ✅** —— <https://github.com/q1z2q3-debug/wanyou-lingzhu>
> `main` 分支与 `v2.0.0` tag 均已推送，远端树 170 文件与本地一致，凭证未写入仓库任何文件。

## 已完成（远端）
- 新仓 `q1z2q3-debug/wanyou-lingzhu`（public，默认分支 main）
- `main` = `3acb5e4` 及后续同步提交；tag `v2.0.0`
- GitHub Pages / Release（见仓库设置与 Releases 页）

## 已完成（本地）
- `git init` + 分支 `main`
- 全部文件提交，tag `v2.0.0`
- `git bundle` 全量打包（含全部历史与 tag），可离线搬运
- `.gitignore` 排除 `__pycache__/`、`.pyc`、`.DS_Store`、`*.log`

## 方式 A：用 bundle 搬运（离线备份 / 二次搬运，推荐留档）
```bash
git clone /path/to/wanyou-lingzhu-v2.0.0.bundle wanyou-lingzhu
cd wanyou-lingzhu
git remote add origin https://github.com/q1z2q3-debug/wanyou-lingzhu.git
git push -u origin main
git push origin v2.0.0
```

## 方式 B：直接在此目录推（已有远端的后续同步）
```bash
git remote add origin https://github.com/q1z2q3-debug/wanyou-lingzhu.git
git push -u origin main && git push origin v2.0.0
```
> GitHub 自 2021 起不接受密码，需用 Personal Access Token 或 SSH key。

## 仓库体量提示
- 单个文件均 < 100MB（GitHub 硬上限），无需 Git LFS
- 大文件主要是 `model/frontier/` 的 glb/obj/stl 与内嵌 HTML；若想精简远端，
  可只推 `agent/`、`skills/`、`templates/`、`docs/`、`scripts/`，产物走 Release Assets

## 远端同步后建议
- 在 GitHub 仓库设置里把 `README.md` 作为首页、`index.html` 用 GitHub Pages 打开
- Release 打在 `v2.0.0`，附三个成果包

## Release 与 Pages
- Release `v2.0.0` 挂 **8 个 asset**：四个案例包（case-01~04）+ 四个成果包，合计 54.4 MB，全部 `uploaded`
- 四个案例包各自内附 `案例清單.md`；索引见 `docs/案例與Release索引.md`
- Pages 源为 `main` 根目录，入口 `index.html`；**子路径画廊** `/gallery/`（四案例解读页，见 `docs/畫廊與Pages.md`）

## 凭证处置
推送使用环境变量展开的临时 URL，**未写入 `.git/config` 或任何被提交文件**；
仓库内 `grep` 扫描确认无 token 字样。PyPI / Zenodo 令牌与本次 GitHub 同步无关，未使用、未落盘。
