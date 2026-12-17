# daily-skills

个人维护的 Codex skills 集合，覆盖代码阅读、飞书内容整理、工作汇报、图文 SOP 和简历编辑。

## Skills

| Skill | 用途 |
| --- | --- |
| [`research-lit`](research-lit/) | ARIS 多来源文献调研、论文核验与综述 |
| [`arxiv`](arxiv/) | arXiv 论文检索与按需下载 |
| [`semantic-scholar`](semantic-scholar/) | Semantic Scholar 元数据、会议期刊论文检索 |
| [`openalex`](openalex/) | OpenAlex 学术检索与开放引用元数据 |
| [`citation-audit`](citation-audit/) | 引用真实性、元数据与上下文支持核查 |
| [`citation-crosscheck`](citation-crosscheck/) | 双盲重建参考文献信息并机械比对字段 |
| [`research-wiki`](research-wiki/) | 论文、研究想法与证据关系的持续知识库 |
| [`assist-code-reading`](assist-code-reading/) | 从代码入口追踪训练与推理链路，生成中文代码阅读材料 |
| [`worldmem-experiment-latest`](worldmem-experiment-latest/) | 实验启动前核验 Agent、仿真器和记忆模块的最新源码、构建与实际运行版本 |
| [`worldmem-interactive-doors`](worldmem-interactive-doors/) | 原始 3DGS 门片标定、视觉缝隙修复、预设推门与正式导航及回放验收 |
| [`feishu-vln-project-summary`](feishu-vln-project-summary/) | 从飞书 Wiki 整理 VLN 项目经历和简历素材 |
| [`frontend-design`](frontend-design/) | 前端视觉设计指导，来自 [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/frontend-design)，保留原始许可 |
| [`karpathy-guidelines`](karpathy-guidelines/) | 编写、审查和重构代码时的简洁性与验证准则 |
| [`lark-semantic-map-issue-extractor`](lark-semantic-map-issue-extractor/) | 从飞书测试群提取语义地图问题并增量更新文档 |
| [`codex-anti-ban`](codex-anti-ban/) | Codex 防封禁配置，排查 DNS、时区和飞书分流问题 |
| [`mac-windows-keyboard-deskflow`](mac-windows-keyboard-deskflow/) | 配置 Mac 的 Windows 风格快捷键，排查 Deskflow 跨电脑按键冲突 |
| [`mapdb-project-development`](mapdb-project-development/) | MapDB 项目开发、数据保护、隔离测试与交付约束 |
| [`mapdb-release-deploy`](mapdb-release-deploy/) | MapDB 版本发布、GitLab 标记、流水线和部署验证 |
| [`mapdb-session-autorelease`](mapdb-session-autorelease/) | 调用一次启用 MapDB 持续发布：测试、同步 develop、Git SSH 推新 tag 并核验 157 |
| [`report`](report/) | 汇总指定时间范围内的 Codex/Cursor 与远程语义地图工作记录 |
| [`read-zotero-paper`](read-zotero-paper/) | 精读 Zotero 论文，生成中文分析与可读批注 PDF |
| [`resume-edit-overleaf`](resume-edit-overleaf/) | 修改、编译并检查 LaTeX 简历，按要求推送到 Overleaf |
| [`sop-documentation`](sop-documentation/) | 根据截图和操作流程生成图文 SOP，支持飞书 Markdown / Word |

## 使用

将需要的 skill 目录复制到 Codex skills 目录，或在对话中显式调用：

```text
$sop-documentation
```

每个 skill 的 `SKILL.md` 都包含适用范围和具体说明。

调用 `$mapdb-session-autorelease` 可为 memory_module 启用持续发布规范；启用后保存项目限定的个人规则，新会话继续沿用。说“关闭持续发布”可撤销，“这次只在本地”只暂停当前任务。

## 维护

```text
仓库：https://github.com/qlsinori/daily-skills
分支：main
```

新增或修改 skill 后，先运行 `quick_validate.py`，再提交并推送。

## ARIS 文献调研技能依赖

以上 7 个 ARIS 技能来自 [Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep)，固定于 `ae2e4ae49d12ed8cce01f4927c43c7ade97271df`，各目录保留 MIT 许可及 `UPSTREAM.md`。安装时同时复制 [`aris-research-support`](aris-research-support/) 和 [`shared-references`](shared-references/) 到技能目录旁；具体 helper 路径解析见各 `SKILL.md`。已做 Codex frontmatter 适配，不更改现有 `~/.aris/repo` 指针。API 及独立审查后端的可用性取决于当前环境。
