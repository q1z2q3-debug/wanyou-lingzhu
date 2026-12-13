# GitHub 同步指南 · v2.0.0

> 状态：**本地同步就绪**，尚未推送到远端。
> 原因：当前会话没有你的 GitHub 账号授权，也没有目标仓库地址；这两项只能由你提供。

## 已完成（本地）
- `git init` + 分支 `main`
- 全部文件提交，tag `v2.0.0`
- `git bundle` 全量打包（含全部历史与 tag），可离线搬运
- `.gitignore` 排除 `__pycache__/`、`.pyc`、`.DS_Store`、`*.log`

## 方式 A：用 bundle 搬运（推荐，无需本机凭证）
```bash
git clone /path/to/wanyou-lingzhu-v2.0.0.bundle wanyou-lingzhu
cd wanyou-lingzhu
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
git push origin v2.0.0
```

## 方式 B：直接在此目录推
```bash
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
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
