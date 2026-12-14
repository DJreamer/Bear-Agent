# GitHub 上传范围

`.gitignore` 已按公开源码仓库整理。被排除的现有文件仍保留在本地，正常使用 `git add .` 时不会加入提交；手动网页上传或压缩整个目录不会应用这些规则。

## 应上传

| 内容 | 路径 |
| --- | --- |
| Python 源码、网页及测试 | `agents/`、`web/`、`tests/` |
| 使用与架构文档、示意图 | `README.md`、`docs/`、`wiki/`（排除个人草稿）及根目录专题文档 |
| 示例与最小评测 | `examples/`、`data/README.md`、`data/folding_eval_smoke.jsonl` |
| 依赖与构建 | `requirements.txt`、`requirements.lock`、`Dockerfile`、`.dockerignore` |
| 通用配置与工作流 | `.env.example`、当前不含密钥的 `.mcp.json`、`.github/`、`.gitignore` |
| 上游许可与论文来源 | `LICENSE`、`paper/README.md` |

`requirements.lock` 是安装所用的固定依赖版本，应提交。原有 `LICENSE` 和 README 中的上游署名应一并保留。

## 留在本地

| 内容 | 排除范围与原因 |
| --- | --- |
| 实际环境变量、凭据和私钥 | `.env`、`.env.*`（保留 `.env.example`）、`*.env`、常见私钥/凭据文件；可能包含 API Key、口令 |
| BearCode 本地状态 | `.bear/`、`.BearCode/`、`.bear-code/`；包括会话、记忆、设置、下载/演化的 Skills、候选、评测轨迹和锁文件 |
| 第三方评测数据及附件 | `data/` 下除说明和最小样例外的全部内容；按需在本地准备，见 [数据说明](../data/README.md) |
| 下载的论文 | `paper/` 下除说明外的全部内容；保留 [原始来源链接](../paper/README.md) |
| 简历与临时记录 | `wiki/简历包装.md`、`wiki/未包装的简历.md`、`项目优化检查与本轮修改总结.md`、`docs/local/` |
| 依赖、缓存与构建结果 | `.venv/`、`venv/`、`node_modules/`、`__pycache__/`、测试缓存、构建目录、日志和临时文件 |
| 编辑器和本机工具设置 | `.idea/`、`.vscode/`、`.codex/`、`.claude/settings.local.json`、系统杂项文件 |

本地 Skills 不随仓库发布；可参考 [示例 Skill](../examples/skills/code_review/SKILL.md) 按需安装。需要共享新的 Skill、数据样例或配置时，先整理到公开示例目录，并确认内容适合公开。

当前 `.mcp.json` 仅定义通用启动命令，可以提交。实际密钥请通过本机环境变量提供，避免写入该文件、源码、文档或示例中。`.gitignore` 不会检查文件内容，也不能保护已经被 Git 跟踪的文件。

## 首次提交与上传

当前仓库尚无提交，也未配置远程地址。整理过程没有执行 commit 或 push。创建自己的空 GitHub 仓库后，在本地项目根目录操作：

```bash
# 先预览正常添加时会加入哪些文件
git status --short
git add --dry-run .

# 加入暂存区后再次核对
git add .
git diff --cached --stat
git diff --cached --name-only

git commit -m "Initial commit"
git branch -M main

# 将 YOUR_USER / YOUR_REPO 替换为自己的仓库信息
git remote add origin https://github.com/YOUR_USER/YOUR_REPO.git
git push -u origin main
```

不要使用 `git add -f` 绕过排除规则。首次上传后若曾提交过密钥，仅更新 `.gitignore` 不会移除历史内容；应先停用该密钥，再处理相应提交历史。
