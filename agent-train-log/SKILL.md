---
name: agent-train-log
description: 通过 157 的 nav-training 页面、对应 DLC 队列和实际训练产物，汇总 Agent 训练数据范围、详细配置、进度与结果，生成可追溯训练报告。适用于“agent train log”、三个 DLC 训练总结、训练数据与配置审计；不启动、取消或重新训练任务。
---

# Agent train log

输出中文训练报告和可追溯证据，明确快照时间（Asia/Singapore）。读取现场状态，不沿用上次的节点 ID、版本和完成数量。连接入口与判读陷阱见 [references/157-dlc.md](references/157-dlc.md)。

## 核查路径

1. 从用户提供的训练页读取当前 state、tasks。逐一映射逻辑节点标签、DLC job ID、queue、worker hostname、心跳、当前 task；任务分为训练、采集、评测、排队。DSW 提交主机不等于 DLC 执行主机。节点数量以现场为准。
2. 区分训练 pack 与组内 run。读取每个相关 run 的 detail、日志、实际 config、metrics、dataset_manifest、registry；组回执成功不能代替成员成功。默认覆盖页面当前任务和可见训练历史，明确查询范围、分页/截断与删除记录是否纳入。
3. 经 157 现有 SSH/队列路由读取节点任务日志与开始回执。只读调用既有接口；无需为调查提交探测任务。需要补充远端文件时复用已验证的连接，不输出 SSH 私钥、token、环境全量或模型请求原文。
4. 对训练/验证/测试 JSONL 做元数据审计：有效行数、唯一题目、episode、session、来源时间范围、教师、工具/提示版本、场景/环境与倍率、权重总和、SHA256。保留完整题目 ID 清单作为附件。不要把调用行数等同题目数，也不要跨折直接加总唯一题目。
5. 读取构建和派生链，说明过滤、重判、改写、加权规则，题链/会话/时段分组、CV 折、留出集、上下文污染检查。对比 manifest、实际文件、worker 载入数量和长样本跳过数；发现矛盾逐项列出，不从数据集名称猜缩写含义。没有原始文件时注明仅核验清单。
6. 区分页面推荐、提交参数与实际 worker 配置。报告基座路径/版本、SFT/LoRA、rank/alpha/target modules/dropout、dtype、优化器、学习率搜索/实际学习率、scheduler/warmup、epoch/选轮、batch/梯度累积、GPU/副本/切分、最大长度/生成长度、seed、loss mask、样本权重、验证频次、test 是否执行。未记录值写未知。
7. 从本次冻结 worker 源码及日志确认 batch 与 step 语义。不得盲用 GPU数×per_device_batch×grad_accum；这套 worker 曾使用全局 accumulation group，再将组内样本分给副本。附实际 updates_per_epoch/total_updates 交叉验证。
8. 汇总状态、训练耗时、GPU小时、显存、loss、基座对照、工具/参数指标、adapter/hash/保存路径/拉回状态。验证集选轮后再在同一验证集打分属于偏乐观指标；不能称闭环导航成功率或独立测试结果。模型自动分析仅作线索，关键数字回查原始证据。

## 交付

- 对话给出节点概览、核心发现和报告入口。
- 报告含节点表、训练版本总表、数据范围表、详细配置、结果与风险/未知项；每个结论能定位到 run ID、文件/API 和采集时间。
- 附结构化 JSON 与逐 run 证据。大量版本用可筛选 HTML 或 CSV 索引，正文重点讲当前任务和关键差异。
- 报告保存到独立带日期目录；只读调查不更新生产状态，不把原始训练数据或秘密推到 skill 仓库。
- 本 skill 不授权发飞书消息、改队列、取消/启动训练、发布模型或修改训练代码。用户要求这些动作时另按其授权处理。
